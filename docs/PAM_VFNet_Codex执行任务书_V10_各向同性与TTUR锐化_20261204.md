# PAM 稀疏采样微血管重建：Codex 执行任务书 V10（各向同性无盲区采样 + TTUR 双学习率防过拟合锐化专项）

- **版本**：2026-12-04 / V10（针对 Round 9 视觉复核中发现的两个精确物理与优化根因的短平快定向攻关；严格不修改历史任何目录）
- **执行者**：服务器端 Codex（`momi@10.26.37.52`）
- **Python 环境**：`/data1/tw/xishu/.venv/bin/python`
- **硬件**：4 × RTX 3090 24 GiB（支持 BF16）
- **新实验根目录**：`/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round10_IsoTTUR_x8_20261204/`（如重名追加时间戳）
- **预计总算力预算**：约 **1.2 – 1.5 GPU·小时**（4 卡并行约 **25 – 30 分钟**壁钟时间，含评测与出图）

---

## 一、精准诊断与本轮 V10 的两个定向目标

Round 9 证明了“低 LR 防过拟合 Stage-2”可让 17M `NAFNet` 在 Lab 上拉升 `+0.84 dB` PSNR、砍掉 `-31%` 假骨架并全面反超 `FD-UNet ×8` 与 `SSS-PAM ×8`；但人工逐图复核 `Lab field_09` 与 `Duke 2` 局部时，精准抓出了两个必须根治的问题：

1. **物理采样根因（各向异性 `S2 64×16` 的 16px 垂直盲区）**：
   - `S2 (64×16)` 水平步距仅 `4 px`，但垂直行距高达 **`16 px`**（比 `8×8` 规则网格稀疏 2 倍），导致 `Lab field_09` 与 `Duke 2` 中偏竖直走向的毛细血管树掉入 16 px 垂直空隙、被硬连成横条；
   - 对比实测已证实：**同样是 NAFNet 骨干**，只要换回无垂直盲区的各向同性采样 **`S0 (8×8)`**、**`S1 (32×32 蜂窝交错，Δx=8, Δy=8)`** 或自适应采样 **`V7.1 CAS (FineScout)`**，上述两图中的竖向血管分叉树均可完整还原！
2. **优化器根因（R9 判别器欠收敛导致锐度未拉满）**：
   - 旧第 4 列（`SB_BestGeom_GAN005`）以 `lr_G = lr_D = 5e-5` 训 3,000 步，锐度极高但生成器严重过拟合；
   - Round 9 把 `lr_G` 与 `lr_D` 一刀切降到 `1.5e-5` 且只训 1,200 步，生成器成功止损过拟合，但**从头初始化的 PatchGAN 判别器仅更新 1,200 步 × `1.5e-5` 远未训透**，导致视觉锐度和双线分离低于旧第 4 列。
   - **V10 解决方案——TTUR（双时间尺度更新规则）**：生成器继续保持低学习率防过拟合（**`lr_G = 2.0e-5`**，余弦退火至 `1.0e-6`，`2,400` 步），**判别器单独使用正常收敛学习率 `lr_D = 8.0e-5`（4× TTUR）**，让判别器充分学出高频微血管锐度，同时生成器不丢 PSNR、不爆假骨架！

---

## 二、只读复用资产清单（开训前必须校验文件存在与 SHA-256）

| 资产名称 | 精确服务器路径 | 用途 |
|---|---|---|
| `S0 (8×8)` 各向同性掩膜与 Delaunay 矩阵 | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round5_x8Sampling_20261201/masks/S0_Regular_8x8.npy`<br>`.../masks/S0_Regular_8x8_delaunay_csr.npz` | `R10_S0_TTUR_GAN005`（与 `FD-UNet ×8`、`IR-SDE ×8` 100% 同掩膜正面硬刚） |
| `S1 (32×32 交错)` 各向同性掩膜与矩阵 | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round5_x8Sampling_20261201/masks/S1_Staggered_32x32.npy`<br>`.../masks/S1_Staggered_32x32_delaunay_csr.npz` | `R10_S1_TTUR_GAN005`（单阶段硬件友好、0 垂直盲区、最小 25% >4px 盲区） |
| `S0` & `S1` 已有 Stage-1 12k 起点（零 Stage-1 训练！） | `.../PAM_VFNet_Round5_x8Sampling_20261201/runs/S0_Regular_8x8_s{12345,23456}/stage1/final.pt`<br>`.../PAM_VFNet_Round5_x8Sampling_20261201/runs/S1_Staggered_32x32_s{12345,23456}/stage1/final.pt` | R9 已证实 12k `stage1/final.pt` 已达源域最优，直接加载 `ema`（优先）或 `model` 启动 Stage-2 |
| `V7.1 CAS` 已有 Stage-1 起点与冻结 `FineScoutNet_512` | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round7_1_Final_20261203/runs/V7_CAS_FineScout_Distill_s{12345,23456}/stage1/best.pt`<br>`/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round7_FineSup_20261202/runs/FineScoutNet_512_s{12345,23456}/stage2/final.pt` | `R10_CAS_TTUR_GAN0035` 与 `R10_CAS_TTUR_GAN005` 的同种子起点与冻结因果采样器（`FineScoutNet_512` 全程冻结 `eval().requires_grad_(False)`，严格 512 预扫 + 512 补采 = 1,024 点） |
| Round 9 已算好的全部对照指标与预测（免重复重算！） | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round9_NAFNet_FullConv_x8_20261203_191502/TABLE1_r9_nafnet_x8.csv`<br>`.../metrics/lab_per_patch.csv` & `duke_per_patch.csv`<br>`.../baselines/ir_duke_*` & Round 5/6/7.1/9 预测 `.npz` | **极速加速关键**：直接只读复用 R9 已落盘的 `Bilinear`、`FD-UNet ×8`、`IR-SDE 722k + DC`、`旧第 4 列 (SB_BestGeom_GAN005)`、`R9 2% / 5%`、`V7.1 CAS` 指标，**本轮 CPU 仅对 4 个新组（8 个 checkpoint）跑评分**！ |
| 官方源码与评估口径 | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round9_NAFNet_FullConv_x8_20261203_191502/source/`<br>`/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round7_1_Final_20261203/source/` | 严格保持与 R9 完全一致的 `scoring.py`、`VesselFidelityLoss`、针刺筛查、统一计时与画图口径 |

---

## 三、硬纪律（不可违背）

1. **封存测试集绝对零读取**：`"test_pixels_read": false, "blind_test_run": false`。
2. **严格 1,024 点硬预算与硬 DC**：全部 4 组模型均断言 `int(mask.sum()) == 1024`，推理输出断言自身观测点 `obs_max_err == 0.0` 且无 NaN/Inf。
3. **0-step Preflight 梯度标定**：4 组新训练的 PatchGAN 系数必须在 `step = 0`（优化器更新数为 0）按 `round3_refine.calibrate` 口径标定至主复合损失梯度的目标比例（`3.5%` 或 `5.0%`），落盘至 `grad_check.json`。
4. **协议冻结不可变**：开始训练前冻结 `protocol_frozen.json`，训练期间严禁改动协议文件。

---

## 四、极速实验矩阵（仅 4 组 × 2 种子 = 8 个短作业，4 卡 2 波 ≈ 18 分钟）

所有 4 组采用完全统一的 **TTUR 防过拟合 Stage-2 调度**：
- **数据与批量**：60% Lab (144) / 40% Duke (4,050)，D4 增强，batch=8，BF16，EMA 0.995，硬 DC（`force_dc=True`）；
- **TTUR 学习率与步数**：总计 **`2,400` 步**；
  - 生成器 `G`：150 步 warmup 至 **`lr_G = 2.0e-5`**，余弦退火至 `1.0e-6`（AdamW `betas=(0.9, 0.999), wd=1e-4`）；
  - 判别器 `D`（PatchDiscriminator，随机初始化）：150 步 warmup 至 **`lr_D = 8.0e-5`**（4× TTUR），余弦退火至 `2.0e-6`（AdamW `betas=(0.5, 0.999), wd=0`）；
  - 每 800 步（`step = 800, 1600, 2400`）在 Lab 24 上记录诊断曲线至 `stage2_curve.csv`，**主评估一律使用冻结终点 `step = 2400` 的 `final.pt`**。
- **确定性复合主损失**：严格沿用 `VesselFidelityLoss(w_grad=0.25, w_fft=0.08, w_valley=0.15)`。

| 组别 ID | 种子 | 采样与骨干（严格 1,024 点） | Stage-2 起点 | 对抗标定强度 | 核心验证目的 |
|---|---|---|---|---:|---|
| **`R10_S0_TTUR_GAN005`** | 12345, 23456 | `S0 规则 8×8` + `NAFNet-B0` (17.11M) | R5 `S0` `stage1/final.pt` | **5.0%** | **绝对公平同网格硬刚组**：与 `FD-UNet ×8`、`SSS-PAM ×8` 使用 100% 相同 8×8 网格，看 TTUR 5% 能否同时碾压两者且竖向走向精准 |
| **`R10_S1_TTUR_GAN005`** | 12345, 23456 | `S1 32×32 蜂窝交错` + `NAFNet-B0` (17.11M) | R5 `S1` `stage1/final.pt` | **5.0%** | **各向同性固定采样王牌组**：单阶段硬件友好、0 垂直盲区，测试是否彻底修复 `field_09` & `Duke 2` 竖向血管同时保住高锐度与高 PSNR |
| **`R10_CAS_TTUR_GAN0035`** | 12345, 23456 | `V7.1 FineScout 512+512` + `CleanNormConv + NAFNet` (18.15M) | R7.1 `CAS` `stage1/best.pt` | **3.5%** | **自适应无盲区均衡锐化组**：保住 CAS 极低假骨架与最高细线保持，补齐视觉锐度 |
| **`R10_CAS_TTUR_GAN005`** | 12345, 23456 | `V7.1 FineScout 512+512` + `CleanNormConv + NAFNet` (18.15M) | R7.1 `CAS` `stage1/best.pt` | **5.0%** | **自适应无盲区满血锐化组**：冲击全项目“竖向/横向走向全准 + 极致锐度 + 高 PSNR + 低假骨架”终极形态！ |

> **关键实现提醒（CAS 组）**：`V7.1 CAS` 的判别器输入为 `(q, base, mask)`，其中 `base` 可直接取 `CleanNormConv` 输出的首通道（或采样观测插值图）与 2D `mask`（1,024 点），保证 `PatchDiscriminator` 接收与 `S0/S1` 相同结构的 3 通道条件输入，并在 0-step preflight 校验前向、梯度与 `obs_max_err == 0.0`！

---

## 五、极速评测与定向视觉交付物（约 8 分钟完成）

1. **增量打分（仅评 4 个新组 = 8 个 checkpoint）**：
   - 在 **Lab 24** 与 **Duke 450** 上用官方 `scoring.py` + 自动针刺筛查跑完这 8 个新模型，直接合并 R9 `TABLE1_r9_nafnet_x8.csv` 中的全部基线行，生成完整总表 **`TABLE1_r10_iso_ttur_x8.md` & `.csv`**（含 `Bilinear`、`FD-UNet ×8`、`IR-SDE 722k + DC`、`旧第 4 列 S2 5%`、`R9 2% / 5%`、`V7.1 CAS` 及 **4 个 R10 新组**）。
   - 同步跑这 4 个新组的 **统一端到端耗时（`digital_latency.csv`）**、**外部单图 `59.png`（冻结后评估）** 及 **Lab `field_09` / `Duke 2` 竖向血管专项逐图指标表**。
2. **三张核心高清对比图（PNG + PDF，通过版面质检）**：
   - **`fig1_r10_vertical_fix_gray.png/.pdf` & `fig1_r10_vertical_fix_hot.png/.pdf`（核心验货图，灰度 + `hot` 双版！）**：
     - 8 列严格同窗并排对比：**`FD-UNet ×8` | `SSS-PAM ×8 (IR-SDE)` | `旧第 4 列 (S2 5%)` | `R9 S2 5%` | `R10 S0 (8×8) TTUR 5%` | `R10 S1 (32×32交错) TTUR 5%` | `R10 CAS TTUR 5%` | `HQ`**；
     - 展示全部 6 张固定验证图，并把 **`Lab field_09`** 和 **`Duke 2`** 放在最前两行（全图 + 96×96 局部 + 局部绝对误差图），一眼检验竖向血管走向是否彻底打赢 `IR-SDE`、锐度是否追平或超越旧第 4 列！
   - **`fig2_r10_pareto_summary.png/.pdf`**：双域 `假骨架 vs 双线分离 / PSNR / 细线保持` 帕累托总览图，清晰标出 4 个 R10 新组相对 `FD-UNet ×8`、`IR-SDE ×8`、`旧 S2 5%` 和 `V7.1 CAS` 的跃迁位置。
3. **`PLAIN_SUMMARY.md` & `selection.json`**：
   - 诚实直白回答 3 个问题：
     1. TTUR (`lr_G=2e-5, lr_D=8e-5`, 2,400 步) 是否成功同时保住高 PSNR/低假骨架、又把锐度和双线分离拉回了旧第 4 列水准？
     2. 在 `field_09` 与 `Duke 2` 竖向微血管上，`S0 / S1 / CAS` 谁彻底战胜了 `IR-SDE` 且保持全图最高综合表现？
     3. 给出唯一推荐放行进入 10 分钟 `×8` 封存测试集盲测的最终冻结权重路径与 SHA-256。

---

## 六、Codex 启动流程

1. 创建 `PAM_VFNet_Round10_IsoTTUR_x8_20261204/` 与 `source/`，复制本任务书至 `protocol/` 并冻结 `protocol_frozen.json`；
2. 跑 2-patch preflight（校验 `mask.sum()==1024`、`obs_max_err==0.0`、4 组 0-step 梯度标定落盘 `grad_check.json`）；
3. **4 卡并行 2 波跑完全部 8 个 2,400 步短作业**（第 1 波：`S0` 双种子 + `S1` 双种子；第 2 波：`CAS 3.5%` 双种子 + `CAS 5.0%` 双种子）；
4. 增量评测 4 个新组（复用 R9 历史基线表，避免重复耗费 25 分钟重算 Duke 旧模型），生成全部表格、高清图与 `PLAIN_SUMMARY.md`；
5. 输出 `V10_COMPLETE` 及推荐冠军摘要。
