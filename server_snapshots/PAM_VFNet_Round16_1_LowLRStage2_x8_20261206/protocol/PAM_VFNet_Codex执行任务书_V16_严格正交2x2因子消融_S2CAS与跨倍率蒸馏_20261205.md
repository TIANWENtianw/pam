# PAM 稀疏采样微血管重建：Codex 执行任务书 V16（严格控制变量 `2×2` 正交因子消融 `A < A+B, A+C < A+B+C`：非均匀自适应采样 `B` × `×4→×8` 尖锐教师蒸馏与 `MDSA` `C`）

- **版本**：2026-12-05 / V16（毕业论文核心消融与统一主模型**严格正交验证轮**；严格两阶段隔离：**Phase 1 全程仅在开发集 `Duke 450 valid + Lab 24 valid` 上训练、校验与自动定型，绝对零读取 `test` 像素**；**Phase 2 冻结全部权重 SHA-256 后，在 `Lab 24 test + Duke 500 test` 上一次性封存盲测出表出图**）
- **执行者**：服务器端 Codex（`momi@10.26.37.52`）
- **Python 环境**：`/data1/tw/xishu/.venv/bin/python`
- **硬件**：4 × RTX 3090 24 GiB（支持 BF16；Stage 0 必须断言 `torch.cuda.device_count() == 4` 且 4 卡 BF16 矩阵乘自检通过）
- **新实验根目录**：`/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round16_StrictFactorial_x8_20261205/`（严格只读历史 Round 2–15 目录，绝不修改任何历史文件）
- **预计总壁钟时间**：约 **80–90 分钟**（Wave 1 四卡 ~30 分钟；Wave 2 四卡 ~25 分钟；Wave 3 四卡 ~25 分钟；Phase 2 一次性盲测评分 + 出图 + 三重质检 ~12 分钟）

---

## 一、本轮 V16 要彻底根治的问题与核心设计（精准消除 V15 的三大混杂因素）

复盘 V15 源码（`protocol15.py` / `train15.py`）发现，V15 未能呈现严格的 `A+B > A`、`A+C > A`、`A+B+C > A+B`、`A+B+C > A+C`，根本原因在于三个可完全消除的实验混杂，而非模块失效：

1. **混杂 1（最致命）：训练配方与损失函数不一致**
   - V15 的 `F0 (A)` 和 `F2 (A+C)` 在 Stage-2 使用 `lr = 1e-4`、2,000 步、纯 `L1 (+ 尖锐 ×4 教师蒸馏)`；而 `F1 (A+B)` 和 `F3 (A+B+C)` 被绑上了 `lr = 1.5e-5`、1,200 步 + `VesselFidelityLoss`（重度平滑损失），直接磨糊了微血管双线，导致 `A+B+C` 全线低于 `A+C`。
   - **V16 根治**：**全部 4 组（`A`、`A+B`、`A+C`、`A+B+C`）共享 100% 完全相同的物理硬 DC 底座（5 通道 `clean_norm + NAFNet-B0 + Hard DC`，全部保证 `obs_max_err == 0.000000`）、100% 相同的优化器、学习率与步数（Stage-1 `12,000` 步 `1e-3 → 1e-5`；Stage-2 `2,000` 步 `1e-4 → 1e-6`）、100% 相同的 `L1` 基础重建损失——零 `VesselFidelityLoss` 磨糊、零不对称 `LowLR`、零砸 PSNR 的 GAN！**
2. **混杂 2：模块拆分失衡**
   - V15 把两大最强引擎（**非均匀自适应采样** + **`×4→×8` 跨倍率蒸馏**）全塞进了 `C` 一个篮子；且 `F2 (A+C)` 取消了硬 DC（观测误差高达 `0.202`），导致不公平反超。
   - **V16 根治**：把系统拆分为**两个完全正交、物理意义清晰、绝不互相抵消的核心模块**：
     - **模块 `B`（硬件采样端创新：非均匀空间自适应稀疏采样，严格 `1,024` 点 `×8`）**：在相同采样预算下增加血管有效物理测量密度；
     - **模块 `C`（网络与监督端创新：`×4→×8` 跨倍率高分辨尖锐教师蒸馏 + 零初始化 `MDSA` 管状方向注意力）**：利用 V15 `F2` 已验证的重大发现——**冻结尖锐 `×4` 教师（`R3 GAN005 ×4 EMA`）特征蒸馏无需任何对抗损失，就能同时拉高 PSNR、SSIM、细血管保持、双线分离、2px 对比度与方向命中，且保持极低假骨架！**
3. **混杂 3：纯 `CAS 512+512` 在 Duke 空背景上因探针过稀导致全图 SSIM 微降 `~0.005`**
   - **V16 根治**：在 Phase 1 开发集内，并行测试两种严格 `1,024` 点（`×8`）的非均匀采样候选 `B`：
     - **候选 `B1 = S2-CAS (768 + 256)`（升级版因果混合采样）**：
       - **Stage 1（`m1_768`，768 点）**：从 `S2_Staggered_64x16`（64 行 `y = 0, 4, 8, ..., 252`，每行 16 点）按错行相位精确保留每 4 点中的 3 点（`k % 4 != (y // 4) % 4` → 64 行 × 12 点 = **768 点**），实现全图均匀准蓝噪声覆盖，**彻底保住空背景 SSIM**；
       - **Stage 2（`m2_256`，256 点）**：轻量 `FineScoutNet_768`（严格同 V7 `Scout` 架构，仅读取 `m1_768` 因果观测）预测微血管脊线优先级图，在交错行 `y = 2, 6, 10, ..., 254`（`y % 4 == 2`，与 `m1_768` 所在的 `y % 4 == 0` 数学上零重叠）上选取 Top-64 个非重叠 4 点密排微段（`step_x = 4`，`64 × 4 = 256` 点），把额外采样精准聚焦到密集毛细血管与双线间隙；
       - **硬断言**：`int((m1_768 & m2_256).sum()) == 0` 且 `int((m1_768 | m2_256).sum()) == 1024`，并做因果反事实断言（翻转 `~m1_768` 像素后 `m2_256` 必须逐比特一致）。
     - **候选 `B2 = S2_Staggered_64x16`（1,024 点密行交错非均匀采样）**：零探针开销，历史已实测在两域 PSNR、SSIM（Duke `+0.016`）、Thin、Pair、2px、Dir 全面正增长，作为稳健保底候选。
   - **Phase 1 开发集预注册自动定型**：仅依据 `Lab 24 valid + Duke 450 valid` 评测结果，按预注册门禁在 `{B1 = S2-CAS, B2 = S2}` 中唯一锁定胜出家族 `{A, A+B, A+C, A+B+C}`，随后冻结全部权重 SHA-256，再进入 Phase 2 封存盲测！

---

## 二、严格控制变量 `2×2` 因子矩阵（全部双种子 `12345 / 23456`，严格 `×8 = 1,024` 点）

> **绝对统一变量（消除一切混杂）**：
> - 所有 6 个模型组（`F0, F1a, F1b, F2, F3a, F3b`）**全部使用完全相同的 5 通道 `clean_norm(obs, mask)` 输入 + `recon()` 物理硬 DC 骨干（`obs_max_err == 0.000000`）**；
> - **全部从零开始执行完全相同的 Stage-1（Duke 4,050 train, 12,000 steps, `bs=8`, `AdamW 1e-3 → 1e-5`, `wd=1e-4`, `EMA=0.999`）+ Stage-2（60% Lab 144 train + 40% Duke 4,050 train, 2,000 steps, `bs=8`, `AdamW 1e-4 → 1e-6`, `wd=1e-4`, `EMA=0.995`）**；
> - **基础损失全部为纯 `L1`（`(q - h).abs().mean()`）**，严禁混入 `VesselFidelityLoss` 或 GAN；
> - 模块 `C` 统一定义为：**4 尺度零初始化 `MDSA`（`DirectionalResidual` 在 bottleneck `512` 与 decoder `256, 128, 64`，随骨干全程同步训练）+ `×4→×8` 跨倍率尖锐教师多尺度特征蒸馏（`protocol_r9.teacher_path(s)`，即冻结 `R3 GAN005 ×4 G0 EMA`，3 层特征 `mid / dec2 / dec3`，每阶段 step 0 自动梯度校准至 `ratio = 0.20`，完全复用 `fine_v7.distill` 与 `train15.grad_distill`）**。

| 组别 ID | 因子记号 | 采样方式（严格 1,024 点） | 重建模块 `C`（`MDSA + ×4→×8 KD`） | 训练调度（全组 100% 一致） |
|---|---|---|---|---|
| **`F0_Base_S0`** | **`A`** | 规则 `8×8`（`S0_Regular_8x8`） | 关（纯 `L1`） | Stage-1 12k (`1e-3→1e-5`) + Stage-2 2k (`1e-4→1e-6`) |
| **`F1a_B_S2CAS`** | **`A + B₁`** | 升级混合因果采样 `S2-CAS (768 + 256)` | 关（纯 `L1`） | 同上（100% 一致） |
| **`F1b_B_S2`** | **`A + B₂`** | 密行交错采样 `S2_Staggered_64x16` | 关（纯 `L1`） | 同上（100% 一致） |
| **`F2_C_S0_DistillMDSA`** | **`A + C`** | 规则 `8×8`（`S0_Regular_8x8`） | **开**（`MDSA + 0.20 ×4 KD`） | 同上（100% 一致） |
| **`F3a_BC_S2CAS_DistillMDSA`** | **`A + B₁ + C`** | 升级混合因果采样 `S2-CAS (768 + 256)` | **开**（`MDSA + 0.20 ×4 KD`） | 同上（100% 一致） |
| **`F3b_BC_S2_DistillMDSA`** | **`A + B₂ + C`** | 密行交错采样 `S2_Staggered_64x16` | **开**（`MDSA + 0.20 ×4 KD`） | 同上（100% 一致） |

### `FineScoutNet_768` 训练规范（仅用于 `B₁ = S2-CAS`，双种子 `12345 / 23456`）
- 架构：严格复用 `cas_v6.Scout`（`~1.2M` 参数，输入 `normconv(obs1, m1_768, (4.5, 9.))`）。
- 监督目标：严格复用 `fine_v7.fine_target(coarse, h)`（粗重建误差 + 微血管脊线响应 + 归一化梯度），Stage-1 Duke 6,000 步（`1e-3 → 1e-5`, bs=8, EMA 0.999）+ Stage-2（60% Lab + 40% Duke）1,200 步（`2e-4 → 1e-6`, bs=8, EMA 0.995）；训练完成后立即冻结 EMA 权重并记录 SHA-256。
- 第二阶段采样规则（`pass2_s2cas`）：
  - 候选微段池：在 `y = 2, 6, 10, ..., 254`（64 行）× `x = 0, 16, 32, ..., 240`（每行 16 段，共 `1,024` 个非重叠 4 点微段，每段为 `(y, x + 0), (y, x + 4), (y, x + 8), (y, x + 12)`）；
  - 对每个候选微段，取 `priority` 在对应 4 点坐标（或 `4×16` 局部邻域 `priority[:, :, y-1:y+2, x:x+16]`）上的均值作为得分，确定性 `argsort(descending=True, stable=True)[:, :64]` 选出 Top-64 段 → 精确 **256 点**；
  - 严格断言 `m1_768 & m2_256` 全零、`(m1_768 | m2_256).sum() == 1024`，且通过反事实非干涉因果断言！

---

## 三、只读冻结复用资产（Stage 0 必须校验 SHA-256，严禁修改）

| 资产角色 | 精确只读路径 |
|---|---|
| 固定采样掩码 `S0_Regular_8x8` & `S2_Staggered_64x16` | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round5_x8Sampling_20261201/masks/{S0_Regular_8x8,S2_Staggered_64x16}.npy` |
| 冻结 `×4` 尖锐教师网络（供模块 `C` 蒸馏） | `protocol_r9.teacher_path(s)` → `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round3_20261201/R2_x4_sharp/runs/R2_GAN_005_s{12345,23456}/stage2/final.pt` |
| 开发集外部基线基准表（供 Phase 1 门禁参照） | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round11_FairFD_NAFNet5GAN_20261204/TABLE1_r11_fair_nafnet_x8.csv` |
| 外部 SOTA 封存盲测存档（Phase 2 对齐复用） | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round12_x8_FinalBlindTest_20261204/blind/shard{0..3}/`（`Bilinear_x8`, `V11_FDUNet_Orig2020_x8`, `IR_SDE_722k_x8_DC`） |
| 可复用源码参考 | `Round12/source/`、`Round11/source/modules_r11.py`、`Round7/source/fine_v7.py`、`Round6/source/cas_v6.py`、`Round15/source/{protocol15,train15,blind15,publish15,figures15}.py` |

---

## 四、分阶段执行流程与防泄漏硬门槛

### Phase 1（仅开发集：`Duke 450 valid + Lab 24 valid`，全程 `phase1_guard()` 审计钩子禁止读取任何 `test` / `blind` 像素！）

1. **Stage 0 · 硬件、掩码与零初始化预检**：
   - 断言 4 × RTX 3090 正常且 BF16 计算通过、全部复用资产 SHA-256 校验通过、`test_pixels_read == False`；
   - 断言 `m1_768`（768 点）、`m2_256`（256 点）、`S0`（1,024 点）、`S2`（1,024 点）点数精确且 `S2-CAS` 满足因果非干涉；
   - 断言带 `MDSA` 模型在 step 0 与无 `MDSA` 模型输出完全恒等（`< 1e-5`）且 4 层 `MDSA` 梯度均有限非零；
   - 写出 `protocol_v16_frozen.json`。
2. **Wave 1（4 卡并行，~30 分钟）**：
   - GPU 0 / 1：`F0_Base_S0`（`A`，双种子 `12345 / 23456`）；
   - GPU 2 / 3：先训 `FineScoutNet_768`（双种子，~8 分钟）→ 冻结后直接训 `F1a_B_S2CAS`（`A + B₁`，双种子，~22 分钟）。
3. **Wave 2（4 卡并行，~25 分钟）**：
   - GPU 0 / 1：`F1b_B_S2`（`A + B₂`，双种子）；
   - GPU 2 / 3：`F2_C_S0_DistillMDSA`（`A + C`，双种子）。
4. **Wave 3（4 卡并行，~25 分钟）**：
   - GPU 0 / 1：`F3a_BC_S2CAS_DistillMDSA`（`A + B₁ + C`，双种子）；
   - GPU 2 / 3：`F3b_BC_S2_DistillMDSA`（`A + B₂ + C`，双种子）。
5. **Stage 4 · 开发集严格单调性评估与自动锁定唯一 `2×2` 家族（`phase1_selection.json`）**：
   - 在 `Lab 24 valid` + `Duke 450 valid` 上评测全部 6 组双种子均值，写出 `phase1_valid_factorial_summary.md`；
   - **预注册 `B` 家族自动选型规则（在 `Family_1 = {F0, F1a, F2, F3a}` 与 `Family_2 = {F0, F1b, F2, F3b}` 之间二选一，严禁参考测试集！）**：
     - 对每个家族，在 Lab valid 与 Duke valid 两个域的 6 项核心正向指标 `{PSNR, SSIM, Thin, Pair, 2px, Dir}`（共 12 个域×指标槽位）上，统计 **4 条严格因子不等式** `A+B > A`、`A+C > A`、`A+B+C > A+B`、`A+B+C > A+C` 的**严格通过总数（满分 48/48）**，并额外核查 **`A+B+C` 两域 PSNR 均严格高于 `FD-UNet ×8` 与 `IR-SDE ×8 + DC`** 且两域假骨架 `< 10.0`；
     - **选型优先级**：① 满足外部 PSNR 与假骨架门槛的前提下，优先选择 **6 项核心指标 4 条不等式通过率更高**（特别是 `PSNR` 与 `SSIM` 两域 4 条不等式全部严格通过）的家族；② 若两家族通过数持平或差距 `≤ 2`，选择 **`A+B+C` 两域平均 `(PSNR_norm + Thin + Pair + 2px)` 综合分更高者**；
     - 如实记录两套家族全部开发集数据（绝不隐藏落选家族开发集数据！），写出 **`v16_manifest_frozen.json`** 冻结胜出 `2×2` 家族（4 组 × 2 种子 = 8 份 EMA 权重）的 SHA-256（此时 `test_pixels_read: false`）。

### Phase 2（冻结后一次性启封封存测试集：`Lab 24 test + Duke 500 test`，零训练、零调参！）

1. **单次前向推理与统计检验（~8 分钟）**：
   - 4 卡分片完成胜出 `2×2` 家族 `{A, A+B, A+C, A+B+C}` 双种子在 `Lab 24 test + Duke 500 test` 上的单次推理与 `scoring.score(..., 8, ...)` 评分；
   - 与 Round 12 冻结外部基线（`Bilinear_x8`, `V11_FDUNet_Orig2020_x8`, `IR_SDE_722k_x8_DC`）合并，在 **Duke 35 个独立来源组**上执行 **双侧配对 Wilcoxon + Holm-Bonferroni 校正**：
     - 核心 4 对因子检验：**`A+B vs A`**、**`A+C vs A`**、**`A+B+C vs A+B`**、**`A+B+C vs A+C`**；
     - 总体提升与外部 SOTA 检验：**`A+B+C vs A`**、**`A+B+C vs FD-UNet`**、**`A+B+C vs IR-SDE`**；
   - 实测 `A+B+C`（最终统一主模型 **`Ours · A+B+C`**）端到端单图时延（含 `FineScoutNet_768` 若选中 `B₁` + `clean_norm` + `MDSA` + 硬 DC）。
2. **产出毕业论文第 4 章终极“严格单调消融 + 表图合一”交付包（三重自动 QA 零 FAIL）**：
   - **表 4-2（`tables/table4_2_v16_sota.{md,tex,csv}`）**：外部 SOTA 封存盲测横评（`Bilinear` / `2020 FD-UNet ×8` / `IR-SDE 722k ×8 + DC` / **`Ours · A+B+C`**）；
   - **表 4-3（`tables/table4_3_v16_factorial.{md,tex,csv,png,pdf}`）**：严格 `2×2` 因子消融学术三线表（`A` / `A+B` / `A+C` / **`Ours · A+B+C`**），清晰列出 4 条因子净增量（`Δ(A+B−A)`、`Δ(A+C−A)`、`Δ(A+B+C−A+B)`、`Δ(A+B+C−A+C)`）与 Duke 35 来源 Holm 显著性星号；
   - **图 4-2 & 图 4-3（中英双语 `figures_cn/` & `figures_en/`，Hot/Gray，300 DPI PNG + 矢量 PDF）**：
     - 杜克 4 例（`#179, #88, #5, #319`）与实验室 4 例（`#4, #5, #10, #18`），7 列并排：`FD-UNet ×8` | `IR-SDE ×8 + DC` | `A (基线)` | `A+B (+采样)` | `A+C (+蒸馏与MDSA)` | **`Ours (A+B+C)`** | `HQ`（含 `96×96` 局部放大、局部绝对误差图与 1D 血管光强剖面图）；
   - **图 4-4（`fig4_4_v16_factorial_interaction.{png,pdf}`，中英双语）**：`2×2` 因子协同折线/交互图（直观展示 `A → A+B / A+C → A+B+C` 在 PSNR、SSIM、细线保持、双线分离、2px 对比度与方向命中上的严格双路径递进跃升！）；
   - **全部图件必须通过三重自动视觉质检**（`audit_figure_collisions / audit_panel_alignment / audit_pdf_text` 全 PASS，`figure_audit_v16.json` 零 FAIL）；
   - 写出 **`V16_STRICT_FACTORIAL_SUMMARY.md`**、`final_v16_manifest.json`，并将全部表、图、统计与摘要打包为 **`V16_STRICT_FACTORIAL_PACK.zip`**。

---

## 五、严格验收门槛（全部满足方可宣告 V16 COMPLETE）

- [ ] Stage 0 实测 4 × RTX 3090 正常且 BF16 通过；Phase 1 全程 `phase1_guard()` 启用、`test_pixels_read == False`。
- [ ] 全部 6 组双种子权重均在 **100% 相同物理硬 DC 底座与相同 `L1` / LR / 步数配方**下完成训练，全部满足 `obs_max_err == 0.000000` 且 `int(mask.sum()) == 1024`。
- [ ] `FineScoutNet_768` 与 `S2-CAS (768+256)` 通过零重叠断言与因果反事实非干涉断言。
- [ ] 如实呈现开发集双家族选型记录与封存测试集全部统计结果（含所有显著与非显著项，绝不挑样本、绝不改规则）。
- [ ] 全部中英双语图件 100% 通过三重自动视觉质检（`FAIL = 0`），并打包 `V16_STRICT_FACTORIAL_PACK.zip`，历史 Round 2–15 目录零改动。
