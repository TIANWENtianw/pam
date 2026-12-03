# PAM 稀疏采样微血管重建科研文档库（私有仓库）

本仓库用于持续沉淀、版本管理与同步服务器 `/data1/tw/xishu`（项目主线 `PAM_Training / PAM_VFNet / CAS-PAM`）的科研进展总结、实验核心表格、代码审计记录与下一步研究规划。

> **安全与隐私约定**：本仓库仅同步轻量化科研文档（Markdown / CSV / JSON）与同步脚本，严格排除服务器密码、密钥、模型权重（`*.pt`）、大规模预测数组（`*.npz`）与原始图像数据，并设置为 **GitHub Private（仅私人查看）**。

---

## 最新核心结论速览（2026-12-03）

| 研究主线 | 当前状态 | 推荐冻结方案 | 核心量化表现 | 封存盲测状态 |
|---|---|---|---|---|
| **×4 固定稀疏采样（6.25%，4,096 点）** | **已闭环**（Round 3–4） | `NAFNet-B0 + 复合损失 + DC + 5% PatchGAN`（清晰度帕累托前沿） / `FD-UNet` & `NAFNet-B0 纯 L1`（保真基座） | Lab 封存盲测：2px 对比度/HQ **86.21%**（+12.97 pp vs FD-UNet），双线分离 **94.97%**，PSNR **34.71 dB**，单图 **31.10 ms**（快 100 步 SSS-PAM **102.3×**） | **已完成**（Lab 24 图 / 3 视野 + Duke 500 图） |
| **×8 因果自适应采样（1.5625%，1,024 点）** | **验证收官冻结**（Round 7.1，2026-12-03 14:07） | **`V7.1 FineScout + 蒸馏`**（512 交错预扫 + FineScoutNet_512 + 512 B-scan 行段补采 + CleanNorm + 均匀 L1 + ×4 跨倍率特征蒸馏） | Lab 验证：细线保持 **35.83% ± 0.42%**（+10.63 pp vs 规则 ×8，+6.89 pp vs S2，+13.22 pp vs V6），双线分离 **34.04% ± 3.44%**（追平非因果 Oracle 33.91%），假骨架 **5.60**（全组最低），针刺伪影归零；Duke 验证 5/5 指标优于纯 L1 | **尚未启封**（`test_pixels_read: false`，待决定先盲测或先做 V7.2 改进后再一次性启封） |

---

## 目录结构

```text
xishu-research-docs/
├── README.md                                              # 本文件（科研总览与同步说明）
├── docs/
│   └── 2026-12-03_PAM_VFNet_研究进展汇总与下一步规划.md     # 完整阶段统计、代码审计与下一步研究路线
├── server_snapshots/                                      # 服务器各轮原始轻量化报告/CSV/JSON 快照
│   ├── Round7_1_Final_20261203/                           # 最新 V7.1 收官实验完整表格与冻结协议
│   ├── Round7_FineSup_20261202/                           # V7 FineScout / FineSup / 蒸馏消融
│   ├── Round6_CASPAM_20261202/                            # V6 首代 CAS-PAM 探索
│   ├── Round5_x8Sampling_20261201/                        # ×8 固定非规则采样几何（S2 胜出）
│   ├── Round4_20261201/                                   # ×4 横向基线对比与 ×8 失败分析
│   ├── Round3_20261201_BlindTest/                         # ×4 封存盲测报告
│   ├── Round3_20261201/                                   # ×4 深层保留与 PatchGAN 权衡
│   └── Round2_20261201/                                   # ×2/×4/×8 倍率边界与结构/损失解耦消融
└── scripts/
    ├── sync_from_server.py                                # 从服务器拉取最新 Markdown/CSV/JSON 报告（不含密码）
    └── sync_to_github.ps1                                 # 一键拉取并同步推送至 GitHub 私有仓库
```

---

## 日常一键同步到私人 GitHub 仓库

### 1. 首次绑定私有仓库（仅执行一次）
在 GitHub（账号 `TIANWENtianw`）创建一个 **Private** 空仓库（例如 `pam-xishu-research-docs`，不要勾选初始化 README），然后在本目录执行：

```powershell
git remote add origin git@github.com:TIANWENtianw/pam-xishu-research-docs.git
git push -u origin main
```

### 2. 后续随时同步服务器最新科研文档到 GitHub
```powershell
# 方式一：仅将本地更新的文档推送到 GitHub
.\scripts\sync_to_github.ps1 -Message "docs: update research notes"

# 方式二：先从服务器拉取最新实验报告快照，再自动提交并推送到 GitHub
# （如服务器尚未配置免密 SSH，将安全提示输入密码或读取环境变量 MOMI_SSH_PASSWORD）
.\scripts\sync_to_github.ps1 -PullFromServer -Message "sync: update latest server results"
```
