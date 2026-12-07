# PAM 稀疏采样微血管重建：Codex 执行任务书 V9（NAFNet 毕业论文主线满血收官版：充分收敛续训 + 防过拟合低 LR + 梯度校准 PatchGAN 甜点 + SSS-PAM ×8 全横评）

- **版本**：2026-12-03 / V9（严格回归硕士论文核心主线——**全程锁定 NAFNet-B0 骨干 + 模块化创新**，不切换至 FD-UNet 骨干；独立新开 V9 实验目录，绝不修改历史 V8 或更早目录）
- **执行者**：服务器端 Codex（`momi@10.26.37.52`）
- **Python 环境**：`/data1/tw/xishu/.venv/bin/python`
- **硬件**：4 × RTX 3090 24 GiB（支持 BF16）
- **新实验根目录**：`/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round9_NAFNet_FullConv_x8_20261203/`（如重名追加时间戳，绝不覆盖任何历史目录）
- **预计总算力预算**：约 **2.8 – 3.5 GPU·小时**（4 卡并行约 **45 – 55 分钟**壁钟时间）

---

## 一、科学动机与硕士论文叙事目标

本轮 V9 直接服务于硕士学位论文的“**统一 NAFNet 改进框架覆盖 ×4 与 ×8 稀疏采样微血管重建**”核心故事线，精准解决此前 Round 5 与 Round 8 暴露出的全部遗留缺口：

1. **为什么坚定保留 NAFNet + `S2 (64×16)` + 复合损失 + 硬 DC + 梯度校准 PatchGAN（第 4 列主线）？**
   - **视觉与微血管分辨力全场统治级**：此前 Round 5 第 4 列（`SB_BestGeom_GAN005`）在严格 `×8`（1,024 点 = `1.5625%`）下拿到 Lab 双线分离 **`46.22%`**（`FD-UNet ×8` 仅 `4.78%`，**9.7×**）、误合并 **`19.70%`**（全场最低）、2px 对比度/HQ **`36.68%`**（全场最高）、位置走向联合命中 **`46.61%`**（超越非因果 Oracle `45.03%`），且在 Duke 450 张上同样以 **`43.11%`** 双线分离（`FD-UNet ×8` `9.00%`，**4.8×**）断层领先；
   - **硬件友好且与 ×4 主线完全统一**：`S2 (64×16)` 无需在线二次回扫，`NAFNet` 架构与已通过封存盲测的 ×4 冠军完全一致，可形成“×4 主重建框架 → ×8 采样失效诊断与密行交错 `S2` 协同优化”的完整硕士论文闭环。
2. **此前第 4 列为什么 PSNR 略低（`25.30 dB`）且假骨架偏高（`10.13`）？根因已在 `P26.5` 与 Round 8 查明：**
   - **根因 1（Stage-1 欠收敛）**：Round 5 `S2` 的 Stage-1 仅在 Duke 上跑了 12k 步（`best.pt` 停在 8k 步），17.11M `NAFNet` 远未充分收敛；
   - **根因 2（Stage-2 高 LR 长步数小样本过拟合）**：Round 5 / Round 8 的 Stage-2 均用 `lr = 5e-5` 在仅 144 张 Lab 切片上跑了 3,000 步；而 `P26.5`（`B3FT`）实测表明，在低学习率下 Lab 域适配在 `500–1,000` 步即达最优，高 LR 跑 3,000 步导致 Lab PSNR 白丢 `0.7–1.0 dB`；
   - **根因 3（Round 8 未覆盖 `2% → 5%` 甜点且“过重门控”拖累分离率）**：Round 8 实测证明空间门控把双线分离从 `32.93%`（2% 标准 GAN）压低到了 `27.72%`，反而得不偿失；而标准梯度校准 PatchGAN 的 `3.5%` 甜点与“不加门控的轻度 ×4 锐利特征蒸馏”尚未在充分收敛底座上验证。
3. **论文横向对比的最后一块缺失拼图**：补齐已发表顶刊扩散基线 **`SSS-PAM (IR-SDE 722k) ×8`** 在 Lab 24、Duke 450 与全视野 `143.png` 上的同口径微血管指标与真实耗时。

**V9 核心冲刺目标**：在严格保持 **NAFNet-B0（17.11M）**、**严格 1,024 点（`1.5625%`）单阶段 `S2 (64×16)` 采样** 与 **`obs_max_err == 0.000000` 硬 DC** 的前提下，通过 **Stage-1 续训至 24k 充分收敛 + Stage-2 低 LR（`1.5e-5`，1,200 步）防过拟合微调**，系统评估 `L1 → CompDC → 2% / 3.5% / 5% 梯度校准 PatchGAN → 3.5% + 轻度 ×4 蒸馏` 的干净消融阶梯，力争产出一个 **PSNR 显著回升（目标 `≥ 26.0–26.5 dB`）、双线分离保持高位（`38%–46%`）、假骨架明显低于旧版第 4 列、全面打赢 `FD-UNet ×8` 与 `SSS-PAM ×8`** 的唯一冻结毕业论文 `×8` NAFNet 主模型（供下一轮 10 分钟一次性封存测试集盲测）。

---

## 二、只读复用资产清单（开训前必须校验文件存在与 SHA-256）

| 资产名称 | 精确服务器路径 | 用途 |
|---|---|---|
| S2 固定交错掩膜与 Delaunay 矩阵 | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round5_x8Sampling_20261201/masks/S2_Staggered_64x16.npy`<br>`.../masks/S2_Staggered_64x16_delaunay_csr.npz` | 全程严格共用同一 1,024 点掩膜（`mask_sha256: cd139783...`） |
| S2 Stage-1 12k 续训起点 | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round5_x8Sampling_20261201/runs/S2_Staggered_64x16_s12345/stage1/final.pt`<br>`.../S2_Staggered_64x16_s23456/stage1/final.pt` | Phase 1 双种子从 step 12,000 接续训练至 step 24,000（只读加载，绝不写回原目录） |
| ×4 锐利强先验蒸馏教师（`R2_GAN_005`） | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round3_20261201/R2_x4_sharp/runs/R2_GAN_005_s12345/stage2/final.pt`<br>`.../R2_GAN_005_s23456/stage2/final.pt` | `R9_S2_FC_GAN0035_X4Distill` 的同种子冻结教师（`eval().requires_grad_(False)`） |
| `SSS-PAM (IR-SDE 722k) ×8` 归档与权重 | `/data1/tw/xishu/PAM_Training/diagnostics/P26.1_B4_IRSDE722k_x8_20261123/P26.1_B4_predictions/B4_777.npz` & `B4_888.npz`<br>`/data1/tw/xishu/PAM_Training/runs/pam_ssspam_duke_x8_700k_ddp/checkpoints/step_700000.pt` | 零训练补齐 `SSS-PAM ×8` 同口径评分（Lab 24 复用 `B4_777/888.npz`；Duke 450 与 `143.png` 使用 `step_700000.pt` 推理并计时） |
| 历史对照归档（只读复用） | Round 5：`S0_Regular_8x8`、`S2_Staggered_64x16`、`SB_BestGeom_GAN005`<br>Round 6：`FD_UNet_x8_S0_s12345`<br>Round 7.1：`V7_CAS_FineScout_Distill_s{12345,23456}`<br>Round 8：`R8_S2_CompDC`、`R8_S2_GAN001`、`R8_S2_GAN002` | 作为总表、消融对比与帕累托图对照（只读） |
| 官方评分、针刺审计与源码参考 | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round8_S2GAN_Upgrade_20261203/source/` | 复用经过验证的 `scoring.py`、`round3_refine.py`、`losses.py`、`fine_v7.py`、针刺审计与全视野滑窗融合口径 |
| 全视野开发原图（`lab/valid`） | `/data1/tw/xishu/PAM_Training/data/mouse_cortex_ssspam_v2_20261123/source_png/143.png` | `1000 × 979` 完整全视野对比（未触及测试集） |
| 外部单图参考 | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_thesis_v1/user_test_pair/gt_hq.png` | 仅在所有候选冻结后单次前向，绝不参与选模 |

---

## 三、不可违背的硬执行纪律

1. **封存测试集绝对零读取**：严禁以任何形式读取 `duke/test` 或 `lab/test` 图像像素；所有协议、JSON、日志与总结报告必须显式记录 `"test_pixels_read": false, "blind_test_run": false`。
2. **协议冻结不可变**：开始任何 optimizer step 之前，必须将本任务书拷贝入 `protocol/` 并冻结 `protocol_frozen.json`（含所有只读输入与源码 SHA-256），训练期间不得原地修改。
3. **严格硬预算与硬 DC**：全部新训练与评估模型必须断言 `int(mask.sum()) == 1024`，推理输出必须断言自身采样点 `obs_max_err == 0.0`（`np.array_equal(q[mask], h[mask])`）且无 NaN/Inf。
4. **0-step Preflight 梯度标定**：所有对抗组（`2% / 3.5% / 5%` PatchGAN）与蒸馏组（`10%` ×4 特征蒸馏）必须在 `step = 0`（优化器更新数为 0）按生成器共享层梯度范数标定权重系数并落盘至 `grad_check.json`（保持与 Round 8 一致，同时记录输出层梯度比供与 Round 5 历史 `5% GAN` 对照核验）。
5. **诚实全指标报告**：主表必须完整列出 `PSNR`、`SSIM`、`全内缩区 MAE`、`细线保持率`、`双线分离率`、`误合并率`、`位置与走向联合命中`、`2px 对比度/HQ`、`无参考假骨架/千像素`、`背景高频伪影`、`自动针刺疑似区总数`、`观测点最大误差`、`参数量 (M)` 与 `统一端到端耗时中位数/P95 (ms)`。

---

## 四、三阶段实验矩阵与精确技术规范

### Phase 1：S2-NAFNet 源域充分收敛续训（双种子，与 `SSS-PAM ×8` 推理四卡并行，约 20–25 分钟）

- **GPU 0 & GPU 1（双种子并行）**：`R9_S2_Stage1_24k_s12345`、`R9_S2_Stage1_24k_s23456`
  - **初始化**：分别加载 Round 5 `S2_Staggered_64x16_s{seed}/stage1/final.pt`（`V2_Base`, 17.11M, `force_dc=True`）中的 `ema`（优先）或 `model` 权重，**新建 AdamW 优化器**（不盲目沿用旧动量），纯 L1 + 硬 DC，在 Duke 训练集（4,050 张，D4 增强，batch=8，BF16，EMA 0.995）上**再续训 12,000 步（累计 24,000 步）**。
  - **学习率日程**：500 步线性 warmup 至 `lr = 1.0e-4`，随后余弦退火至 `1.0e-6`（`weight_decay = 1e-4`）。
  - **验证与收敛监控**：在 `step = 0, 2000, 4000, 6000, 8000, 10000, 12000` 全量验证 **Duke 450**（以 Duke 450 `missing_mae` 选出并保存 `stage1/best.pt`，同时落盘 `stage1/final.pt`），并同步记录 **Lab 24 零样本 PSNR/SSIM/MAE 曲线**写入 `stage1_curve.csv`，验证源域充分收敛是否确实把 Lab 零样本底座拉高。
- **GPU 2 & GPU 3（与 Phase 1 同步并行，零空闲！）**：`SSS-PAM (IR-SDE 722k) ×8` 补测
  - **Lab 24 验证集**：直接复用 `P26.1_B4_predictions/B4_777.npz` 和 `B4_888.npz`（检查键名与图像排序对齐官方 `lab/valid` 24 张），用官方 `scoring.py` 计算完整微血管指标（对 777 / 888 两采样流先算分再取均值）。
  - **Duke 450 验证集 + 全视野 `143.png`**：核查服务器上是否已有 `step_700000.pt` 的 Duke 450 归档预测；若无，则在 GPU 2 & GPU 3 分片并行加载 `step_700000.pt`（遵循原 IR-SDE 100 步推理协议，同时报告原版输出与施加规则 8×8 硬 DC 后指标），并对 `143.png` 做全视野滑窗推理与统一端到端耗时测试（若 450 张完整推理预计耗时超过 25 分钟，则允许先确保 100% 跑完官方 450 张——按实测速度约 6–10 分钟双卡即可跑完）。

---

### Phase 2：NAFNet 防过拟合低 LR 域适配与递进模块消融（双种子 `12345 / 23456`，4 卡并行，约 18–22 分钟）

所有 6 组均严格从 Phase 1 产出的同种子 **`R9_S2_Stage1_24k_s{seed}/stage1/best.pt`** 出发，统一采用 **防过拟合低学习率 Stage-2 调度**：
- **共同配方**：60% Lab (144) / 40% Duke (4,050)，D4 增强，batch=8，BF16，AdamW（`weight_decay=1e-4`），EMA 0.995，硬 DC（`force_dc=True`）。
- **防过拟合学习率与步数**：100 步 warmup 至 **`lr = 1.5e-5`**，余弦退火至 `1.0e-6`，总计 **`1,200` 步**（判别器 `lr_D = 1.5e-5` 同步匹配；同时在 `step = 600` 额外保存 `ckpt_step600.pt` 并记录 Lab 24 + Duke 450 诊断指标写入 `stage2_curve.csv`，**主评估一律使用冻结终点 `step = 1200` 的 `final.pt`，绝不按验证集挑步数**）。
- **基础确定性复合损失 `L_comp`**：严格沿用 Round 5 `SB_BestGeom_GAN005` 的 `VesselFidelityLoss(w_grad=0.25, w_fft=0.08, w_valley=0.15)`。

| 组别 ID | 种子 | 损失构成（全基于 `NAFNet-B0 + S2 + 硬 DC`） | 硕士论文消融定位 |
|---|---|---|---|
| **`R9_S2_FC_L1`** | 12345, 23456 | 纯 L1 + 硬 DC（0% GAN） | **消融基座**：直接检验“24k 充分收敛 + 低 LR 防过拟合”能否把 `NAFNet + S2` 的 Lab PSNR 拉至 `≥ 26.4–26.6 dB` |
| **`R9_S2_FC_CompDC`** | 12345, 23456 | `VesselFidelityLoss` + 硬 DC（0% GAN） | **模块消融 A**：检验微血管复合保真损失在充分收敛底座上的无幻觉结构净增益 |
| **`R9_S2_FC_GAN002`** | 12345, 23456 | `VesselFidelityLoss` + 硬 DC + **2.0% 标准梯度校准 PatchGAN** | **温和工作点**：极低假骨架 + 高 PSNR + 明显锐化 |
| **`R9_S2_FC_GAN0035`** | 12345, 23456 | `VesselFidelityLoss` + 硬 DC + **3.5% 标准梯度校准 PatchGAN** | **核心黄金甜点候选**：填补 Round 8 缺失区间，直指高 PSNR + 高双线分离 + 可控假骨架 |
| **`R9_S2_FC_GAN005`** | 12345, 23456 | `VesselFidelityLoss` + 硬 DC + **5.0% 标准梯度校准 PatchGAN** | **第 4 列正统升级版**：与 Round 5 `SB_BestGeom_GAN005` 严格配对，直接量化修复欠收敛与过拟合带来的全面跃升 |
| **`R9_S2_FC_GAN0035_X4Distill`** | 12345, 23456 | `R9_S2_FC_GAN0035` + **10% 轻度 ×4 `R2_GAN_005` 锐利特征蒸馏**（**不加空间门控！**） | **模块消融 B（跨倍率强先验）**：吸取 Round 8 教训去掉拖后腿的门控，单独验证轻度 ×4 锐利教师蒸馏能否在保住高双线分离的同时进一步降假骨架、提 PSNR |

> **关键梯度标定细节**：为了与 Round 5 第 4 列（`SB_BestGeom_GAN005`）的 `5%` 强度完全可比，本轮 `2.0% / 3.5% / 5.0%` PatchGAN 的 0-step 标定请**沿用 Round 5 / Round 3 原版 `round3_refine.calibrate` 口径**（并同时在 `grad_check.json` 中记录末解码块梯度比供审计）；`10%` ×4 蒸馏权重按 `fine_v7.py` 的 `Capture + 1×1 adapter` 标定至主损失梯度的 `0.10`（验收区间 `[0.08, 0.12]`）。

---

### Phase 3：全维度统一评测、冻结选型与论文级高清出图（约 10–15 分钟）

#### 4.1 统一评估范围（严禁触碰 `test` 集）
1. **Lab 验证集（24 图，3 视野等权）** —— 双种子均值 ± 样本标准差 + 逐视野同向性；
2. **Duke 验证集（450 图，按来源等权）** —— 双种子均值 ± 样本标准差；
3. **原始全视野大图 `143.png`（`1000 × 979`，`lab/valid`）** —— 无缝滑窗融合（256×256，步长 128，64px 升余弦羽化），保持全局 S2 相位严格 `1.56%` 预算；
4. **外部单图 `59.png`** —— 仅在所有候选冻结之后单次前向（严格使用自身掩膜口径计算 `obs_max_err`）。

#### 4.2 冻结选型规则（开训前锁死进 `protocol_frozen.json`）
在 6 组新训练的 NAFNet 候选模型中，选出唯一的 **`×8 毕业论文 NAFNet 冻结推荐主模型`**（同时完整保留帕累托前沿的“低幻觉保真工作点”和“高分辨锐化工作点”供论文讨论）：
1. **必过硬约束（双域双种子均值）**：
   - `obs_max_err == 0.0` 且无 NaN/Inf；
   - **Lab 与 Duke 双域 PSNR 必须高于旧版第 4 列 `SB_BestGeom_GAN005`**（即 Lab `> 25.30 dB`、Duke `> 21.94 dB`）；
   - **假骨架明显改善**：相对旧版第 4 列，Lab 与 Duke 无参考假骨架均下降 **≥ 10%**（Lab `< 9.12`、Duke `< 12.65`），且外部单图针刺数为 `0`；
   - **分辨力硬保持**：相对 `FD-UNet ×8`，Lab 双线分离提升 **≥ +30 pp**（即 `≥ 34.8%`），Duke 双线分离提升 **≥ +22 pp**（即 `≥ 31.0%`）；相对 `SSS-PAM ×8` 全面领先。
2. **排序规则**：在通过硬约束的候选组中，按 Lab 与 Duke 等权（0.5 / 0.5）、两种子均值后的 **6 项均衡综合名次** 排序：
   `[pair_separated, intact_retained, contrast_2_ratio, psnr, ssim, -unsupported_skeleton_per_1k]`
   - 若多组表现接近（例如 `GAN0035` 偏均衡、`GAN005` 偏极致锐度），主推荐取综合名次第一者，并在 `PLAIN_SUMMARY.md` 中并列给出 `GAN0035` / `GAN005` / `GAN0035_X4Distill` 与旧版第 4 列的逐项对比。

---

## 五、交付物清单（全部输出至 V9 实验根目录）

1. **`protocol_frozen.json`、`grad_check.json`、`stage1_curve.csv`、`stage2_curve.csv`、`execution_log.md`**。
2. **`TABLE1_r9_nafnet_x8.md` & `.csv` & `_per_seed.csv` & `_per_field.csv`**：
   - 完整覆盖外部基线（`双线性 ×8`、`FD-UNet ×8`、`SSS-PAM (IR-SDE 722k) ×8`）、历史对照（`规则 8×8 NAFNet L1`、`S2 NAFNet L1 (12k)`、`旧版第 4 列 S2 5% PatchGAN (12k)`、`V7.1 CAS`）及 **全部 6 组 R9 NAFNet 升级组**。
3. **`full_fov_143_summary.csv`、`needle_audit_summary.csv`、`external_metrics.csv`、`digital_latency.csv`、`frozen_recommendation.json`、`selection.json`**。
4. **四张直接用于硕士论文初稿的出版级高清图（PNG + PDF，通过字体/排版/碰撞质检）**：
   - **`fig1_r9_nafnet_ablation_pareto.png/.pdf`**：左侧为 NAFNet 递进消融柱状图（`规则 L1 → +S2 → +24k充分收敛+低LR → +复合损失+DC → +2%/3.5%/5% 梯度校准 PatchGAN → +轻度×4蒸馏`），右侧为双域 `假骨架 vs 双线分离 / PSNR` 帕累托跃迁图（标出从旧第 4 列到 R9 新冠军的箭头跃迁）。
   - **`fig2_r9_x8_main_comparison_gray.png/.pdf` & `fig2_r9_x8_main_comparison_hot.png/.pdf`（灰度 + `hot` 伪彩双版论文主对比图！）**：严格只放干净非消融横评——`LQ ×8 (双线性)`、`FD-UNet ×8`、`SSS-PAM ×8`、**`Ours (R9 冻结 NAFNet 主模型)`**、`HQ`（6 张固定展示图，全图 + 96×96 局部放大 + 绝对误差图）。
   - **`fig3_r9_full_fov_143_compare.png/.pdf`**：全视野 `1000 × 979` 大图（`143.png`）对比 `FD-UNet ×8`、`SSS-PAM ×8`、`旧版第 4 列`、**`Ours (R9 冻结 NAFNet 主模型)`** 与 `HQ`（含 3 处 ROI 放大与误差图，直观展示“高锐度高分离 + 干净低幻觉”的双赢）。
5. **`PLAIN_SUMMARY.md`**：直白、诚实的中文总结报告，逐条回答：
   - ① Stage-1 续训到 24k + Stage-2 低 LR（`1.5e-5`，1,200 步）到底把 NAFNet 的 Lab/Duke PSNR、SSIM 拉升了多少？
   - ② 在充分收敛的新底座上，`2% / 3.5% / 5%` 梯度校准 PatchGAN 和 `轻度 ×4 蒸馏` 谁是最佳甜点？相对旧第 4 列和 `FD-UNet ×8` / `SSS-PAM ×8` 各赢了多少？
   - ③ 是否建议立刻用冻结的 R9 NAFNet 冠军模型放行进入最终 10 分钟 `×8` 封存测试集盲测？

---

## 六、Codex 启动前检查清单（Preflight Gate）

Codex 接到本任务书后，按以下顺序自主执行，**无需人工中途干预，除非遇到 GPU OOM、NaN 或复用文件哈希不匹配**：
1. 创建 V9 实验目录与 `source/` 副本，复制本任务书至 `protocol/` 并冻结 `protocol_frozen.json`（校验所有只读资产 SHA-256）；
2. 跑 2-patch preflight 检查（确认 `mask.sum()==1024`、`obs_max_err==0.0`、0-step 梯度标定通过并写入 `grad_check.json`、`SSS-PAM ×8` 权重与 `B4_777/888.npz` 加载正常）；
3. **4 卡并行跑 Phase 1**：GPU 0/1 跑 `R9_S2_Stage1_24k` 双种子续训，同时 GPU 2/3 跑 `SSS-PAM ×8` 全口径评测与 `143.png` 推理；
4. **4 卡并行跑 Phase 2**：12 个 1,200 步短作业（3 波 × ~5.5 分钟 ≈ 18 分钟）全部完成后，自动进入 Phase 3 汇总、全视野推理、针刺审计、统一时延测试、冻结选型与 4 张出版级高清出图；
5. 打印 `V9_COMPLETE` 及推荐冻结 NAFNet 模型相对 `FD-UNet ×8`、`SSS-PAM ×8` 与旧版第 4 列的核心指标对比摘要。
