# PAM 稀疏采样微血管重建：Codex 执行任务书 V11（2020 原版 FD-UNet 公平横评 + NAFNet 架构模块创新 × 满血 5% PatchGAN 进阶）

- **版本**：2026-12-04 / V11（严格回归硕士论文核心主线——**① 补齐完全公平的 2020 原版 `FD-UNet ×8` 外部基线；② 坚定沿着 `NAFNet + 架构模块创新 + 满血 5% PatchGAN` 路线继续实质性提升**，绝不削弱 5% PatchGAN 视觉锐度）
- **执行者**：服务器端 Codex（`momi@10.26.37.52`）
- **Python 环境**：`/data1/tw/xishu/.venv/bin/python`
- **硬件**：4 × RTX 3090 24 GiB（支持 BF16）
- **新实验根目录**：`/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round11_FairFD_NAFNet5GAN_20261204/`（如重名追加时间戳，绝不覆盖历史目录）
- **预计总算力预算**：约 **1.5 – 2.0 GPU·小时**（4 卡并行约 **25 – 35 分钟**壁钟时间，含增量评测与出图）

---

## 一、科学动机（直击硕士论文两大核心痛点）

1. **痛点 1（横向对比必须绝对公平——补齐真正的 2020 原版 `FD-UNet ×8`）**：
   - 此前 `×8` 表中的 `FD-UNet-inspired ×8`（`26.47 dB`）被额外加入了去 BN、全局残差、L1 损失、硬 DC、EMA 与两阶段微调等全套现代技巧（在 Round 6 的 `×4` 审计中已证实这种魔改人为抬高了 `+2.05 dB`），导致论文横向对比极度不公平；
   - 本轮直接复用 Round 6 已审计通过的 **`fd_original_v6.py`（`FDOriginal`：严格 2020 Guan et al. IEEE TMI 原版——BatchNorm2d + MSE 损失 + 直接输出，无全局残差、无硬 DC）** 在 `×8` 上训练双种子，形成 **100% 公平、忠实原论文的外部 SOTA 横评矩阵**（`双线性 ×8`、`2020 原版 FD-UNet ×8`、`SSS-PAM IR-SDE 722k ×8`）。
2. **痛点 2（在 `NAFNet + 复合损失 + 硬 DC + 5% PatchGAN` 第 4 列基础上做真正的架构模块创新，而非削弱锐度）**：
   - Round 8–10 视觉复核证实：单纯把 5% PatchGAN 削弱到 1%/2% 或缩短步数虽拉高 PSNR，但肉眼清晰度反而不如原有 5% PatchGAN（第 4 列）；
   - 同时，当前第 4 列的骨干仍是原版 `NAFNet-B0`（仅用各向同性 `3×3` 深度卷积，尚未嵌入针对管状微血管的结构创新模块）；
   - 本轮**保留完整 28 块 `NAFNet-B0` 骨干与完整 3,000 步 `5% PatchGAN` 锐化冲击力**，在骨干内部通过 **零初始化残差旁路（Zero-Init Residual）** 无损接入两项面向 PAM 微血管的原创架构模块（step 0 恒等映射，100% 继承预训练 `S2 Stage-1` 权重，绝不重复 Round 2 删减深度块的历史错误！）：
     - **模块 1：`MDSA`（多方向管状条形注意力残差块）**：在瓶颈层与解码器中嵌入平行 **`1×9`（水平）、`9×1`（垂直）与 `3×3` 空洞（dilation=2）** 条形深度卷积分支 + 通道门控融合，跨越稀疏采样间隔沿血管走向聚合上下文，提升细血管连续性与分支保真度；
     - **模块 2：`ObsDist-HF-SkipGate`（观测距离引导的高频跳连门控）**：在编码器→解码器各尺度跳连处，利用观测掩膜与归一化距离图动态调制高频跳连特征（血管近观测区强化锐利边缘传导、远离观测的纯黑背景空洞区抑制噪声泄露），在**不削弱 5% PatchGAN 锐度**的前提下降低背景假骨架并拉升 PSNR/SSIM！

---

## 二、只读复用资产清单（开训前校验存在与 SHA-256）

| 资产名称 | 精确服务器路径 | 用途 |
|---|---|---|
| 2020 原版 FD-UNet 源码 | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round6_CASPAM_20261202/source/fd_original_v6.py` | 严格 2020 原版 `FDOriginal`（BN + MSE + 直接输出） |
| `S2 (64×16)` 固定掩膜、距离图与 Delaunay 矩阵 | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round5_x8Sampling_20261201/masks/S2_Staggered_64x16.npy`<br>`.../S2_Staggered_64x16_distance.npy`<br>`.../S2_Staggered_64x16_delaunay_csr.npz` | 与第 4 列（`SB_BestGeom_GAN005`）完全同采样配对 |
| `S2 Stage-1` 12k 预训练共同起点 | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round5_x8Sampling_20261201/runs/S2_Staggered_64x16_s{12345,23456}/stage1/final.pt` | 所有 V11 NAFNet 架构创新组的严格共同初始化起点（通过 `strict=False` 加载全量 NAFNet 权重，新增 MDSA/SkipGate 末层零初始化保证 step 0 输出与原 NAFNet 逐位等价） |
| 已有历史对照表与预测（免重复重算） | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round10_IsoTTUR_x8_20261204/TABLE1_r10_iso_ttur_x8.csv`<br>`.../PAM_VFNet_Round9_NAFNet_FullConv_x8_20261203_191502/metrics/`<br>`.../PAM_VFNet_Round5_x8Sampling_20261201/runs/SB_BestGeom_GAN005_s{12345,23456}/` | 直接复用 `双线性`、`SSS-PAM IR-SDE ×8`、`旧第 4 列 (SB_BestGeom_GAN005)`、`R9 S2 2%/5%`、`V7.1 CAS` 评分，**本轮 CPU 仅增量评 4 个 V11 新组（8 个 checkpoint）** |
| 官方评分、针刺筛查与画图源码 | `/data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round9_NAFNet_FullConv_x8_20261203_191502/source/` | 严格沿用统一 `scoring.py`、`VesselFidelityLoss`、针刺审计与统一计时口径 |

---

## 三、硬纪律（不可违背）

1. **封存测试集绝对零读取**：`"test_pixels_read": false, "blind_test_run": false`。
2. **协议冻结不可变**：开训前冻结 `protocol_frozen.json`，训练期间禁止原地修改。
3. **零初始化恒等性断言（Preflight 硬门控）**：在 `step = 0`（优化器更新为 0）必须代码断言 `max(abs(V11_MDSA(x) - BaseNAFNet(x))) < 1e-5` 且 `max(abs(V11_Full(x) - BaseNAFNet(x))) < 1e-5`，同时断言新增模块参数 `grad.norm() > 0`（梯度正常回传、无死分支）！
4. **严格硬预算与硬 DC**：全部 V11 NAFNet 组断言 `int(mask.sum()) == 1024` 且 `obs_max_err == 0.0`；`2020 原版 FD-UNet ×8` 遵循原论文**不施加后处理硬 DC**，如实报告其真实 `obs_max_err`。
5. **0-step 5% PatchGAN 梯度标定**：沿用 Round 5 `SB_BestGeom_GAN005` 同口径 `round3_refine.calibrate` 标定至 `5.0%`（`0.05`，落盘 `grad_check.json`），确保与旧第 4 列 100% 公平可比。

---

## 四、实验矩阵（4 组 × 2 种子 = 8 个作业，4 卡并行 2 波 ≈ 22 分钟）

### 组 1（外部公平基线）：`V11_FDUNet_Orig2020_x8`（双种子 `12345 / 23456`）
- **架构与损失**：严格复用 `fd_original_v6.py` 的 `FDOriginal`（BatchNorm2d + MSE 损失 + 直接输出，无全局残差、无硬 DC、无 EMA）。
- **输入与训练**：标准规则 `8×8`（1,024 点）双线性上采样单通道输入（忠实 2020 原论文），Stage-1 Duke 12k 步（Adam `lr=1e-4`, batch=8）→ Stage-2 混合域（60% Lab / 40% Duke）3k 步（`lr=5e-5`），保存 `final.pt`。

### 组 2–4（NAFNet 架构模块递进创新 × 满血 5% PatchGAN，双种子 `12345 / 23456`）
三组均从完全相同的 **`S2_Staggered_64x16_s{seed}/stage1/final.pt`** 无损零初始化出发，保持**完整 `3,000` 步 + 满血 `5.0%` 梯度校准 PatchGAN + `VesselFidelityLoss(w_grad=0.25, w_fft=0.08, w_valley=0.15)` + 硬 DC**，采用温和防过拟合双学习率（`lr_G_backbone = 2.5e-5` 保护预训练底座、`lr_G_new_modules = 1.0e-4` 充分激活新模块、`lr_D = 5.0e-5` 保证判别器 3,000 步充分锐化，余弦退火至 `1e-6`，EMA 0.995，BF16，60% Lab / 40% Duke）：

| 组别 ID | 种子 | 新增原创架构模块（嵌入完整 28 块 NAFNet-B0） | 损失与对抗强度 | 核心科学验证 |
|---|---|---|---|---|
| **`V11_NAFNet_MDSA_GAN005`** | 12345, 23456 | **`+ MDSA`（多方向管状条形注意力残差块）**：在瓶颈层 `middle_blks` 后与前三级解码器 `decoders[0..2]` 输出端各接入 1 个轻量 `MDSA`（平行 `DWConv 1×9` + `DWConv 9×1` + `DWConv 3×3(d=2)` → 拼接 → `1×1` 通道门控融合 → **零初始化 `1×1` 残差投影**，总增参 ≤ `1.2M`） | `VesselFidelityLoss` + 硬 DC + **满血 5.0% PatchGAN**（3,000 步） | **架构消融 1**：验证多方向管状大感受野能否在保住 5% 极致视觉锐度的同时，显著改善血管连续性、提高 PSNR 并压低假骨架 |
| **`V11_PAM_VFNet_Full_GAN005`** | 12345, 23456 | **`+ MDSA` + `ObsDist-HF-SkipGate`（观测距离引导高频跳连门控）**：在 4 级编码器→解码器 `skip` 融合前，将下采样后的 `[mask, dist_norm]` 与 `skip` 的高通分量（`skip - avgpool3x3(skip)`）拼接经轻量 2 层 `3×3→1×1` 门控卷积（末层零初始化，`scale = 1 + tanh(gate)`）调制高频跳连残差，再送入解码器（总增参 ≤ `1.6M`） | 同上（**满血 5.0% PatchGAN**，3,000 步） | **完整 PAM-VFNet 架构消融 2**：验证 `MDSA + ObsDist-HF-SkipGate` 双模块协同能否在血管区保住甚至超越旧第 4 列锐度，同时显著抑制背景空洞幻觉与误差 |
| **`V11_PAM_VFNet_BgQuiet_GAN005`** | 12345, 23456 | 同 `V11_PAM_VFNet_Full_GAN005` 完整架构 | 同上 + **仅纯黑背景区轻度静默正则 `L_bg_quiet`**（`λ_bg=0.15, λ_bg_hf=0.08`，**绝不对判别器做门控削弱！**） | **纯背景去噪加分验证**：检验“血管 100% 满血 5% 锐化 + 纯黑背景轻度静默”能否在不损任何视觉锐度的前提下再砍一截假骨架与背景伪影 |

---

## 五、增量评测与论文级视觉验货交付物（约 8 分钟）

1. **增量全指标总表 `TABLE1_r11_fair_nafnet_x8.md` & `.csv`**：
   - 合并历史基线与本轮 4 个新组，形成最终公平硕士论文横评表：**`双线性 ×8`、`2020 原版 FD-UNet ×8`、`SSS-PAM (IR-SDE 722k) ×8`、`规则 ×8 NAFNet L1`、`S2 NAFNet L1`、`旧第 4 列 (Vanilla NAFNet + 5% GAN)`、`V11 MDSA + 5% GAN`、`V11 完整 PAM-VFNet + 5% GAN`、`V11 PAM-VFNet + BgQuiet + 5% GAN`**（另附 `V7.1 CAS` 与 `R9 2%` 作对照参考）。
   - 完整报告统一端到端耗时（`digital_latency.csv`）、针刺审计（`needle_audit_summary.csv`）与外部单图 `59.png`（冻结后评估）。
2. **两套直接肉眼验货的高清出版图（PNG + PDF，均通过排版质检）**：
   - **`fig1_r11_fair_vs_nafnet5gan_hot.png/.pdf` & `fig1_r11_fair_vs_nafnet5gan_gray.png/.pdf`**：
     - 7 列严格同窗并排对比：**`2020 原版 FD-UNet ×8` | `SSS-PAM ×8 (IR-SDE)` | `旧第 4 列 (Vanilla NAFNet 5% GAN)` | `V11 MDSA 5% GAN` | `V11 完整 PAM-VFNet 5% GAN` | `V11 PAM-VFNet + BgQuiet 5% GAN` | `HQ`**；
     - 覆盖全部 6 张固定展示图（全图 + 96×96 局部 + 局部绝对误差图），**一眼看出你的新架构相对 2020 原版 FD-UNet、SSS-PAM 和旧第 4 列的视觉与误差双重优势！**
   - **`fig2_r11_module_ablation_bar.png/.pdf`**：专门为硕士论文“消融实验”章节设计的递进柱状图（`2020 原版 FD-UNet` / `SSS-PAM` vs `Vanilla NAFNet` → `+S2` → `+复合+DC+5%GAN` → `+MDSA` → `+ObsDist-HF-SkipGate`）。
3. **`PLAIN_SUMMARY.md` & `selection.json`**：
   - 直白诚实回答：① 换回真正的 `2020 原版 FD-UNet ×8` 后，你的 NAFNet 框架领先了多少？② `MDSA` 和 `ObsDist-HF-SkipGate` 相对原版 `NAFNet + 5% PatchGAN（旧第 4 列）` 在 PSNR、双线分离、细线保持、假骨架和视觉锐度上带来了多少净收益？③ 推荐哪个冻结权重进入最终 10 分钟封存测试集盲测？
