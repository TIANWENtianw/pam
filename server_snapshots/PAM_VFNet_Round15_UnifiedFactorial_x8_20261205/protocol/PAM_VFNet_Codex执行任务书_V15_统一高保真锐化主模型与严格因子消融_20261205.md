# PAM 稀疏采样微血管重建：Codex 执行任务书 V15（终极统一主模型 + 严格 `2×2` 因子消融 `A < A+B, A+C < A+B+C < A+B+C+D`，彻底打通“高 PSNR/SSIM 量化表”与“高锐度视觉图”合一）

- **版本**：2026-12-05 / V15（毕业论文核心架构与消融实验**终极统一轮**；严格两阶段隔离：**Phase 1 仅在开发集 `Duke 450 valid + Lab 24 valid` 上训练与甜点选型，零读取 `test` 像素**；**Phase 2 冻结全部权重 SHA-256 后，在 `Lab 24 test + Duke 500 test` 上一次性盲测出表出图**）
- **执行者**：服务器端 Codex（`momi@10.26.37.52`）
- **Python 环境**：`/data1/tw/xishu/.venv/bin/python`
- **硬件**：4 × RTX 3090 24 GiB（支持 BF16）
- **⚠️ 启动前硬件前置条件（必查）**：2026-12-05 17:49 实测服务器 `nvidia-smi` 返回退出码 18、PyTorch 报 `Error 804 / Can't initialize NVML`（典型 Linux 内核/用户态 NVIDIA 驱动版本失配）。**请在启动本任务前先重启服务器（或由管理员恢复 4 卡驱动），Stage 0 必须断言 `torch.cuda.device_count() == 4` 方可继续，严禁降级 CPU 跑训练。**
- **新实验根目录**：`/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round15_UnifiedFactorial_x8_20261205/`（严格只读历史目录，绝不修改任何 Round 2–14 历史资产）
- **预计总壁钟时间**：约 **55 – 65 分钟**（Wave 1 四卡并行训练 `A` 与 `A+C` ~30 分钟；Wave 2 四卡并行训练 `A+B`、`A+B+C` 与 `A+B+C+D (1.0%/2.0%)` ~15 分钟；Phase 2 一次性盲测评分 + 出图 ~15 分钟）

---

## 一、本轮 V15 要彻底解决的核心痛点与设计思路

此前 Round 11–14 暴露出一个影响论文说服力的结构性割裂：
1. **图与表“两张皮”**：视觉最锐利的 `V11 (S2 + 5% GAN)` 把杜克/实验室 PSNR 砸低了 `-0.38 ~ -0.62 dB`，而 PSNR/SSIM 全场最高的 `V7.1 CAS (26.04 dB)` 与 `R9 2% (26.44 dB)` 尚未结合彼此优势；
2. **消融表缺少严格正交因子对比（`A < A+B, A+C < A+B+C`）**：此前 `Abl-0` 已经提前内置了 3 通道物理输入与硬 DC，且把过激的 `5%` GAN 和趋于饱和的小微调混在一起，导致难以在 **同一张表里同时展示 PSNR、SSIM、细线保持、双线分离、2px 对比度与低假骨架的全面递进跃升**。

### V15 的破局机制（物理根源 + 甜点融合）
- **回归真正 2022 官方原版 1 通道 NAFNet (`A`) 作为公平零起点**；
- **拆分为三个正交、各自解决一个真实物理瓶颈的核心模块 `B`、`C`、`D`**：
  - **模块 `B`（物理观测引导 + 硬一致性 + 稳健低 LR 域适配）**：将 1 通道马赛克 LQ 升级为 3 通道 `[平滑物理先验, 稀疏观测, 观测掩码]` + 精确硬 DC 写回（`obs_max_err = 0.000000`）+ 低 LR 短步稳健域适配（避免高 LR 遗忘杜克与过拟合实验室）；
  - **模块 `C`（CAS 两阶段自适应因果采样 `512+512` + 跨倍率 `×4→×8` 蒸馏）**：严格保持 `1,024` 点（1.5625%）总预算不变，将 512 个自适应采样点精准投向微血管，并用冻结 `×4` 教师网络指导拓扑恢复——直接拉出 **`+0.86 dB` 以上的巨大 PSNR 余量** 与最低假骨架；
  - **模块 `D`（零初始化轻量 `MDSA` 管状条带注意力 + 低 LR 温和梯度校准 PatchGAN + `BgQuiet`）**：彻底摒弃 R10 暴力 TTUR（会炸假骨架至 18）和 R11 过猛 `5%` GAN（会砸 PSNR `-1.0 dB`），改为在 `A+B+C` 的高 PSNR 底座上挂载 **零初始化 `MDSA` + 极稳健低 LR（`1.5e-5`，1,200 步）温和 `1.0%` / `2.0%` 梯度校准对抗**——仅消耗极小 PSNR 余量（`~0.10–0.18 dB`），即可在 **PSNR 与 SSIM 依然大幅领先 `A`、`A+B`、`2020 原版 FD-UNet` 与 `IR-SDE` 的前提下**，把细线保持、双线分离、2px 对比度与肉眼锐度同步拉满，实现 **“同一个最终统一模型 `A+B+C+D`，既是视觉最震撼主图，又是 PSNR/SSIM/血管分离/低假骨架全面领先的量化冠军”**！

---

## 二、严格因子消融矩阵（全部双种子 `12345 / 23456`，严格 `×8 = 1,024` 点）

| 组别 ID | 因子记号 | 模块组成 | Stage-1 起点与训练配方（杜克 4,050） | Stage-2 配方（60% Lab + 40% Duke） | 预期验证结论 |
|---|---|---|---|---|---|
| **`F0_RawNAFNet_S0_1ch`** | **`A`** | 2022 原版 1 通道 `NAFNet-B0`（`G0`：`use_mask_input=False, use_dc=False`，规则 `8×8` 最近邻 `repeat(8,8)` 输入，纯 L1） | 从零训练 12,000 步（标准 `AdamW 1e-3 → 1e-5`, bs=8, EMA 0.999） | 标准微调 2,000 步（`1e-4 → 1e-6`, 纯 L1） | 真正原始 NAFNet 糊片基线（`obs_max_err > 0`） |
| **`F1_PhysDC_S0_LowLR`** | **`A + B`** | 规则 `8×8` + **模块 B**（3 通道 `[双线性基图, 观测, 掩码]` + 硬 DC + 低 LR 稳健域适配） | **复用** `Round5/S0_Regular_8x8_s{seed}/stage1/final.pt`（12k 已收敛，校验 SHA-256） | 低 LR 稳健域适配 **1,200 步**（`lr=1.5e-5 → 1e-6`, `VesselFidelityLoss + 硬 DC`, EMA 0.995） | **`A + B > A`**（PSNR、SSIM、观测误差归零、假骨架全面胜出） |
| **`F2_CAS_Raw1ch`** | **`A + C`** | **模块 C**（冻结 `FineScoutNet_512` `512+512` 因果采样 + `×4→×8` 特征蒸馏），**不含模块 B**（用 1 通道最近邻散点 Voronoi 填充图直接送入原版 1 通道 `G0`，无掩码通道、无硬 DC） | 从零训练 12,000 步（`L1 + ×4→×8 蒸馏`, bs=8, EMA 0.999） | 标准微调 2,000 步（`1e-4 → 1e-6`, `L1 + 蒸馏`） | **`A + C > A`**（PSNR、细线、双线分离、低假骨架全面大涨） |
| **`F3_CAS_PhysDC_LowLR`** | **`A + B + C`** | **模块 B**（`CleanNormConv` 3 通道物理先验 + 硬 DC + 低 LR 稳健域适配）+ **模块 C**（`CAS 512+512` + `×4→×8` 蒸馏） | **复用** `Round7_1/V7_CAS_FineScout_Distill_s{seed}/stage1/final.pt`（12k 已收敛，校验 SHA-256） | 低 LR 稳健域适配 **1,200 步**（`lr=1.5e-5 → 1e-6`, `VesselFidelityLoss + 蒸馏 + 硬 DC`, EMA 0.995） | **`A + B + C > A + B` 且 `> A + C`**（两域 PSNR、SSIM、细线、双线、低假骨架全线冲顶） |
| **`F4_Unified_GAN010`** | **`A + B + C + D (1.0%)`** | 在 `F3` 基础上叠加 **模块 D**（零初始化 `MDSA` + `BgQuiet` + **1.0%** 梯度校准 PatchGAN） | **复用** `Round7_1/V7_CAS_FineScout_Distill_s{seed}/stage1/final.pt`（零初始化挂 `MDSA`） | 低 LR 精修 **1,200 步**（`lr_backbone=1.5e-5, lr_mdsa=6e-5, lr_D=3e-5`, `VesselFidelityLoss + 蒸馏 + BgQuiet + 1.0% PatchGAN + 硬 DC`） | 候选甜点 1（保真度优先） |
| **`F4_Unified_GAN020`** | **`A + B + C + D (2.0%)`** | 在 `F3` 基础上叠加 **模块 D**（零初始化 `MDSA` + `BgQuiet` + **2.0%** 梯度校准 PatchGAN） | 同上 | 同上，仅对抗梯度校准比例改为 **2.0%** | 候选甜点 2（锐度与保真兼得） |

> **关键实现注意**：
> - `F2_CAS_Raw1ch` 的 1 通道最近邻散点填充（Voronoi fill）用 `scipy.ndimage.distance_transform_edt(~mask, return_distances=False, return_indices=True)` 直接索引 `obs[iy, ix]` 实现（与规则 `8×8` 的 `repeat(8,8)` 几何完全等价、零额外先验平滑、严格 1 通道输入，无掩码、无硬 DC）。
> - `F4_Unified_*` 挂载 `MDSA` 严格复用 `Round11/source/modules_r11.py` 的 `DirectionalResidual`（零初始化恒等断言 `< 1e-5`）与 `BgQuiet` 正则；梯度校准严格复用 `round3_refine.calibrate` 在 step 0 落盘 `grad_cal.json`。

---

## 三、全部只读冻结复用资产（已核验存在，Stage 0 必须校验 SHA-256）

| 资产角色 | 精确只读路径 |
|---|---|
| `S0` Stage-1 底座（供 `A+B`） | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round5_x8Sampling_20261201/runs/S0_Regular_8x8_s{12345,23456}/stage1/final.pt` |
| `CAS` Stage-1 底座（供 `A+B+C` & `A+B+C+D`） | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round7_1_Final_20261203/runs/V7_CAS_FineScout_Distill_s{12345,23456}/stage1/final.pt` |
| 冻结 `FineScoutNet_512`（供 `A+C`, `A+B+C`, `A+B+C+D`） | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round7_FineSup_20261202/runs/FineScoutNet_512_s{12345,23456}/stage2/final.pt` |
| 冻结 `×4` 教师网络（供 `×4→×8` 特征蒸馏） | 同 `Round7_1` / `Round9` 的 `G0` `stride=4` `s{12345,23456}` EMA 权重（复用 `protocol_r9.teacher_path(s)`） |
| 外部 SOTA 封存盲测存档（Phase 2 直接对齐复用） | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round12_x8_FinalBlindTest_20261204/blind/shard{0..3}/`（`Bilinear`, `V11_FDUNet_Orig2020_x8`, `IR_SDE_722k_x8`） |

---

## 四、分阶段执行流程与防泄漏硬门槛

### Phase 1（仅开发集：`Duke 450 valid + Lab 24 valid`，绝对零读取 `test` 像素！）
1. **Stage 0 · 硬件与零初始化预检**：
   - 断言 `torch.cuda.device_count() == 4`、全部复用权重 SHA-256 通过、`test_pixels_read == False`；
   - 断言 `F4_Unified` 零初始化恒等误差 `< 1e-5`、`MDSA` 梯度非零、`int(mask.sum()) == 1024`（`F1/F3/F4` 观测误差 `== 0.0`）；
   - 写出 `protocol_v15_frozen.json`。
2. **Stage 1 · Wave 1（4 卡并行，~30 分钟）**：
   - GPU 0 / 1：`F0_RawNAFNet_S0_1ch` (`A`, seed `12345 / 23456`)；
   - GPU 2 / 3：`F2_CAS_Raw1ch` (`A+C`, seed `12345 / 23456`)。
3. **Stage 2 · Wave 2（4 卡并行，~15 分钟）**：
   - 批次 2a（4 卡）：GPU 0 / 1 跑 `F1_PhysDC_S0_LowLR` (`A+B`, 双种子)；GPU 2 / 3 跑 `F3_CAS_PhysDC_LowLR` (`A+B+C`, 双种子)；
   - 批次 2b（4 卡）：GPU 0 / 1 跑 `F4_Unified_GAN010` (`1.0%`, 双种子)；GPU 2 / 3 跑 `F4_Unified_GAN020` (`2.0%`, 双种子)。
4. **Stage 3 · 开发集统一评判与自动锁定唯一主模型 `F4_Selected`**：
   - 在 `Lab 24 valid` + `Duke 450 valid` 上完成全部 6 组双种子评测，生成 `phase1_valid_factorial_summary.md`；
   - **预注册甜点选型规则（在 `1.0%` 与 `2.0%` 之间二选一，严禁参考测试集！）**：
     - 约束门：① 两域 PSNR 均 **严格高于** `F0 (A)`、`F1 (A+B)`、`2020 原版 FD-UNet ×8` 与 `IR-SDE ×8 + DC`；② 两域假骨架均低于 `10.0`（杜克 `< 11.0`）；
     - 在满足约束门的候选中，选择 **（细线保持 + 双线分离 + 2px 对比）两域均值综合得分更高者** 锁定为唯一最终统一主模型 **`Ours-Unified (A+B+C+D)`**；若两档均未过约束门，则如实记录原因并回退选定 `F3 (A+B+C)` 为保真主模型（绝不篡改标准！）。
   - 写出 **`v15_manifest_frozen.json`** 冻结全部 5 组因子模型（`A, A+B, A+C, A+B+C, F4_Selected`）的权重 SHA-256（此时 `test_pixels_read: false`）。

### Phase 2（冻结后一次性启封封存测试集：`Lab 24 test + Duke 500 test`，零调参、零训练！）
1. **单次前向推理与全指标评分（~10 分钟）**：
   - 用 4 卡分片完成 `A, A+B, A+C, A+B+C, F4_Selected` 双种子在 `Lab 24 test + Duke 500 test` 上的单次推理与 `scoring.score(..., 8, ...)` 评分；
   - 与 Round 12 已封存的 `Bilinear ×8`、`2020 原版 FD-UNet ×8`、`SSS-PAM (IR-SDE 722k) ×8 + DC` 合并，在 35 个独立杜克来源组上执行 **双侧配对 Wilcoxon + Holm-Bonferroni 校正**（核心配对：`A+B vs A`、`A+C vs A`、`A+B+C vs A+B`、`A+B+C vs A+C`、`F4_Selected vs A+B+C`、`F4_Selected vs A`、`F4_Selected vs FD-UNet`、`F4_Selected vs IR-SDE`）；
   - 在 GPU 0 上按统一口径测得 `F4_Selected` 端到端单图时延（含 FineScout + CleanNormConv + MDSA + 硬 DC）。
2. **产出“图、表 100% 统一”的论文第 4 章终极交付物（通过碰撞/对齐/字体三重自动 QA）**：
   - **表 4-3（严格 `2×2` + 最终统一主模型因子消融三线表 `.md / .tex / .csv / .png / .pdf`）**：
     - 5 行严格递增：`A (原版1通道NAFNet)` → `A+B (+物理观测引导与硬DC)` → `A+C (+CAS自适应采样与蒸馏)` → `A+B+C (+B+C联合)` → **`A+B+C+D (本文最终统一主模型)`**，明确标注每一步相对前项的 `Δ` 与 Holm 星号；
   - **表 4-2 升级版（外部 SOTA 横评 `.md / .tex / .csv`）**：将 **`Ours-Unified (A+B+C+D)`** 直接放在 `2020 原版 FD-UNet ×8` 与 `SSS-PAM (IR-SDE 722k) ×8` 旁正面对比；
   - **图 4-2 & 图 4-3 统一视觉主图（中英文双语，Hot/Gray，300 DPI PNG + 矢量 PDF）**：
     - 杜克 4 例（`#179, #88, #5, #319`）与实验室 4 例（`#4, #5, #10, #18`），7 列并排：`FD-UNet ×8` | `IR-SDE ×8 + DC` | `A (原始1通道NAFNet)` | `A+B` | `A+C` | `A+B+C` | **`A+B+C+D (最终统一主模型)`** | `HQ`（配 `96×96` 局部放大、局部绝对误差与一维剖面图），让读者在**同一张图与同一张表里看到完全一致的 `A < A+B, A+C < A+B+C < A+B+C+D` 全面提升**！
   - 写出 **`V15_UNIFIED_SUMMARY.md`** 与 **`final_v15_manifest.json`**（全部 SHA-256）。

---

## 五、严格验收门槛（全部满足方可宣告 V15 COMPLETE）

- [ ] **先验证 4 卡 CUDA 正常**，严禁 CPU 降级运行；`Phase 1` 全程 `test_pixels_read == false`。
- [ ] **全部 5 组因子模型严格双种子完成**，`F1 / F3 / F4` 满足 `obs_max_err == 0.000000` 且 `int(mask.sum()) == 1024`。
- [ ] **如实报告全部因子配对检验结果**（若某一配对某指标未达显著或出现权衡，必须如实呈现在表与摘要中，绝不挑样本或改规则）。
- [ ] **全部图件 100% 通过三重自动视觉审计**（`audit_figure_collisions / audit_panel_alignment / audit_pdf_text` 全 PASS），并保持历史 Round 2–14 目录零改动。
