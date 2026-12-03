# PAM 稀疏采样微血管重建：Codex 执行任务书 V8.1（研究生毕业论文 ×8 全面制胜版：反超 FD-UNet ×8 与 SSS-PAM ×8）

- **版本**：2026-12-03 / V8.1（在 V8 基础上纳入 `SSS-PAM ×8` 主基线对照，并修复 `P26.5` 对比中发现的 NAFNet Stage-1 欠收敛 + Stage-2 小样本过拟合问题，目标直指毕业论文 ×8 全指标制胜）
- **执行者**：服务器端 Codex（`momi@10.26.37.52`）
- **Python 环境**：`/data1/tw/xishu/.venv/bin/python`
- **硬件**：4 × RTX 3090 24 GiB（支持 BF16）
- **新实验根目录**：`/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round8_S2GAN_Upgrade_20261203/`（如重名追加时间戳，绝不覆盖历史目录）
- **预计总算力预算**：约 **4.5 – 6.0 GPU·小时**（4 卡并行约 **70 – 90 分钟**壁钟时间）

---

## 一、背景与科学动机（为什么从 Round 5 第 4 列起跳？）

此前 Round 2–7.1 及全视野 `143.png（1000 × 979）` 整图对比给出了以下关键实测事实：

1. **Round 5 第 4 列（`SB_BestGeom_GAN005`：`S2 密行交错 64×16 + NAFNet-B0 + 复合损失 + DC + 5% PatchGAN`）具备最强的结构分离与视觉冲击力，且与 ×4 主线方法高度统一**：
   - **硬件友好、无需二次回扫**：`S2 (64×16)` 是固定交错采样轨迹，严格 1,024 点（1.5625%），无需两阶段在线 ScoutNet 决策与 B-scan 跳扫硬件改造，单图推理 `42.0 ms`。
   - **核心分辨指标全场领先**：Lab 验证集双线分离 **`46.22%`**（`FD-UNet ×8` 仅 `4.78%`，9.7×；`V7.1 CAS` `34.04%`；非因果 Oracle `33.91%`）、位置走向联合命中 **`46.61%`**、2px 对比度/HQ **`36.68%`**、误合并率 **`19.70%`**（全场最低）；Duke 验证集双线分离 **`43.11%`**、联合命中 **`44.51%`**。
   - **论文叙事彻底统一**：可形成“**×4 固定网格 + 同一套重建框架** → **×8 规则网格暗谷零采样失效诊断** → **×8 密行交错 S2 + 同一套改进重建框架破局**”的极简强叙事。

2. **但当前第 4 列存在 3 个明确可攻克的硬短板（本轮 V8 的精准靶点）**：
   - **靶点 1（最致命：5% 无差别 PatchGAN 诱发假血管幻觉）**：Lab 假骨架飙至 `10.13`（纯 L1 为 `6.57`，+54.2%），Duke 飙至 `14.05`（+59.4%）；在全视野 `143.png` 上背景幻觉为 `FD-UNet` 的 **3.5 倍**，稀疏背景区出现肉眼可见的“蜘蛛网假分叉”。
   - **靶点 2（缺乏高采样率结构先验约束）**：5% 判别器仅看局部纹理真假、不管血管空间对错，在 ×8 极稀疏暗区容易自由发挥；而服务器上已有在 ×4 上既锐利（2px 对比度 `86.21%`）又低幻觉（假骨架 `3.34`）的冻结模型 **`R2_GAN_005`**，尚未被用作 ×8 的跨倍率强先验教师。
   - **靶点 3（核心新发现：Round 5–7 的 NAFNet 存在“Stage-1 欠收敛 + Stage-2 高 LR 小样本过拟合”，白丢了 ~0.70 dB PSNR / ~0.03 SSIM！）**：
     - 核查历史 `P26.5` 报告（`B3FT`：充分预训练 NAFNet + 低 LR 1,000 步 Lab 适配）发现，即便在最难的规则 8×8 网格下，`B3FT` 在完全相同的 Lab 24 验证集上也能拿到 **`26.47 dB PSNR` 与 `0.7857 SSIM`**（**SSIM 直接反超 `FD-UNet ×8` 的 `0.7734` 达 `+0.0123`**，远超 **`SSS-PAM ×8`（722k IR-SDE）的 `24.65 dB / 0.7086`**！）；
     - 相反，Round 5–7 中 17M `NAFNet` 的 Stage-1 仅跑 12k 步（`S2` 在 8k 步即停，欠收敛），Stage-2 又以偏高学习率 `5e-5` 在仅 144 张 Lab 图块上猛训 3,000 步导致跨视野过拟合，这才在 Lab 24 图和全视野 `143.png` 上被 2.32M `FD-UNet ×8` 反超 PSNR/SSIM。

**因此，V8.1 的毕业论文冲刺目标非常明确：**
在严格保持 **×8（1,024 点 = 1.5625%）硬件预算** 与 **单阶段硬件友好 `S2 (64×16)` 固定交错采样** 的前提下，同时攻克 **① 假血管幻觉抑制（门控 PatchGAN + ×4 锐利先验蒸馏）** 与 **② 充分收敛 + 低 LR 防过拟合（以及轻量 `FD-UNet-S2` 对比）**，力争在 **Lab 24 图、Duke 450 图与全视野 `143.png`** 上，实现 **PSNR、SSIM、MAE、细线保持率、双线分离率、2px 对比度、低假骨架与实时速度全面打赢 `FD-UNet ×8` 与 `SSS-PAM ×8`**，收敛出唯一冻结的 ×8 毕业论文主模型（随后再单独启封一次 ×8 封存盲测）。

---

## 二、只读复用资产清单（启动前必须校验文件存在与 SHA-256）

| 资产名称 | 精确服务器路径 | 用途 |
|---|---|---|
| S2 固定交错掩膜与 Delaunay 矩阵 | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round5_x8Sampling_20261201/masks/S2_Staggered_64x16.npy`<br>`.../masks/S2_Staggered_64x16_delaunay_csr.npz` | Phase A/B 全部组严格共用同一 1,024 点掩膜与插值矩阵（`mask_sha256: cd139783...`） |
| S2 Stage-1 预训练起点（NAFNet `V2_Base`） | `.../PAM_VFNet_Round5_x8Sampling_20261201/runs/S2_Staggered_64x16_s12345/stage1/best.pt`（step 8000）<br>`.../runs/S2_Staggered_64x16_s23456/stage1/best.pt`（step 8000） | Phase A 全部 NAFNet 精修组的共同 Stage-2 起点，确保与 `S2_L1` 和 `SB_BestGeom_GAN005` 严格同起点配对 |
| 已有 ×8 对照归档预测与权重 | `.../PAM_VFNet_Round5_x8Sampling_20261201/runs/S2_Staggered_64x16_s{seed}/`<br>`.../runs/SB_BestGeom_GAN005_s{seed}/`<br>`.../PAM_VFNet_Round6_CASPAM_20261202/runs/FD_UNet_x8_S0_s12345/`<br>`.../PAM_VFNet_Round7_1_Final_20261203/runs/V7_CAS_FineScout_Distill_s{seed}/` | 零训练复用作为主表与图表对照（不得修改原目录） |
| **SSS-PAM (IR-SDE 722k) ×8 归档预测与权重** | `/data1/tw/xishu/PAM_Training/diagnostics/P26.1_B4_IRSDE722k_x8_20261123/P26.1_B4_predictions/B4_777.npz` & `B4_888.npz`<br>`/data1/tw/xishu/PAM_Training/runs/pam_ssspam_duke_x8_700k_ddp/checkpoints/step_700000.pt` | **必选主对照基线**：直接按官方 `scoring.py` 口径补算 `SSS-PAM ×8` 的完整微血管结构/假骨架指标（Lab 24 复用 `B4_777/888.npz`；Duke 450 与 `143.png` 如已有归档则复用，否则按 100 步+硬 DC 单次推理并计时） |
| ×4 锐利强先验蒸馏教师（`R2_GAN_005`） | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round3_20261201/R2_x4_sharp/runs/R2_GAN_005_s12345/stage2/final.pt`<br>`.../R2_GAN_005_s23456/stage2/final.pt` | Phase A 跨倍率锐度+结构蒸馏教师（对应同种子，严格 `eval().requires_grad_(False)`） |
| 官方评分、针刺审计与模型源码 | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round5_x8Sampling_20261201/source/`<br>`/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round7_1_Final_20261203/source/` | 复用 `scoring.py`、`fit_v5.py`、`round3_refine.py`、`round4_models.py`、`fine_v7.py` 及自动针刺筛查口径 |
| 全视野整图测试原图（属 `lab/valid`） | `/data1/tw/xishu/PAM_Training/data/mouse_cortex_ssspam_v2_20261123/source_png/143.png` | `1000 × 979` 完整全视野对比（未触及测试集） |
| 外部单图参考 | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_thesis_v1/user_test_pair/gt_hq.png` | 仅在权重冻结后评估，绝不用于选模 |

---

## 三、不可违背的硬执行纪律

1. **封存测试集绝对零读取**：严禁以任何形式读取 `duke/test` 或 `lab/test` 图像像素；所有协议、日志与报告必须显式记录 `"test_pixels_read": false`。
2. **严格硬预算与硬数据一致性（DC）**：所有新训练模型采样点数必须断言 `int(mask.sum()) == 1024`，推理输出必须断言自身采样点 `obs_max_err == 0.0`（`np.array_equal(q[mask], h[mask])`）且无 NaN/Inf。
3. **无混淆同起点对照**：Phase A 所有新组必须从 `S2_Staggered_64x16_s{seed}/stage1/best.pt` 出发，与 Round 5 `SB_BestGeom_GAN005` 使用完全相同的 `Stage 2` 数据采样器（60% Lab / 40% Duke，D4 增强，batch=8，3,000 步，EMA 0.995，BF16，AdamW）。
4. **0-step Preflight 梯度标定强制落盘**：所有新增辅助损失（门控 PatchGAN、×4 特征蒸馏）必须在 `step = 0`（优化器更新数为 0）按生成器共享层参数范数标定系数，写入 `grad_check.json`，严禁盲拍权重。
5. **所有指标全量透明报告**：主表必须同时列出 `PSNR`、`SSIM`、`全内缩区 MAE`、`细线保持率`、`双线分离率`、`误合并率`、`位置走向联合命中`、`2px 对比度/HQ`、`无参考假骨架/千像素`、`背景高频伪影`、`自动针刺疑似区域数`、`参数量 (M)` 与 `统一端到端耗时 (ms)`，绝不省略任何不利列。
6. **必须输出干净的“非消融”主对比图 + 独立消融/帕累托权衡图 + 通俗中文 `PLAIN_SUMMARY.md`**。

---

## 四、实验矩阵与详细技术实现规范

### Phase A：S2-PatchGAN 幻觉抑制与跨倍率强先验蒸馏（核心主实验，双种子 `12345 / 23456`）

所有组均复用 `S2_Staggered_64x16` 掩膜与 Stage-1 `best.pt`，仅跑 Stage-2 3,000 步（单组单种子约 12–15 分钟，4 卡并行总计约 30–40 分钟）：

| 组别 ID | 种子 | 采样与骨干 | 损失构成 | 核心科学目的 |
|---|---|---|---|---|
| *复用* `S2_L1` | 12345, 23456 | S2 + `V2_Base` (17.11M) | 纯 L1 + DC（0% GAN） | 帕累托曲线 0% 锚点（复用 Round 5） |
| *复用* `SB_BestGeom_GAN005` | 12345, 23456 | S2 + `V2_Base` (17.11M) | 复合损失 + DC + **5% 标准 PatchGAN** | 第 4 列原始基准（复用 Round 5） |
| **`R8_S2_GAN001`** | 12345, 23456 | S2 + `V2_Base` (17.11M) | 复合损失 + DC + **1% 标准 PatchGAN** | 补齐低强度帕累托点（`0% → 1% → 2% → 5%`） |
| **`R8_S2_GAN002`** | 12345, 23456 | S2 + `V2_Base` (17.11M) | 复合损失 + DC + **2% 标准 PatchGAN** | 检验单纯将 5% 调温和至 2% 的甜点收益 |
| **`R8_S2_GatedGAN002`** | 12345, 23456 | S2 + `V2_Base` (17.11M) | 复合损失 + DC + **2% 空间门控 PatchGAN** + **背景静默约束** | **核心创新 1**：验证仅在信号支撑/血管邻域施加对抗锐化、背景区严控幻觉的净收益 |
| **`R8_S2_GatedGAN002_X4Distill`** | 12345, 23456 | S2 + `V2_Base` (17.11M) | `R8_S2_GatedGAN002` + **×4 `R2_GAN_005` 跨倍率特征蒸馏（15% 梯度比）** | **核心创新 2**：验证用高采样率锐利低幻觉教师锁死微血管空间位置、彻底根治 GAN 假分叉的净收益 |
| **`R8_S2_FullConv_LowLR_GatedGAN002_X4Distill`** | 先跑 `12345`；若 Lab PSNR ≥ `26.50 dB` 且 SSIM ≥ `0.775`，自动放行 `23456` | S2 + `V2_Base` (17.11M) | **修复欠收敛与过拟合版**：Stage-1 从 `S2` 8k 断点续训至 **24,000 步**（余弦退火，完整 Duke 450 选最优）→ Stage-2 采用 **`P26.5` 验证有效的低学习率防过拟合微调（`lr=1e-5`，1,200 步，EMA 0.995）** + 复合损失 + `2%` 空间门控 PatchGAN + ×4 锐利蒸馏 | **核心创新 3（冲刺 PSNR/SSIM + 结构全胜）**：彻底消除 Round 5 欠收敛与 Lab 过拟合，正面在 **PSNR、SSIM、细线保持、双线分离、低假骨架** 全面反超 `FD-UNet ×8` 与 `SSS-PAM ×8`！ |

#### 4.1 复合损失与空间门控 PatchGAN（`R8_S2_GatedGAN002`）精确数学实现
1. **基础确定性复合损失 `L_comp`**：严格沿用 Round 5 `SB_BestGeom_GAN005` 中的 `VesselFidelityLoss(w_grad=0.25, w_fft=0.08, w_valley=0.15)`（以主 L1 为基准，确保与第 4 列完全同口径）。
2. **空间门控图 `G_adv`（严格因果、可训练期复用 HQ 或观测信号——为彻底杜绝测试偏差，门控仅用于训练期损失加权，推理期零额外开销！）**：
   - 基于当前批次训练真值 `h`（仅训练期用于判别器损失加权，不输入生成器！）计算局部血管支撑度：
     - 平滑局部前景响应：`s_fg = gaussian(h, sigma=2.5)`
     - 细血管脊线响应：`s_ridge = fine_ridge(h)`（同 `fine_v7.py`）
     - 每图自适应背景噪声底：`bg_med = median(h)`，`bg_mad = median(|h - bg_med|) + 1e-4`，`bg_thr = bg_med + 2.5 * bg_mad`
     - 软血管支撑门控（`[0.05, 1.0]`，分辨率下采样至 PatchGAN 判别器输出特征图大小 `H_d × W_d`）：
       $$G_{\text{adv}} = \operatorname{clamp}\!\left(\frac{\max(s_{\text{fg}}, 2.0\, s_{\text{ridge}}) - \text{bg\_thr}}{0.12},\; 0.05,\; 1.0\right)$$
       使用 `F.adaptive_avg_pool2d(G_adv, d_out.shape[-2:])` 对齐到 `PatchDiscriminator` 输出网格。
   - **门控生成器对抗损失**：
     $$\mathcal{L}_{\text{adv}}^{\text{gated}} = -\frac{\sum (G_{\text{adv}} \cdot D(q, \text{base}, \text{mask}))}{\sum G_{\text{adv}} + 10^{-6}}$$
   - **判别器更新**：仍使用全图 Hinge 损失（`F.relu(1 - D(h)) + F.relu(1 + D(q.detach()))`），保证判别器梯度稳定，仅在反向传回生成器的对抗项上做空间门控！
   - **背景静默 L1 约束 `L_bg_quiet`**：在纯背景掩膜 $M_{\text{bg}} = \mathbb{I}(s_{\text{fg}} < \text{bg\_thr} \text{ and } s_{\text{ridge}} < 0.02)$ 上额外施加轻度高频抑制 $\lambda_{\text{bg}} \|(q - h) \cdot M_{\text{bg}}\|_1 + \lambda_{\text{bg\_hf}} \|\nabla(q - h) \cdot M_{\text{bg}}\|_1$（推荐初始 $\lambda_{\text{bg}}=0.2, \lambda_{\text{bg\_hf}}=0.1$，并在 preflight 确认总梯度稳定）。
   - **梯度标定**：在 `step = 0` 按 `round3_refine.calibrate` 口径将 $\mathcal{L}_{\text{adv}}^{\text{gated}}$ 的权重标定至主复合损失梯度的 **`2%`（`0.02`，验收区间 `[0.015, 0.025]`）**。

#### 4.2 ×4 锐利强先验特征蒸馏（`R8_S2_GatedGAN002_X4Distill`）精确实现
- **教师模型**：加载同种子 `R2_GAN_005_s{seed}/stage2/final.pt`（`build('G0', force_dc=True)`，`ema` 权重，完全冻结）。
- **教师输入**：严格按 Round 3 `R2_GAN_005` 训练口径构造 ×4 `blocky` 输入 `h[:, :, ::4, ::4].repeat_interleave(4, 2).repeat_interleave(4, 3)`。
- **特征挂钩与蒸馏损失**：完全复用 `fine_v7.py` 的 `Capture`（`middle_blks 16×16`、`decoders[2] 128×128`、`decoders[3] 256×256`）+ 3 个 1×1 单位阵初始化 `adapter`（仅训练期使用，推理零开销）+ 空间权重 `W = 1 + M_thin` 的 `Cosine + 0.5 * 归一化特征 L1`。
- **梯度标定**：在 `step = 0` 将蒸馏损失权重标定至主像素/复合损失梯度的 **`15%`（`0.15`，验收区间 `[0.12, 0.18]`）**，与 `2%` 门控 PatchGAN 分别独立标定后线性相加。

---

### Phase B：轻量化实时骨干破局——`FD-UNet + S2` 探索（直击 Lab PSNR 反超与 50 fps 实时成像）

针对全视野 `143.png` 逐像素诊断中发现的“2.32M 轻量 `FD-UNet` 在 Lab 小样本上泛化领先 17.1M `NAFNet` `+0.67 dB` 且快 5×”这一核心发现，在相同 `S2 (64×16)` 掩膜下增加 2 组轻量骨干实验：

| 组别 ID | 种子策略 | 骨干与输入 | 训练调度 | 目的 |
|---|---|---|---|---|
| **`R8_FDUNet_S2_L1`** | 先跑 `12345`；若 Lab PSNR ≥ `26.50 dB` 且双线分离 ≥ `25%`，自动放行 `23456` | `FDUNet`（2.32M，`round4_models.py`）+ 3 通道 S2 Delaunay 输入 + 硬 DC | Stage-1 Duke 12k 步（纯 L1）→ Stage-2 Lab 3k 步（纯 L1） | 验证轻量 FD-UNet 换上 S2 交错采样后，能否在保住高 PSNR 的同时突破 4.78% 双线分离魔咒 |
| **`R8_FDUNet_S2_GatedGAN002`** | 跟随 `R8_FDUNet_S2_L1` 的同种子 Stage-1 `best.pt` | 同上 | Stage-2 Lab 3k 步（复合损失 + DC + `2%` 空间门控 PatchGAN + 背景静默） | **冲刺六项全能黑马**：验证能否同时拿下 `Lab PSNR > 26.2 dB`、`双线分离 > 38%`、`假骨架 < 7.5` 与 **`~15–22 ms`（实时 45–60 fps）**！ |

> **算力保护**：`FDUNet` 仅 2.32M 参数，Stage-1 12k 步 + Stage-2 3k 步单种子在单张 RTX 3090 上预计仅需 **~20–25 分钟**，性价比极高。

---

### Phase C：全维度统一评测、放行选型与图表交付

#### 5.1 必须覆盖的 4 个评估范围（严禁触碰 `test` 集）
1. **Lab 验证集（24 图，3 视野等权）** —— 报告双种子均值 ± 样本标准差、逐视野同向性；
2. **Duke 验证集（450 图，按来源等权）** —— 报告双种子均值 ± 样本标准差；
3. **原始全视野大图 `143.png`（`1000 × 979`，`lab/valid`）** —— 复用无缝滑窗融合（256×256，步长 128，64px 升余弦羽化），输出全图 PSNR/MAE 与 16 块全视野结构/假骨架统计；
4. **外部单图 `59.png`** —— 仅在所有权重冻结后单次前向，**强制使用自身掩膜口径计算 `obs_max_err`**（修正 Round 7.1 `external_v71.py` 中按规则 8×8 口径打分的历史小瑕疵）。

#### 5.2 统一自动化审计（缺一不可）
- **自动针刺伪影筛查（`needle_audit`）**：严格沿用 Round 7.1 `protocol_frozen.json` 的 8-连通正误差短亮结构阈值（`prediction_min=0.6`, `hq_positive_error_min=0.15`, `local_highpass_error_min=0.1`, `gaussian_sigma=1.3`），全量报告 Lab / Duke / 外部单图疑似区数量。
- **统一端到端壁钟时延（`digital_latency.csv`）**：在空闲单张 RTX 3090 上对全部对照与新模型按同一 host-resident 256×256 口径（包含 CPU→GPU、Delaunay/归一化卷积、前向、硬 DC、CUDA 同步、回传）连续测 45 次（warm=12）取中位数与 P95。

#### 5.3 冻结选型硬门槛与排序规则（写进 `protocol_frozen.json`，开训前锁死）
选出唯一推荐的 **`×8 毕业论文最终整体模型`**，需满足以下**安全与超越硬门槛**（在 Lab 与 Duke 双种子均值上）：
1. **幻觉安全门槛**：相对第 4 列原版 `SB_BestGeom_GAN005 (5% GAN)`，Lab 与 Duke 的无参考假骨架必须均**下降 ≥ 15%**（目标：Lab `< 8.5`，最好 `< 7.8`；Duke `< 11.5`），且自动针刺疑似区数量不得高于 `SB_BestGeom_GAN005`（外部单图必须为 `0`）；
2. **全面超越两大已发表 SOTA（`FD-UNet ×8` 与 `SSS-PAM ×8`）检验**：
   - 相对 `SSS-PAM ×8`：PSNR、SSIM、细线保持、双线分离、假骨架、推理速度（快 ≥ 50×）须**全面占优**；
   - 相对 `FD-UNet ×8`：双线分离提升 **≥ +25 pp**（即 `≥ 30%`，目标 `38%–45%`），细线保持提升 **≥ +6 pp**，2px 对比度提升 **≥ +8 pp**，且 **Lab 与 Duke 的 PSNR / SSIM 力争同步反超 `FD-UNet ×8`**（在 `PLAIN_SUMMARY.md` 中显式列出逐项胜负清单）；
3. **分辨力保留门槛**：相对 `S2 纯 L1`，Lab 双线分离率必须**提升 ≥ +8.0 pp**（即 `≥ 34.7%`），Lab 2px 对比度/HQ 必须**提升 ≥ +5.0 pp**；
4. **综合排序规则**：在通过安全与分辨门槛的候选组中，按 Lab 与 Duke 等权（0.5 / 0.5）、两种子均值后的 **6 项指标平均名次**排序：`[intact_retained, pair_separated, contrast_2_ratio, psnr, ssim, -unsupported_skeleton_per_1k]`；若同分则优先推理更快、结构更简单者。
   - 若没有任何新组同时通过硬门槛，则按实测数据如实报告帕累托前沿，绝不强行粉饰或调参过拟合。

---

## 五、交付物清单（全部输出至实验根目录）

1. **`protocol_frozen.json` & `grad_check.json` & `execution_log.md`**：开训前冻结协议、所有复核 SHA-256、0-step 梯度标定日志与各 GPU 耗时明细。
2. **`TABLE1_r8_x8_summary.md` & `.csv` & `_per_seed.csv` & `_per_field.csv`**：覆盖 **`双线性 ×8`、`FD-UNet ×8`、`SSS-PAM (IR-SDE 722k) ×8`**、`规则 ×8`、`S2 纯 L1`、`SB_BestGeom_GAN005 (5% GAN)`、`V7.1 CAS 冻结` 及全部 R8 新组的完整全指标总表。
3. **`full_fov_143_summary.csv` & `needle_audit_summary.csv` & `external_metrics.csv` & `digital_latency.csv`**。
4. **`frozen_recommendation.json` & `selection.json`**：冻结推荐权重路径与 SHA-256，显式标注 `"blind_test_run": false, "test_pixels_read": false`。
5. **三张出版级高清图（PNG + PDF，通过字体/排版/碰撞质检）**：
   - **`fig1_r8_pareto_tradeoff.png/.pdf`**：横轴为“假骨架/千像素（越左越安全）”或“单图耗时（ms）”，纵轴为“双线分离率 / 2px 对比度 / PSNR”，清晰画出 `S2` 下 `0% → 1% → 2% → 2% Gated → 2% Gated + ×4 Distill → FullConv+LowLR → 5%` 以及 `FD-UNet ×8`、`SSS-PAM ×8`、`V7.1 CAS`、`R8_FDUNet_S2` 的帕累托前沿！
   - **`fig2_r8_main_comparison_clean.png/.pdf`（毕业论文干净非消融主对比图！）**：仅放外部已发表基线（`双线性 ×8`、`FD-UNet ×8`、`SSS-PAM ×8`）vs **`R8 最终冻结模型`** vs `HQ`（6 张冻结验证展示图，全图 + 96×96 ROI + 误差图），**彻底不混杂内部中间消融项**，可直接作为论文主图。
   - **`fig3_r8_full_fov_143_compare.png/.pdf`**：全视野 `1000 × 979` 大图（`143.png`）对比 `FD-UNet ×8`、`SSS-PAM ×8`、`第 4 列原版 5% GAN`、`R8 最终冻结模型` 与 `HQ`（含 ROI 1/2/3 放大与误差图，直观展示“PSNR/SSIM 与微血管结构全面双杀且背景干净无假血管”）。
6. **`PLAIN_SUMMARY.md`**：直白、诚实的中文总结报告（逐条回答：空间门控到底砍掉了多少假骨架？×4 锐利教师蒸馏有没有效？轻量 `FD-UNet + S2` 能否在 PSNR 与速度上双杀？最终是否建议放行至 ×8 一次性封存盲测？）。

---

## 六、Codex 启动前检查清单（Preflight Gate）

Codex 接到本任务书后，按以下顺序自主执行，**无需人工中途干预，除非遇到 GPU OOM、NaN 或复用文件哈希不匹配**：
1. 创建实验目录与 `source/` 副本，冻结 `protocol_frozen.json` 并校验所有只读复用资产的 SHA-256；
2. 跑 2-patch CPU/GPU preflight（校验 `mask.sum()==1024`、`obs_max_err==0`、空间门控 `G_adv` 分布合理——要求 `G_adv > 0.5` 面积占比落在 `10%–45%` 而非 98% 常开！——以及 0-step 梯度标定通过）；
3. 4 卡并行调度 Phase A（8–10 个短作业，约 30–40 分钟）与 Phase B（2–4 个轻量作业，约 25–30 分钟）；
4. 全部训练完成后自动跑 Phase C 评测、全视野 `143.png` 推理、针刺审计、统一时延测试、选型冻结、3 张高清出图与 `PLAIN_SUMMARY.md` 生成；
5. 打印 `V8_COMPLETE` 及推荐冻结模型核心对比摘要。
