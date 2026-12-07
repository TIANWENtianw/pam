# PAM 稀疏采样微血管重建：Codex 执行任务书 V12（收官终局：S0 同网格正面单挑 + `×8` 封存测试集一次性盲测与完整模块消融终榜）

- **版本**：2026-12-04 / V12（毕业论文实验**最终收官轮**；严格分为两个隔离阶段：**Phase 1 仅在开发集上训练并冻结 `V12 PAM-VFNet (S0 标准 8×8)`**；**Phase 2 冻结全部 12 组模型后，一次性启封 `Lab 24 test + Duke 500 test` 封存测试集**，产出毕业论文最终横评三线表、完整逐模块消融三线表、统计显著性检验与出版级高清成品图）
- **执行者**：服务器端 Codex（`momi@10.26.37.52`）
- **Python 环境**：`/data1/tw/xishu/.venv/bin/python`
- **硬件**：4 × RTX 3090 24 GiB（支持 BF16）
- **新实验根目录**：`/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round12_x8_FinalBlindTest_20261204/`（绝不修改任何历史实验目录）
- **预计总壁钟时间**：约 **30 – 40 分钟**（Phase 1 训练 ~10 分钟；Phase 2 一次性盲测推理 + 评分 + 出图 ~20–25 分钟）

---

## 一、本轮 V12 两大核心任务（彻底堵死答辩所有可能漏洞）

1. **Phase 1（~10 分钟，绝对零读取 `test` 集）：补齐 `V12_PAM_VFNet_S0_BgQuiet_GAN005`（标准 `8×8` 同网格正面单挑）**
   - 直接将 V11 冻结冠军的完整架构（`NAFNet-B0 + MDSA + ObsDist-HF-SkipGate + 硬 DC + VesselFidelityLoss + BgQuiet + 满血 5% PatchGAN`）装到 **`S0 (标准 8×8)` 各向同性网格**上（复用 Round 5 现成 `S0_Regular_8x8_s{12345,23456}/stage1/final.pt` 零初始化起步，仅跑 Stage-2 3,000 步双种子，2 卡并行约 10 分钟）；
   - **两大不可替代的论文价值**：
     1. 与 `2020 原版 FD-UNet ×8`、`SSS-PAM (IR-SDE 722k) ×8` 使用 **100% 完全一致的 `8×8` 采样点**，彻底堵死审稿人“换了采样方式占便宜”的质疑；
     2. 物理上彻底解决 `S2 (64×16)` 慢轴 16 px 间距导致 `field_09` 蓝圈竖向分支丢失的问题，在同一套 `8×8` 网格上与 `IR-SDE` 和 `2020 FD-UNet` 正面对决！
   - Phase 1 结束后立即在开发集（`Lab 24 valid` + `Duke 450 valid`）验货并落盘冻结 SHA-256（此时 `test_pixels_read: false`）。

2. **Phase 2（~20–25 分钟，零训练）：一次性启封 `×8` 封存测试集（`Lab 24 test` + `Duke 500 test`）**
   - 在 **全部 12 组冻结权重 SHA-256 落盘写入 `blindtest_manifest_frozen.json` 之后**，严格执行**单次、零调参、零重训**的封存测试集前向推理与评分；
   - 同步输出毕业论文所需的两张硬核终极三线表：
     - **表 1（外部公平横向对比终榜）**：`Bilinear ×8`、`2020 原版 FD-UNet ×8`、`SSS-PAM (IR-SDE 722k) ×8` vs **`Ours-S0` (`V12 PAM-VFNet S0`, 100% 同网格)**、**`Ours-Fidelity` (`R9 S2 2%`)**、**`Ours-PAM-VFNet` (`V11 PAM-VFNet S2`)**、**`Ours-CAS` (`V7.1 CAS`)**；
     - **表 2（完整逐模块递进消融终榜，铁证每一项创新在基础 NAFNet 之上均有真实提升）**：
       - `Abl-0`：`S0_Regular_8x8`（基础 Vanilla NAFNet-B0，规则 8×8，纯 L1）
       - `Abl-1`：`S2_Staggered_64x16`（`+ S2 密行交错采样`，纯 L1）
       - `Abl-2`：`R8_S2_CompDC`（`+ 微血管复合损失 + 硬 DC`，0% GAN）
       - `Abl-3`：`SB_BestGeom_GAN005`（`+ 5% 梯度校准 PatchGAN`）
       - `Abl-4`：`V11_NAFNet_MDSA_GAN005`（`+ MDSA 多方向管状条形模块`）
       - `Abl-5`：`V11_PAM_VFNet_Full_GAN005`（`+ ObsDist-HF-SkipGate 观测距离高频跳连门控`）
       - `Abl-6`：`V11_PAM_VFNet_BgQuiet_GAN005`（`+ BgQuiet 纯背景静默正则`，完整主模型）
       - 另配同网格纯架构对照：`Abl-0 (Vanilla NAFNet S0 纯 L1)` vs **`V12 PAM-VFNet S0 + BgQuiet + 5% GAN`**！

---

## 二、全部只读冻结资产清单（已逐一核验存在，启封前必须校验 SHA-256）

| 组别 ID | 论文角色 | 精确权重路径（均为双种子 `12345 / 23456` 或双流 `777 / 888`） |
|---|---|---|
| `Bilinear_x8` | 经典插值基线 | 规则 `8×8` 精确双线性插值（无权重） |
| `V11_FDUNet_Orig2020_x8` | **2020 原版 FD-UNet ×8**（BN+MSE+直接输出，无硬 DC） | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round11_FairFD_NAFNet5GAN_20261204/runs/V11_FDUNet_Orig2020_x8_s{12345,23456}/stage2/final.pt` |
| `IR_SDE_722k_x8` | **SSS-PAM (IR-SDE 722k) ×8**（原输出 + 规则 DC） | `/data1/tw/xishu/PAM_Training/runs/pam_ssspam_duke_x8_700k_ddp/checkpoints/step_700000.pt`（流 `777` & `888`，100 步标准逆向采样） |
| `S0_Regular_8x8` | **Abl-0**：基础 Vanilla NAFNet (规则 8×8, 纯 L1) | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round5_x8Sampling_20261201/runs/S0_Regular_8x8_s{12345,23456}/stage2/final.pt` |
| `S2_Staggered_64x16` | **Abl-1**：`+ S2 密行交错采样` (纯 L1) | `.../PAM_VFNet_Round5_x8Sampling_20261201/runs/S2_Staggered_64x16_s{12345,23456}/stage2/final.pt` |
| `R8_S2_CompDC` | **Abl-2**：`+ 微血管复合损失 + 硬 DC` (0% GAN) | `.../PAM_VFNet_Round8_S2GAN_Upgrade_20261203/runs/R8_S2_CompDC_s{12345,23456}/stage2/final.pt` |
| `SB_BestGeom_GAN005` | **Abl-3**：`+ 5% 梯度校准 PatchGAN`（旧第 4 列） | `.../PAM_VFNet_Round5_x8Sampling_20261201/runs/SB_BestGeom_GAN005_s{12345,23456}/stage2/final.pt` |
| `V11_NAFNet_MDSA_GAN005` | **Abl-4**：`+ MDSA 多方向管状条形模块` | `.../PAM_VFNet_Round11_FairFD_NAFNet5GAN_20261204/runs/V11_NAFNet_MDSA_GAN005_s{12345,23456}/stage2/final.pt` |
| `V11_PAM_VFNet_Full_GAN005` | **Abl-5**：`+ ObsDist-HF-SkipGate 跳连门控` | `.../PAM_VFNet_Round11_FairFD_NAFNet5GAN_20261204/runs/V11_PAM_VFNet_Full_GAN005_s{12345,23456}/stage2/final.pt` |
| `V11_PAM_VFNet_BgQuiet_GAN005` | **Abl-6 / 主推 S2 冠军**：`+ BgQuiet 纯背景静默` | `.../PAM_VFNet_Round11_FairFD_NAFNet5GAN_20261204/runs/V11_PAM_VFNet_BgQuiet_GAN005_s{12345,23456}/stage2/final.pt` |
| `R9_S2_FC_GAN002` | **高保真低幻觉工作点**：低 LR 2% PatchGAN | `.../PAM_VFNet_Round9_NAFNet_FullConv_x8_20261203_191502/runs/R9_S2_FC_GAN002_s{12345,23456}/stage2/final.pt` |
| `V7_CAS_FineScout_Distill` | **自适应低幻觉扩展方案**：FineScout + 蒸馏 | `.../PAM_VFNet_Round7_1_Final_20261203/runs/V7_CAS_FineScout_Distill_s{12345,23456}/stage2/final.pt`<br>配套 `FineScoutNet_512_s{12345,23456}/stage2/final.pt`（Round 7） |
| **`V12_PAM_VFNet_S0_BgQuiet_GAN005`** | **本轮 Phase 1 新训（100% 同 `8×8` 网格正面单挑）** | 本轮 Phase 1 从 `S0_Regular_8x8_s{12345,23456}/stage1/final.pt` 零初始化训出并冻结后加入 Phase 2 |

> **源码复用**：直接复制并复用 `PAM_VFNet_Round11_FairFD_NAFNet5GAN_20261204/source/`（`modules_r11.py`、`train_r11.py`、`fd_original_v6.py`、`scoring.py`）与 `PAM_VFNet_Round9_NAFNet_FullConv_x8_20261203_191502/source/`（`irsde_r9.py`）以及 `PAM_VFNet_Round7_1_Final_20261203/source/`（`fine_v7.py`）。

---

## 三、严格的防泄漏隔离纪律（Phase 1 与 Phase 2 物理分段）

1. **Phase 1（训练与开发集验证）**：
   - **严禁读取 `duke/test` 或 `lab/test` 任意像素**；所有 Phase 1 日志、收据与 `phase1_valid_summary.json` 必须显式记录 `"test_pixels_read": false`。
   - Preflight 必须通过：① 零初始化恒等断言 `max(abs(V12_S0(x) - BaseNAFNet_S0(x))) < 1e-5`（FP32 & BF16）；② 新增模块 `MDSA` / `SkipGate` 梯度非零断言；③ 0-step `5.0%` PatchGAN 梯度标定落盘至 `grad_check_s0.json`；④ `int(mask.sum()) == 1024` 且 `obs_max_err == 0.0`。
   - 训练配置与 `V11_PAM_VFNet_BgQuiet_GAN005` 100% 镜像一致（仅采样掩膜/距离图/Delaunay 矩阵和 Stage-1 起点改为 `S0_Regular_8x8`）：`lr_G_backbone=2.5e-5`、`lr_G_modules=1.0e-4`、`lr_D=5.0e-5`、余弦退火至 `1e-6`、3,000 步、EMA 0.995、BF16、`VesselFidelityLoss + BgQuiet + 5% PatchGAN + 硬 DC`。
   - Phase 1 完成后，立刻在开发集（`Lab 24 valid` + `Duke 450 valid`）评测并渲染 `fig3_valid_field09_s0_check.png/.pdf`（重点检验 `field_09` 蓝圈竖向分支与 `Duke 2` 竖向分支是否完美保留！），随后写出 **`blindtest_manifest_frozen.json`** 锁死全部 12 组模型的精确路径与 SHA-256。
2. **Phase 2（一次性封存测试集盲测）**：
   - **只有在 `blindtest_manifest_frozen.json` 写完并校验所有 23 个权重文件 SHA-256 全部通过后**，才允许首次读取 `lab/test`（24 张，3 独立视野）与 `duke/test`（500 张，独立来源）；
   - **绝对禁止**在读取测试集后做任何调参、挑种子、换检查点、删组或重训！所有 12 组模型的全部指标原样、透明落盘；
   - 必须通过 4 卡并行加速 `SSS-PAM (IR-SDE 722k) ×8` 在 500 张 `duke/test` 上的推理（每卡分片 125 张 × 2 流，约 10 分钟内即可跑完！），并同步记录真实统一端到端耗时。

---

## 四、Phase 2 封存测试集统计检验与论文成品图表交付清单

1. **核心统计检验（`statistical_tests_blindtest.csv` & `.md`）**：
   - 在 `Lab 24 test`（按视野与逐图）和 `Duke 500 test`（按来源与逐图）上，对关键指标（`PSNR`、`SSIM`、`双线分离率`、`细线保持率`、`位置走向联合命中`、`2px 对比度`、`假骨架`）执行 **配对 Wilcoxon 符号秩检验 + Holm-Bonferroni 多重校正**，覆盖核心对照：
     - `V12 PAM-VFNet (S0 8×8)` vs `2020 原版 FD-UNet ×8` / `SSS-PAM ×8` / `Vanilla NAFNet S0 (Abl-0)`；
     - `V11 PAM-VFNet (S2)` vs `2020 原版 FD-UNet ×8` / `SSS-PAM ×8` / `Vanilla NAFNet S2 (Abl-1)` / `旧第 4 列 (Abl-3)`；
     - `R9 S2 2%` & `V7.1 CAS` vs `2020 原版 FD-UNet ×8` / `SSS-PAM ×8`。
2. **两张直接用于毕业论文正文的封存测试集终极三线表**：
   - **`TABLE1_blindtest_x8_sota.md` & `.csv`**（外部 SOTA 横向公平对比终榜，含 `Lab 24 test` + `Duke 500 test` 双域全部指标、双种子 ± 标准差、显著性星号与端到端时延）；
   - **`TABLE2_blindtest_x8_ablation.md` & `.csv`**（从基础 `Vanilla NAFNet (Abl-0)` 到完整 `PAM-VFNet (Abl-6)` 的逐模块递进消融终榜，含每一步相对上一步的精确 Δ 增益！）；
   - 配套 `blindtest_per_seed.csv`、`blindtest_per_field.csv`、`blindtest_per_patch.csv`、`needle_audit_blindtest.csv`、`digital_latency.csv`。
3. **四套出版级高清论文成品图（PNG + PDF，均通过字体/排版/碰撞质检）**：
   - **`fig1_blindtest_x8_sota_hot.png/.pdf` & `fig1_blindtest_x8_sota_gray.png/.pdf`（封存测试集主对比图，灰度 + `hot` 双版！）**：
     - 7 列干净横评：**`LQ ×8 (双线性)` | `2020 原版 FD-UNet ×8` | `SSS-PAM ×8 (IR-SDE)` | `Ours-S0 (V12 同 8×8 网格)` | `Ours-Fidelity (R9 2%)` | `Ours-S2 (V11 完整 PAM-VFNet)` | `HQ`**；
     - 展示 6 张封存测试集代表样本（`Lab test` 3 个独立视野各选 1 张高血管对比干净样本 + `Duke test` 3 个不同来源干净样本，**严禁按模型胜负挑图，完全仅由 HQ 血管清晰度与背景干净度自动选出并在 `gallery_selection_hq_only.json` 记录规则**），每图含全图 + 96×96 ROI + 局部绝对误差图。
   - **`fig2_blindtest_x8_ablation_bar.png/.pdf`（封存测试集递进模块消融柱状图！）**：
     - 清晰展示 `2020 FD-UNet`、`SSS-PAM` 对比 `Abl-0 (NAFNet S0 L1) → Abl-1 (+S2) → Abl-2 (+复合+DC) → Abl-3 (+5% GAN) → Abl-4 (+MDSA) → Abl-5 (+SkipGate) → Abl-6 (+BgQuiet)` 以及 `V12 (S0 完整 PAM-VFNet)` 在双域核心指标上的递进跃升！
   - **`fig3_valid_field09_s0_check.png/.pdf`**：开发集 `field_09` 与 `Duke 2` 竖向血管专检对比（`2020 FD-UNet` | `IR-SDE` | `V11 S2` | **`V12 S0 (同 8×8 网格)`** | `V7.1 CAS` | `HQ`），直观验证同网格下 `V12 S0` 完美保住蓝圈竖向分支且画质全面领先！
4. **`BLIND_TEST_SUMMARY.md`（通俗直白、可直接引用进硕士论文结论章的终极总结报告）** + `deliverables_manifest.json` + `execution_log.md`。

---

## 五、Codex 启动流程

1. 创建 `PAM_VFNet_Round12_x8_FinalBlindTest_20261204/`，复制源码并冻结 `protocol_frozen.json`；
2. **Phase 1（`test_pixels_read = false`）**：完成 `V12_PAM_VFNet_S0_BgQuiet_GAN005` 的零初始化 + 0-step 标定 preflight，在 GPU 0/1 并行训完双种子（~10 分钟），评估开发集、生成 `fig3_valid_field09_s0_check` 并冻结写入 `blindtest_manifest_frozen.json`；
3. **Phase 2（一次性启封封存测试集）**：校验全部 23 个冻结权重 SHA-256 后，4 卡并行跑完 12 组模型在 `Lab 24 test + Duke 500 test` 上的单次前向推理、多核 CPU 评分、Wilcoxon/Holm 检验、两张三线表与全部高清出版图；
4. 输出 `V12_BLIND_TEST_COMPLETE` 及封存测试集最终摘要。
