# P22收尾与P23五折OOF残差先验准备执行书
**Codex服务器端执行文档｜V1.0｜2026-11-17**

> **目标：** 不重训已完成的NAFNet-B0全量基准、不增加已有smoke optimizer updates；先修复并封存P22，再在P20冻结Train4296/157个source_group内建立五折group OOF基础预测和残差目标，为NAFNet–IR-SDE残差先验融合做准备。
>
> **停止点：** 五折OOF预测、残差目标、训练/验证分布审计和ResidualPrior接口审计完成后停止。不得训练正式IR-SDE残差模型，不做8×8模型训练，不访问正式外层Fold 2–5或F1。

## 0. 给Codex的执行摘要

严格按顺序执行：

1. 只读核验P22资产、日志、checkpoint和服务器状态。
2. 从已有20-step smoke checkpoint执行**仅推理导出**，修复Raw/DC同名文件冲突；不得增加optimizer update。
3. 重新核对输出shape、dtype、有限性、观测点一致性和数值范围；不得clamp或隐藏异常幅度。
4. 补齐P22决策报告、真实状态文件和SHA-256 manifest；未通过则保持`P22_PARTIAL`。
5. 只在P20冻结Train4296/157个source_group内部建立确定性的五折group split。
6. 逐折训练NAFNet-B0，每折最多50,000次成功更新，保存12k、25k、50k节点，并只对本折held-out groups生成OOF预测。
7. 生成三组节点的OOF残差目标，比较Train OOF与P20 Validation936残差分布。
8. 比较Validation基础预测策略，提交推荐和风险后停止，等待用户确认正式残差扩散训练方案。

本文的五折是Train4296内部交叉拟合，命名为`train_cf_fold_00`至`train_cf_fold_04`；不是正式外层Fold 2–5，也不是F1。严禁访问未授权外层held-out数据。

## 1. P22已确认结果与必须保留的结论

依据《P22_结果核查报告_20261117.md》，以下事实不得改写或选择性省略。

### 1.1 当前状态

- 当前状态：`P22_PARTIAL`。
- NAFNet-B0全量基准：2026-11-16 17:22开始，19:56完成50,000次成功更新；四卡DDP、Global Batch=4，约2小时33分30秒。
- 12k、25k、50k均完成相同936张、39个source_group验证，共2,808个Raw预测。
- AMP跳步为0；loss、梯度、学习率均有限。
- 当前无P22运行进程，四张GPU无计算进程。
- 残差smoke共记录20次成功更新；10-step和20-step checkpoint存在且SHA核验通过。
- 从10-step恢复时，模型、优化器、scheduler、RNG和sampler恢复核验通过。
- 20-step之后Raw/DC导出因同名文件冲突失败；P22决策报告和最终manifest尚缺。
- 没有正式残差融合训练结果。

### 1.2 同划分B0 50k与E0 50k

比较范围：相同Train4296 / Validation936、相同4×4 phase=(0,0)、相同39个验证source_group；主区域为Raw未观测域，无clamp、逐图归一化或硬DC。

| 指标 | B0 50k | E0 50k | B0相对变化 |
|---|---:|---:|---:|
| MAE | 0.02309126 | 0.02549992 | -9.45% |
| RMSE | 0.04226885 | 0.04444374 | -4.89% |
| Gradient MAE | 0.01129081 | 0.01270985 | -11.16% |
| HP σ=1 MAE | 0.01045626 | 0.01304933 | -19.87% |
| HP σ=2 MAE | 0.01779417 | 0.02040235 | -12.78% |
| 强GT梯度方向cosine | 0.89534358 | 0.87885189 | +0.01649169 |
| 输出越界比例 | 3.8921% | 10.7961% | -6.9040个百分点 |
| HP σ=1能量比 | 0.57452071 | 0.90670942 | 仅描述幅度 |

39个来源组成对bootstrap，5,000次、seed=20261117，差值定义为B0−E0：
- MAE：-0.00240866，95% CI [-0.00255617, -0.00227818]。
- HP σ=1误差：-0.00259308，95% CI [-0.00281973, -0.00241992]。
- 方向cosine：+0.01649169，95% CI [0.01324160, 0.02007861]。

结论限定为：B0是本次内部验证中更好的基础恢复候选。必须披露两者并非完全控制变量：B0为width32 / 17,110,753参数 / AdamW / FP16 autocast与FP32 loss；E0为width64 / 76,604,929参数 / Lion / FP32。这不是严格控制变量的架构因果实验。

### 1.3 B0训练延长后的验证退化

| B0节点 | 未观测MAE | HP σ=1误差 | 方向cosine | 越界比例 |
|---|---:|---:|---:|---:|
| 12k | 0.02040816 | 0.00967588 | 0.92025919 | 0.6516% |
| 25k | 0.02161246 | 0.01001866 | 0.90893175 | 2.7067% |
| 50k | 0.02309126 | 0.01045626 | 0.89534358 | 3.8921% |

12k→25k及25k→50k，39/39个来源组MAE均增加，方向cosine均下降。50k−12k MAE增加0.00268310，约13.15%，39组bootstrap 95% CI [0.00225984, 0.00318056]。

因此：
- 50k仍是P22执行书预先固定的主终点，必须保留。
- 12k是本次三个预定节点中内部验证点估计最好的节点。
- 不得把50k悄悄替换为12k作为P22主终点。
- P23五折OOF必须保存12k、25k、50k三个节点，以交叉拟合结果评估残差目标质量；不得事先假设50k最好。

## 2. 阶段A：P22 smoke仅导出修复

### 2.1 只读核验

检查并记录：
- 10-step、20-step checkpoint的路径、大小、SHA-256。
- 20-step checkpoint内模型、优化器、scheduler、RNG、sampler状态是否齐全。
- 10-step和20-step日志中的真实成功更新次数。
- 原`smoke_test_status.json`及生成时间。
- `runtime/p22_train.py`中Raw/DC写入逻辑及报错堆栈。
- 现有10-step输出文件和目录；只读保留，不删除、不覆盖。

已确认错误原因：Raw/DC数组以`xb`模式写入固定路径`03_smoke_test_discard/output_rank{rank}_{raw或dc}.npy`；10-step阶段已创建文件，恢复至20-step后复用同一路径，触发`FileExistsError`。

### 2.2 修复规则

- 不重跑B0训练。
- 不重跑smoke optimizer update；不允许把20步继续训练到40步。
- 不删除或覆盖10-step旧输出。
- 在独立P22 closeout副本/补丁中修复输出路径，禁止覆盖历史运行脚本。
- 20-step导出使用唯一目录，例如：

```text
03_smoke_test_discard/
  step_000010/                 # 保留已有文件
  step_000020/
    output_rank0_raw.npy
    output_rank0_dc.npy
    output_rank1_raw.npy
    output_rank1_dc.npy
    output_rank2_raw.npy
    output_rank2_dc.npy
    output_rank3_raw.npy
    output_rank3_dc.npy
```

- 可以采用唯一文件名和原子写入；不得复用已存在的10-step路径。
- 若20-step checkpoint不能完整恢复，立即停止并报告，不得自行重训替代。

### 2.3 20-step导出核验

四个rank的Raw/DC输出逐项检查：
- shape符合实现约定；单样本图像为256×256。
- dtype为float32。
- 所有数值有限，无NaN/Inf。
- mask坐标与P20 phase=(0,0) 4×4定义一致。
- DC输出在观测位置与原始观测值一致。
- DC输出在未观测位置与Raw输出一致。
- 分别记录Raw和DC的min/max、均值、标准差、分位数。
- 不做clamp、min-max、逐图归一化或锐化。

特别注意：10-step smoke曾出现Raw输出约[-208.63,203.45]的极大范围。这只是废弃短smoke的工程输出，不是恢复质量证据。20-step导出时必须重新核对幅度和残差尺度。若仍有异常大幅度：
1. 检查残差归一化、OU状态尺度、SDE调度、输出头初始化、alpha和融合加法；
2. 对照各中间张量的min/max/std；
3. 不得通过clamp掩盖；
4. 标记为数值尺度警告或失败，不能宣称smoke完整通过。

### 2.4 状态文件纠正

旧`smoke_test_status.json`存在硬编码计数：首段10步结束时就写入`successful_updates=20`、`total_smoke_successful_updates=40`，且其PASS时间早于20-step恢复阶段最终错误。不得将旧PASS作为最终依据。

要求：
- 保留旧文件作为历史证据，不覆盖。
- 新建`smoke_test_status_reconciled.json`。
- 仅按checkpoint、日志和实际产物计算计数；总成功更新应反映实际完成的20步，而不是40步。
- 区分“训练更新完成”“模型状态恢复完成”“Raw/DC导出完成”“shape/range审计完成”。
- 对Raw数值幅度问题单独标记，不将工程路径通过写成恢复性能通过。
- 若导出或尺度核验未通过，P22仍保持`P22_PARTIAL`。

## 3. 阶段B：P22结项材料与完整性封存

必须生成：
1. `p22_decision_report.md`：包含B0/E0同划分结果、B0训练时长退化、smoke真实完成状态、故障原因、残差分布风险和P23建议。
2. `smoke_test_status_reconciled.json`：根据真实证据生成。
3. `deliverables_manifest.json`：记录P22交付物路径、大小、SHA-256、生成时间和状态。
4. `p22_closeout_checklist.md`：逐项标记PASS / WARN / BLOCKED。

要求：
- 原始P22报告、原始日志、旧状态文件和旧输出只读保留。
- 新文件写入P22独立closeout目录。
- 不得为了让manifest全绿而删除失败证据。
- 若smoke数值尺度仍不合理，结论写为“导出路径修复完成，但残差幅度/数值稳定性未通过”；不能写`P22_COMPLETE_BASELINE_AND_SMOKE`。
- 只有B0基准、同划分验证、smoke工程核验和交付物清单均按各自标准完成，才可按原执行书状态定义更新P22；否则保留`P22_PARTIAL`。

## 4. 阶段C：P23五折group OOF数据划分

### 4.1 数据范围

只允许使用P20冻结Train：
- 4,296张训练样本。
- 157个source_group。
- 按source_group整体分折，绝不能把同一source_group中的patch拆到不同fold。
- P20 Validation936 / 39个source_group保持独立，不加入五折训练。
- 不访问正式外层Fold 2–5、F1或其他未授权held-out GT。

### 4.2 分折要求

建立五个内部交叉拟合折：
- `train_cf_fold_00`
- `train_cf_fold_01`
- `train_cf_fold_02`
- `train_cf_fold_03`
- `train_cf_fold_04`

157个source_group尽量平衡分配；建议每折约31–32个source_group，实际数量以冻结清单为准。每折held-out为该折全部source_group，fold train为其余四折。

必须保证：
- 训练组与held-out组交集为0。
- 五折held-out并集恰好覆盖157个source_group和4296张样本。
- 每个样本只作为held-out出现一次。
- 分折确定性、可复现；保存seed、分折算法、source_group列表、sample_id列表及SHA-256。
- 若数据集有既定分层字段，可用于平衡，但不得按patch随机拆分。

交付：`train_cf_fold_assignment.csv`、`train_cf_split_audit.json`、`train_cf_group_manifest.json`。

## 5. 阶段D：五折NAFNet-B0 OOF基础预测

### 5.1 训练范围与配置

既定五折方案为每折最多50,000次成功更新，预计约12.79小时四卡壁钟时间（约51.17 GPU-hours），不含额外OOF推理与I/O。实际时间以服务器日志为准。

沿用P22已核验的NAFNet-B0配置：
- 模型：NAFNet-B0，width=32，encoder=[1,1,1,28]，middle=1，decoder=[1,1,1,1]。
- 参数量参考：17,110,753。
- 输入：冻结LQ4，256×256，单通道。
- 采样：4×4，phase=(0,0)。
- 目标：对应GT，float32/255。
- Global Batch=4，四张RTX 3090 DDP，每卡batch=1。
- AdamW，betas=(0.9,0.9)，weight decay=0。
- 学习率2e-4→1e-6，CosineAnnealingLR，T_max=50,000。
- FP16 autocast，FP32 Raw L1；gradient clipping norm=1.0。
- 在线增强关闭。
- Seed、rank seed、sampler seed和worker seed写入配置并可复现；各fold使用一致的初始化种子策略，不能临时改seed挑结果。

若P22正式配置审计发现以上摘要与实际E3-A实现有差异，以服务器已核验的正式配置为准，并在启动前报告差异；不得猜测EMA或其他未确认设置。

### 5.2 训练顺序

- 一次只运行一个fold，四卡用于该fold的DDP。
- 每折最多50,000次成功optimizer update。
- 保存完整训练状态及Raw模型checkpoint：12k、25k、50k。
- 成功更新计数不能把dataloader iteration或AMP跳步计入。
- 记录loss、LR、梯度范数、GradScaler、AMP跳步、耗时和GPU显存。
- 每折训练完成后，只用该折held-out groups生成OOF预测。
- 不允许用训练过该样本的模型给该样本生成OOF预测。
- 不自动启动正式IR-SDE残差训练。

### 5.3 OOF预测节点

每个fold的12k、25k、50k checkpoint均对本折held-out样本推理，形成三套完整OOF预测：

```text
oof_predictions/
  step_012000/
  step_025000/
  step_050000/
```

每套覆盖4296张训练样本，每张样本恰好有一个来自未见过该source_group模型的预测。

每张图生成：
- `base_prediction`：NAFNet-B0 OOF预测。
- `residual_target = GT - base_prediction`：有符号残差，不得clamp到[0,1]。
- 原始LQ4、GT、mask、sample_id、source_id、source_group、fold_id、checkpoint_step、checkpoint_SHA。
- 预测文件SHA、dtype、shape、min/max/mean/std、finite检查。

不得把in-sample预测混入OOF目录。不得使用Validation936生成训练残差目标。

## 6. 阶段E：OOF残差质量与训练/验证分布差异审计

### 6.1 必须计算的残差统计

对12k、25k、50k三套OOF残差分别统计：
- 全局及逐source_group residual MAE、RMSE、bias、std、P1/P5/P50/P95/P99。
- 正残差与负残差比例及幅度分布。
- 按GT梯度强度分层的残差误差。
- 按最近观测点距离分层的残差误差。
- 低GT支持区域与强GT梯度区域的残差分布。
- HP σ=1/2残差误差及梯度方向指标。
- 每折与全体157个source_group的分布差异。

以source_group为统计单位；不得将像素视为独立样本进行显著性检验。

### 6.2 与Validation残差比较

使用P22已存在的全Train B0 12k、25k、50k checkpoint，对P20 Validation936生成基础预测并计算：

\[
r_{\mathrm{val}}=GT_{\mathrm{val}}-\hat y_{\mathrm{B0,val}}
\]

将其与对应节点的Train OOF残差比较。至少比较：
- residual MAE/RMSE/bias/std及分位数；
- 强/中/低GT梯度区域；
- 最近观测点距离分层；
- HP σ=1/2残差误差；
- 每个source_group的分布与置信区间。

报告已发现全量B0 in-sample训练预测残差MAE约0.011889，而Validation残差MAE约0.023091，约1.94倍。两组内容不同，不能把差异全部归因于模型记忆；但足以说明不能将in-sample残差作为无偏OOF监督。本阶段必须使用OOF替代in-sample训练目标，并继续审计OOF与Validation之间的分布差异。

### 6.3 Validation基础预测策略比较

不能默认全Train B0预测与五折OOF预测具有相同分布。比较并报告以下策略，不得静默选择：

A. **Full-train B0**：使用P22全Train模型对应节点对Validation936预测。

B. **Single-fold routing**：将Validation source_group按预先冻结的确定性规则分配给一个fold模型，由该模型预测；模型训练样本规模与OOF单模型接近。

C. **Five-fold ensemble**：五个fold模型分别预测Validation，再平均基础预测；需说明它与训练阶段单模型OOF预测之间的差异。

对三种策略计算Validation残差分布，并与Train OOF残差分布对照。报告各策略基础恢复指标、残差分布差异、source_group bootstrap区间、计算成本和推理复杂度，以及后续残差模型训练/部署如何保持同一条件分布。

如果没有一种策略能形成可解释、足够接近的训练/验证条件分布，停止P23，不训练残差扩散模型，提交阻塞原因和可选修正方案。

## 7. 阶段F：ResidualPrior接口审计（不训练）

当前已有ResidualPrior候选实现，报告记录的设计为：
- 保留IR-SDE主体与调度。
- `intro`由2通道改为4通道。
- 输入通道为`[残差状态, LQ4, M4, B0]`。
- 残差为有符号值。
- OU mean=0。
- 外部条件不作为OU mean。
- alpha=1。
- Raw与DC分开。
- DC只修改观测位置。
- 不包含P20失败的Terminal HP Loss。
- 不包含不确定性门控。

Codex必须审计实际代码与上述设计是否一致，并报告：
1. 残差归一化、反归一化和数值尺度；
2. SDE前向/反向状态的shape与范围；
3. 条件通道拼接顺序；
4. `M4`的0/1语义与坐标约定；
5. `y_base`是否来自OOF或已批准的Validation策略；
6. alpha=1时Raw输出是否存在明显尺度爆炸；
7. Raw/DC输出是否满足观测位置一致、未观测位置不被DC修改；
8. checkpoint、配置、采样器和A1推理路径是否可复现。

只做代码和数值接口审计，不做新的optimizer update，不训练ResidualPrior。

## 8. 本阶段明确禁止事项

- 不重训P22全量NAFNet-B0。
- 不重跑或增加P22 smoke optimizer updates。
- 不覆盖P22历史checkpoint、日志、10-step输出和旧状态文件。
- 不使用Train in-sample B0预测生成残差监督。
- 不把Validation936加入五折训练或残差训练目标。
- 不访问正式外层Fold 2–5、F1或其他未授权held-out GT。
- 不训练正式IR-SDE残差扩散模型。
- 不训练8×8模型，不做跨采样率性能宣称。
- 不复用P20失败的Terminal HP Loss。
- 不新增HP/gradient/perceptual/segmentation loss。
- 不加入不确定性门控、动态阈值、锐化或后处理补细节。
- 不更换NAFNet骨干，不引入Mamba/Restormer新分支。
- 不修改系统CUDA、NVIDIA驱动或其他用户进程。
- 不因OOM擅自减小Global Batch、改成单卡或改变模型结构。

## 9. 停止条件与状态定义

任一情况发生时停止对应阶段并记录：
- P20 Train/Validation清单或source_group哈希不一致；
- checkpoint SHA、配置或状态恢复无法核验；
- 20-step smoke checkpoint无法恢复；
- Raw/DC输出仍有无法解释的异常幅度、NaN/Inf或观测点不一致；
- 五折source_group发生交叉或覆盖不完整；
- OOF样本出现in-sample预测；
- OOF与Validation残差条件分布差异无法解释；
- GPU资源被他人占用或DDP不安全；
- 需要访问未授权held-out数据；
- 必须训练正式ResidualPrior才能继续当前审计。

状态建议：
- `P22_CLOSEOUT_COMPLETE`：P22历史结果和smoke工程收尾材料完整；不代表融合模型有效。
- `P23_OOF_COMPLETE`：五折OOF预测、残差目标和分布审计完整。
- `P23_BLOCKED`：OOF/Validation分布策略或数值尺度存在未解决问题。
- `P23_READY_FOR_RESIDUAL_TRAINING_REVIEW`：OOF和接口审计通过，正式残差模型训练方案已提交，等待用户确认。

不得将`P23_READY_FOR_RESIDUAL_TRAINING_REVIEW`写成正式融合模型训练完成。

## 10. 输出目录与交付物

建议新建独立目录，不覆盖P22原目录：

```text
/data1/tw/xishu/PAM_Training/experiments/
  P22_closeout_20261117/
  P23_group_OOF_residual_preparation_20261117/
```

### P22 closeout交付

- `p22_decision_report.md`
- `smoke_test_status_reconciled.json`
- `p22_closeout_checklist.md`
- `deliverables_manifest.json`
- `smoke_step020_export_audit.json`
- `smoke_step020_raw_dc_summary.csv`

### P23 OOF交付

- `train_cf_fold_assignment.csv`
- `train_cf_split_audit.json`
- `train_cf_group_manifest.json`
- `fold_00`至`fold_04`训练配置、日志和checkpoint清单
- `oof_predictions/step_012000/`
- `oof_predictions/step_025000/`
- `oof_predictions/step_050000/`
- `oof_residual_targets/step_012000/`
- `oof_residual_targets/step_025000/`
- `oof_residual_targets/step_050000/`
- `oof_metrics_by_sample.csv`
- `oof_metrics_by_source_group.csv`
- `oof_residual_distribution_report.md`
- `validation_base_strategy_comparison.md`
- `residual_prior_interface_audit.md`
- `p23_pretraining_decision.md`
- `deliverables_manifest.json`

所有交付物记录路径、大小、SHA-256和状态。大型checkpoint可保留在服务器；报告记录其路径、SHA、配置SHA和fold/step。

## 11. Codex最终执行顺序

1. 读取本执行书和`P22_结果核查报告_20261117.md`。
2. 只读核验P22资产、日志、checkpoint、旧状态文件和GPU状态。
3. 从已有20-step checkpoint进行forward-only导出，修复Raw/DC路径冲突；不得增加训练更新。
4. 完成20-step输出核验和P22 closeout材料；若数值尺度不通过，保留`P22_PARTIAL`并解释。
5. 对Train4296/157个source_group建立五折确定性group split，严格隔离Validation936。
6. 逐折训练NAFNet-B0，最多50k成功更新，保存12k/25k/50k，并生成每折held-out OOF预测。
7. 汇总三套OOF预测和残差目标，完成按source_group的误差与分布审计。
8. 比较Full-train、Single-fold routing、Five-fold ensemble三种Validation基础预测策略。
9. 审计ResidualPrior实际代码接口、残差尺度和Raw/DC行为。
10. 输出P22/P23报告、状态、SHA-256 manifest和最终决策建议。
11. **停止等待用户确认；不启动正式IR-SDE残差模型训练。**

---

**本阶段的研究目的不是尽快得到一个融合模型，而是确保残差模型学习的是“基础模型真实会犯的错误”，而不是训练集内记忆后产生的虚假小残差。只有OOF残差目标和Validation条件分布都可解释，NAFNet–IR-SDE融合才值得进入正式训练。**
