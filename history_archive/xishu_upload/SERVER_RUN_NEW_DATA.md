# 服务器训练运行说明（duke_ssspam_map_v1）

本文件由本地会话写入，记录 2026-09-21 上传新数据集后的训练配置与复现方式。

## 0. 以后继续训练：一条命令

数据、代码、配置都已就位，服务器当前**没有**训练在跑（四张卡空闲）。重新开跑：

```bash
cd /data1/tw/xishu/PAM_Training
nohup setsid bash run_train_scale.sh x2 config/server_ssspam_x2_b16_100k.yaml \
  > runs/pam_ssspam_duke_x2_b16_100k/nohup.out 2>&1 &
```

- `run_train_scale.sh` 会自动检测 `runs/pam_ssspam_duke_x2_b16_100k/checkpoints/latest.pt`：
  存在就从该 checkpoint 续训，不存在就从第 1 步开始。
- 训练结束后会自动跑 valid + test 整集 PSNR/SSIM 评测。
- 想换倍率：`bash run_train_scale.sh x4`（用默认 batch4 配置），或先调好 `config/server_ssspam_x4*.yaml` 的 `batch_size`/`lr`。
- 想跑多个倍率：`bash run_all_scales_100k.sh x4 x8 x16`。
- 查进度：`tail -f runs/pam_ssspam_duke_x2_b16_100k/train.log`
- 汇总所有 run：`bash summarize_runs.sh`

## 1. 数据位置

上传的数据集来自本地 `C:\Users\24377\Desktop\xishu\shujuyuchuli\results\duke_ssspam_map_v1`，
服务器路径：

```text
/data1/tw/xishu/PAM_Training/data/duke_ssspam_map_v1/
  hq/{train,valid,test}     # 256x256 HQ，4050 / 450 / 500
  lq/x{2,4,8,16}/{train,valid,test}
```

- `lq/xN` 为 256×256，对应 xN 倍稀疏测量的低质量输入（例如 x2 = 128×128 独立测量，非严格最近邻放大）。
- 上传方式：本地打包 `hq.tar` / `lq.tar` → SFTP 上传到 `/data1/tw/xishu/xishu_upload/` → 解包到上面的目录。
- 完整性：25000 个 PNG 逐文件 SHA256 与本地清单一致（`RESULT: FULL MATCH (25000/25000 byte-identical)`）。
  校验脚本：`/data1/tw/xishu/xishu_upload/verify_upload2.sh`，本地清单 `xishu_upload/local_hashes.txt`。
- 原始压缩包保留在 `/data1/tw/xishu/xishu_upload/{hq,lq}.tar`。

LQ 输入基线（本地 `REPORT.md`，与服务器抽样一致）：

| 倍率 | LQ vs HQ PSNR (test) | SSIM (test 抽样) |
|---|---:|---:|
| x2 | 30.43 dB | ~0.91 |
| x4 | 24.13 dB | ~0.72 |
| x8 | 20.44 dB | ~0.58 |
| x16 | 18.58 dB | ~0.51 |

## 2. 环境

```text
/data1/tw/xishu/.venv/bin/python   # Python 3.12.2, torch 2.6.0+cu124, torchvision 0.21.0, numpy 1.26.4, scikit-image 0.24.0
```

四张 RTX 3090（每张 24 GB），训练使用单进程 `DataParallel`，不需要 `torchrun`。

## 3. 代码

| 文件 | 作用 |
|---|---|
| `train.py` | 训练入口；每个验证点同时记录 PSNR 与 SSIM，并写入 `validation_metrics.jsonl` |
| `metrics.py` | PSNR / SSIM 实现（SSIM 为 scikit-image 11×11 高斯窗，sigma=1.5，data_range=1.0） |
| `eval_metrics.py` | 载入 checkpoint，对 valid/test 整集计算 PSNR/SSIM，输出 JSON + CSV，同时给出 LQ 基线与增益；`--gpus 0,1,2,3` 时按卡分片多进程并行 |
| `config/server_ssspam_x2_b16_100k.yaml` | x2 正式配置（**batch 16**，100k 步，每 2500 步验证/存档） |
| `config/server_ssspam_x2_100k.yaml` | x2 早期配置（batch 4），已被 batch16 版本取代 |
| `config/server_ssspam_x{4,8,16}.yaml` | 其余倍率配置（batch 4，100k 步） |
| `run_train_scale.sh` | 训练 + 自动评测一体化；用法 `bash run_train_scale.sh x2 [config]`，不传 config 时用默认命名 |
| `run_all_scales_100k.sh` | 顺序跑多个倍率 |
| `summarize_runs.sh` | 汇总所有 run 的日志与 PSNR/SSIM |

模型与 IRSDE 核心仍从 `../SSS-PAM-main/IRSDE/IRSDE/` 加载（`ConditionalNAFNet`、`IRSDE`、`Lion`）。

### 3.1 吞吐实测（本机四张 3090）

| 配置 | 每步耗时 | samples/s | 说明 |
|---|---:|---:|---|
| 单卡 batch 4 | 352 ms | 11.4 | |
| 四卡 batch 4 | 553 ms | 7.2 | 每卡仅 1 个样本，DataParallel 通信开销大于收益 |
| 四卡 batch 8 | 579 ms | 13.8 | |
| **四卡 batch 16** | **620 ms** | **25.8** | 每卡 4 个样本，正式采用 |

四卡 batch4 时 nvidia-smi 采样平均 SM 利用率仅 5–7%（GPU 并非空闲，而是每步计算量太小、采样点大多落在间隙里），
batch16 后四张卡显存各约 12 GB、SM 时钟约 1.9 GHz、功耗约 240 W，稳定满载。

## 4. 启动训练

```bash
cd /data1/tw/xishu/PAM_Training
nohup setsid bash run_train_scale.sh x2 config/server_ssspam_x2_b16_100k.yaml \
  > runs/pam_ssspam_duke_x2_b16_100k/nohup.out 2>&1 &
```

其余倍率（x4/x8/x16，batch 4 配置）：`bash run_all_scales_100k.sh x4 x8 x16`。

## 5. 日志与产物

```text
runs/pam_ssspam_duke_x2_b16_100k/
  train.log                 # 逐步 loss + 每个验证点的 PSNR/SSIM（logging）
  console.log               # 训练进程完整 stdout
  nohup.out                 # nohup 输出
  driver.log                # 训练/评测阶段时间戳与命令行
  validation_metrics.jsonl  # 每个验证点的逐图 PSNR/SSIM 记录
  previews/                 # valid_lq.png / valid_output.png / valid_gt.png
  checkpoints/              # step_*.pt 与 latest.pt（每 2500 步）
  metrics_valid.json/.csv   # 训练结束后的 valid 整集指标
  metrics_test.json/.csv    # 训练结束后的 test 整集指标
  eval_valid.log, eval_test.log
```

实时查看：

```bash
tail -f /data1/tw/xishu/PAM_Training/runs/pam_ssspam_duke_x2_b16_100k/train.log
```

## 6. 手动评测任意 checkpoint

```bash
cd /data1/tw/xishu/PAM_Training
/data1/tw/xishu/.venv/bin/python -u eval_metrics.py \
  --config config/server_ssspam_x2_b16_100k.yaml \
  --checkpoint runs/pam_ssspam_duke_x2_b16_100k/checkpoints/latest.pt \
  --split test --gpus 0,1,2,3 --batch-size 4 \
  --out runs/pam_ssspam_duke_x2_b16_100k/metrics_test.json
```

`--split valid` 评测验证集，`--limit N` 只测前 N 张（快速查看），`--save-images N` 额外保存前 N 张的 LQ/重建/GT 对比图。

## 7. 运行历史

| 时间（服务器） | 事件 |
|---|---|
| 2026-09-21 16:31 | x2 batch4 训练启动（`server_ssspam_x2_100k.yaml`，每 5000 步验证） |
| 2026-09-21 17:20 | step 5000：PSNR 32.1377 dB / SSIM 0.9180（LQ 基线 27.8051 / 0.8584） |
| 2026-09-21 18:09 | step 10000：PSNR 32.5570 dB / SSIM 0.9260（增益 +4.75 dB / +0.0675） |
| 2026-09-21 18:14 | 吞吐实测后改用 batch16 重跑；**batch4 的 run 目录已按要求删除** |
| 2026-09-21 18:14 | x2 batch16 训练启动（`server_ssspam_x2_b16_100k.yaml`，每 2500 步验证/存档） |
| 2026-09-21 18:40 | 按要求在服务器端手动结束训练（用户稍后再跑）；停在 step 2500 验证阶段，日志与 previews 保留，尚未写出 checkpoint |

已删除的 batch4 结果：`runs/pam_ssspam_duke_x2_100k/`（含 step 5000/10000 指标与 checkpoint），
对应配置 `config/server_ssspam_x2_100k.yaml` 仍保留，可随时复跑。

### 7.1 关于「只有 GPU0 在跑」

训练阶段四张卡都在算（进程在四张卡上各有一份模型副本，batch16 时每卡 4 个样本，
显存各约 12 GB、SM 时钟约 1.9 GHz、功耗约 240 W）。但**验证阶段是单卡**：
`train.py` 的 `validate()` 只把模型放在 `cuda:0` 上逐个 batch 跑 100 步反向采样，
此时 GPU1–3 确实完全空闲。若在这个窗口看 nvidia-smi，就会看到「只有 GPU0 在跑」。

- 验证耗时：64 个 batch 约 2.3 分钟，每个验证周期（2500 步 ≈ 23 分钟训练）占约 10%，影响不大。
- 如果希望验证也并行，可以把 `validate()` 改成和 `eval_metrics.py` 一样按卡分片（现成逻辑可复用）。


