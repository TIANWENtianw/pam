#!/usr/bin/env python3
"""Pull lightweight markdown/CSV/JSON research reports from server momi into server_snapshots/.

Security:
- Never hardcode credentials in this script.
- Uses SSH key auth first; falls back to env var MOMI_SSH_PASSWORD or interactive prompt.
- Strictly excludes checkpoints (*.pt), large arrays (*.npz), images, and sealed test pixels.
"""
from __future__ import annotations

import argparse
import getpass
import os
import posixpath
from pathlib import Path

import paramiko

DEFAULT_HOST = "10.26.37.52"
DEFAULT_USER = "momi"
DEFAULT_REMOTE_BASE = "/data1/tw/xishu/PAM_Training/experiments"
ALLOWED_SUFFIXES = {".md", ".csv", ".json", ".txt"}
MAX_FILE_BYTES = 512 * 1024  # 512 KB cap per snapshot file to keep git repo lightweight

# Curated core experiment directories to mirror (relative to DEFAULT_REMOTE_BASE)
DEFAULT_EXPERIMENTS = [
    "PAM_VFNet_Round7_1_Final_20261203",
    "PAM_VFNet_Round7_FineSup_20261202",
    "PAM_VFNet_Round6_CASPAM_20261202",
    "PAM_VFNet_Round5_x8Sampling_20261201",
    "PAM_VFNet_Round4_20261201",
    "PAM_VFNet_Round3_20261201_BlindTest",
    "PAM_VFNet_Round3_20261201",
    "PAM_VFNet_Round2_20261201",
]


def connect_ssh(host: str, user: str) -> paramiko.SSHClient:
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    password = os.environ.get("MOMI_SSH_PASSWORD")
    try:
        client.connect(host, username=user, timeout=15, look_for_keys=True, allow_agent=True)
        return client
    except paramiko.AuthenticationException:
        if not password:
            password = getpass.getpass(f"SSH password for {user}@{host}: ")
        client.connect(host, username=user, password=password, timeout=15, look_for_keys=False)
        return client


def sync_experiments(
    host: str,
    user: str,
    remote_base: str,
    local_root: Path,
    extra_experiments: list[str],
    auto_latest: int,
) -> None:
    ssh = connect_ssh(host, user)
    sftp = ssh.open_sftp()

    exp_names = list(DEFAULT_EXPERIMENTS)
    for name in extra_experiments:
        if name not in exp_names:
            exp_names.insert(0, name)

    if auto_latest > 0:
        _, stdout, _ = ssh.exec_command(f"ls -1t {remote_base} | head -n {auto_latest}")
        for line in stdout.read().decode("utf-8", errors="replace").splitlines():
            name = line.strip()
            if name and name not in exp_names:
                exp_names.insert(0, name)

    pulled = 0
    skipped = 0
    for exp in exp_names:
        rdir = posixpath.join(remote_base, exp)
        try:
            entries = sftp.listdir_attr(rdir)
        except FileNotFoundError:
            print(f"[SKIP] Missing remote dir: {rdir}")
            continue

        short_name = exp.removeprefix("PAM_VFNet_")
        ldir = local_root / short_name
        ldir.mkdir(parents=True, exist_ok=True)

        for attr in entries:
            fname = attr.filename
            suffix = Path(fname).suffix.lower()
            if suffix not in ALLOWED_SUFFIXES:
                continue
            if "per_patch" in fname or "per_field" in fname:
                skipped += 1
                continue
            if attr.st_size > MAX_FILE_BYTES:
                skipped += 1
                continue
            rpath = posixpath.join(rdir, fname)
            lpath = ldir / fname
            sftp.get(rpath, str(lpath))
            pulled += 1

    sftp.close()
    ssh.close()
    print(f"Sync complete: pulled {pulled} lightweight files (skipped {skipped} bulky files).")


def main() -> None:
    parser = argparse.ArgumentParser(description="Sync lightweight PAM research reports from server.")
    parser.add_argument("--host", default=DEFAULT_HOST)
    parser.add_argument("--user", default=DEFAULT_USER)
    parser.add_argument("--remote-base", default=DEFAULT_REMOTE_BASE)
    parser.add_argument("--exp", action="append", default=[], help="Extra experiment dir name(s) to sync")
    parser.add_argument("--auto-latest", type=int, default=3, help="Also auto-include N newest experiment dirs")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    sync_experiments(
        host=args.host,
        user=args.user,
        remote_base=args.remote_base,
        local_root=repo_root / "server_snapshots",
        extra_experiments=args.exp,
        auto_latest=args.auto_latest,
    )


if __name__ == "__main__":
    main()
