# P2.2：NAFNet–IR-SDE 观测约束残差先验融合框架与同划分基准执行书

**Codex 服务器端执行书｜V1.0｜2026-11-16**

> **核心问题：** 在 PAM 4×4 稀疏采样条件下，如何以直接监督模型提供稳定的基础恢复，再利用生成先验补偿难以恢复的细节，同时通过观测一致性与结构评价控制缺乏观测依据的生成响应？

> **本阶段定位：** P21 已完成。本阶段先建立与 P20 完全相同数据划分下的 NAFNet-B0 基准，并完成 NAFNet–IR-SDE 残差先验融合的代码可行性验证。**本阶段不启动正式混合模型训练；完成基准和最多100次成功更新的 smoke test 后停止，等待用户确认。**

## 0. 给 Codex 的总任务

本阶段不是用 IR-SDE 替换 NAFNet，也不是简单把两个网络串联，而是验证以下候选框架：

1. NAFNet-B0 提供稳定的基础恢复结果；
2. IR-SDE 学习基础恢复结果与 GT 之间的残差先验；
3. 在当前无噪声模拟采样设定下，单独测试观测一致性投影；
4. 使用 P21 冻结的强度、梯度、高频、观测距离和低 GT 支持区域指标评价；
5. 第一版不加入不确定性门控，因为目前仅有117张、三个draw的探索性证据，且强 GT 梯度区域的波动—误差相关性较弱。

**允许：只读审计、同划分 NAFNet-B0 基准训练、融合模型代码设计、最多100次成功更新的废弃 smoke test。禁止正式训练融合模型。**

## 1. P21 已确认的研究依据

以下内容来自用户上传的《P21 服务器任务核查与参数结果报告》（2026-11-16），必须作为本阶段冻结依据。

### 1.1 当前基准

- P21 状态：`P21_COMPLETE`；936张 internal-validation，39个 source_group，每组24张。
- E0 50k 相对 E0 25k：未观测域 MAE 下降2.29%，RMSE下降2.32%；Gradient MAE、HP σ=1/2 MAE改善，方向 cosine 提高。
- E0 50k 是 P20/P21 协议下的基准候选，不替换正式 OOF 权重。
- P20 E0 为 IR-SDE Conditional NAFNet：width=64，encoder=[1,1,1,28]，middle=1，decoder=[1,1,1,1]，76,604,929参数；Raw权重，无EMA。
- P20 E0训练轨迹：4卡、Global Batch=4、50,000 updates、Lion、学习率4e-5、CosineAnnealingLR、weight decay=0、无在线增强、无gradient clipping。

### 1.2 当前结构问题

- 未观测域强 GT 梯度区域 MAE=0.061769，明显高于低梯度区域MAE=0.013081。
- 936张中有213张（22.76%）出现高频能量比接近1，但HP误差增大或梯度方向变差。
- 4×4强 GT 梯度区域半径2px观测覆盖率68.276%；8×8为19.855%。
- 三轨迹波动与全体未观测误差的Spearman ρ=0.5147；强GT梯度区域仅0.1381；低GT支持区域0.4137。该分析仅基于117张、三个固定draw。
- P20 E1 Terminal HP Loss 在25k被拒绝。不能把这一结论扩大为所有结构先验无效；但本阶段禁止复用同一Terminal HP Loss方案、禁止重新搜索λ。

### 1.3 数据与评价边界

- 主任务固定为4×4。
- P20 Train=4296，internal-validation=936，39个验证source_group。
- 4×4与8×8配对936/936，phase=(0,0)，同一GT、patch和预处理；这是GT规则格点模拟采样，LQ为nearest repeat，不是新仪器采集。
- 本阶段不做8×8模型推理。
- P21梯度分层和高频响应均为数值代理，不是真实血管标注；不得报告真实虚假血管率、分支召回率或拓扑准确率。

## 2. 为什么先建立同划分 NAFNet-B0 基准

此前4×4 NAFNet-B0 Seed777/888来自Train6768、Dev84；P21的E0结果来自P20 Train4296、Validation936。两套划分不同，不能直接将历史B0的PSNR、SSIM、Missing MSE与P21 E0数值混合排名。

因此，先在P20完全相同的Train4296/Validation936、相同LQ4、相同phase和相同评价脚本下，重新训练NAFNet-B0 Seed777。

本步骤回答：
1. 在P20同一划分上，直接监督NAFNet-B0与E0 50k的差异是什么？
2. B0是否仍能提供更准确的基础结构位置？
3. B0输出与GT之间的残差是否具有可学习、可重复的分布？
4. 残差生成模型是否值得进入正式训练？

## 3. 候选框架：NAFNet基础恢复 + IR-SDE残差先验

### 3.1 数据流

```text
LQ4 + sampling mask M4
          |
          v
   NAFNet-B0 基础恢复
          |
          v
       y_base
          |
          +-------------------------------+
          |                               |
          v                               v
  与 GT 计算残差                  作为生成模型条件
  r0 = GT - y_base          [LQ4, M4, y_base]
          |                               |
          v                               |
  IR-SDE 前向加噪与反向去噪 <-------------+
          |
          v
      r_hat（残差预测）
          |
          v
  y_hybrid_raw = y_base + alpha * r_hat
          |
          +-------------------------------+
          |                               |
          v                               v
     Raw主输出                    可选观测一致性投影
                                 y_dc=M4*y_obs+(1-M4)*y_hybrid_raw
```

### 3.2 数学定义

基础恢复：
\[
\hat y_{\mathrm{base}}=F_{\theta}(x_{\mathrm{LQ4}},M_4)
\]

残差目标：
\[
r_0=y_{\mathrm{GT}}-\hat y_{\mathrm{base}}
\]

生成模型条件：
\[
c=(x_{\mathrm{LQ4}},M_4,\hat y_{\mathrm{base}})
\]

残差生成：
\[
\hat r=G_{\phi}(r_T,T;c)
\]

融合输出：
\[
\hat y_{\mathrm{hybrid}}=
\hat y_{\mathrm{base}}+\alpha\hat r
\]

第一版若获后续授权，固定主实验 \(\alpha=1\)，不得根据Validation结果临时挑选缩放系数。其他alpha只能作为预登记消融，不能反复挑选最优结果。

### 3.3 模块职责

| 模块 | 职责 | 不应承担的职责 |
|---|---|---|
| NAFNet-B0 | 基础强度恢复、主体结构定位、稳定估计 | 不要求单独恢复所有细微结构 |
| IR-SDE残差先验 | 学习基础恢复与GT之间的残差分布 | 不允许脱离基础结果自由重建整幅图像 |
| M4观测约束 | 在已知观测位置保持数据一致性 | 不把观测点复制误认为缺失域恢复能力 |
| 结构评价 | 判断位置、方向、高频误差及局部风险 | 不把高频能量接近1当作结构准确 |
| 不确定性分析 | 提示随机轨迹敏感区域 | 第一版不作为血管真伪分类器 |

### 3.4 观测一致性投影边界

当前4×4数据由GT规则格点抽样得到，是无噪声模拟数据。在这一设定下，观测位置的原始测量值可从LQ4和M4中核验。

\[
\hat y_{\mathrm{DC}}=M_4\odot y_{\mathrm{obs}}+
(1-M_4)\odot\hat y_{\mathrm{hybrid,raw}}
\]

要求：
- Raw融合输出和DC输出必须分别保存、分别评价。
- 主恢复结论仍以4×4未观测域为主。
- DC只保证观测位置一致，不证明缺失位置恢复更准确。
- 不允许只报告DC后结果而隐藏Raw输出。
- 未来真实PAM若存在噪声、配准误差或系统误差，不能直接沿用硬DC，需另行研究软一致性。

## 4. 关键风险：残差训练的训练/推理分布一致性

残差目标依赖基础模型输出。如果直接用一个在全部Train上训练过的B0模型预测Train，再用这些预测生成残差，基础模型可能在Train上过于贴合，而在Validation上误差更大，造成残差训练目标偏小、验证残差偏大。

**Codex不得静默采用Train in-sample预测作为无偏残差训练目标。**

本阶段只审计并比较以下两种方案，不自动选择：

### 方案A：按source_group进行交叉拟合（优先评估）

1. 仅对4296张Train按source_group分成5折。
2. 每折基础模型只使用另外4折训练。
3. 对被留出的折生成B0预测，形成Train的out-of-fold（OOF）基础预测。
4. 用`GT - OOF_B0`生成残差训练目标。
5. Validation基础预测必须由未见过Validation的模型产生。
6. 报告每折组数、样本数、训练预算、checkpoint哈希、残差分布和计算成本。

需要评估5折模型训练成本、显存、运行时间及Validation时的基础预测策略。若折间模型或预测口径无法保持一致，停止并报告。

### 方案B：联合训练

- B0基础分支与残差生成分支联合优化。
- 明确残差目标、梯度是否回传到B0、各损失梯度范数和训练顺序。
- 不允许只记录loss数值比例而不检查梯度影响。
- 必须提出防止生成分支压制基础分支或产生无依据高频响应的机制。
- 本阶段只输出设计与代码可行性，不启动联合训练。

Codex需给出A/B两方案的复杂度、数据效率、训练/推理分布风险和实现改动对照表，推荐方案并说明理由，等待研究者确认。

## 5. 阶段A：只读资产与数据审计

必须定位：
- P21执行书、最终报告、`deliverables_manifest.json`；
- P20 E0 25k/50k checkpoint、`run_config_E0.json`、训练日志和checkpoint manifest；
- P20 Train4296、Validation936冻结清单及LQ4/GT；
- E3-A NAFNet-B0正式配置、Seed777/888训练脚本、模型定义和评价脚本；
- P21固定指标配置、采样mask和逐样本结果；
- 当前Python环境与4张RTX 3090状态。

必须核验：
- 代码版本、checkpoint SHA-256、EMA/raw类型、模型结构和训练来源；
- Train/Validation的sample_id、source_id、source_group交集为0；
- LQ4与GT一一配对，尺寸256×256、单通道、phase=(0,0)；
- 观测位置LQ4与GT对应位置一致；
- Dataset实际读取冻结LQ4，不是LQ8、临时重采样或插值替代品；
- mask规则和哈希与P21一致；
- 评价脚本与P21同版本、同指标定义；
- 不修改P20/P21文件，不覆盖历史checkpoint。

交付：`p22_asset_audit.md`、`dataset_pair_audit.csv`、`split_overlap_audit.json`、`checkpoint_inventory.csv`、`metric_protocol_audit.json`、`gpu_environment.json`。

任一关键核验失败，停止训练并报告。

## 6. 阶段B：同划分 NAFNet-B0 Seed777 基准训练

### 6.1 数据与模型

| 项目 | 冻结要求 |
|---|---|
| Train | P20冻结Train4296 |
| Validation | P20冻结Validation936，39个source_group |
| 输入 | 冻结LQ4，256×256，单通道 |
| 采样 | phase=(0,0)，4×4 |
| 目标 | 对应GT，float32/255 |
| 模型 | NAFNet-B0 |
| Width | 32 |
| Encoder | [1,1,1,28] |
| Middle | 1 |
| Decoder | [1,1,1,1] |
| 参数量参考 | 17,110,753 |
| 初始化 | Seed777，从头初始化 |
| 在线增强 | 关闭 |

### 6.2 优化配置

沿用E3-A已验证的NAFNet-B0配方；因本次需要与P20 E0的50k节点形成同划分参考，训练预算扩展为50,000次成功更新。该50k B0是新基准，不得描述为历史12k B0结果的简单复现。

| 项目 | 设置 |
|---|---|
| GPU | 4×RTX 3090，NCCL DDP |
| Per-GPU Batch | 1 |
| Global Batch | 4 |
| Gradient accumulation | 1 |
| Optimizer | AdamW |
| Betas | (0.9, 0.9) |
| Weight decay | 0 |
| Loss | FP32 Raw GT L1 |
| Gradient clipping | norm=1.0 |
| Learning rate | 2e-4 → 1e-6 |
| Scheduler | CosineAnnealingLR，T_max=50,000 |
| Precision | FP16 autocast，FP32 loss |
| GradScaler | 沿用已验证实现；记录scale、overflow和跳步，不硬编码动态状态 |
| Updates | 50,000 successful optimizer updates |
| Checkpoints | 12k、25k、50k；均保存完整训练状态 |
| EMA | 按核验后的E3-A真实配置执行，不擅自新增 |

注意：P20 E0使用Lion和4e-5学习率；B0沿用自身已验证的AdamW配方。两者训练配方不同，报告必须明确披露。公平比较基础是相同数据划分、输入、评价和来源组统计，而不是声称优化器完全相同。

### 6.3 训练过程检查

- 先做DDP dry-run，检查4个rank、数据分片、梯度同步和checkpoint恢复。
- 记录成功optimizer update，不把dataloader iteration或AMP跳步算作成功更新。
- 保存batch fingerprint、训练样本ID、loss、学习率、GradScaler、每卡显存和耗时。
- 不得因OOM自行改成单卡、减小Global Batch或改变模型结构；停止并报告。
- 不得终止其他用户进程。
- Seed777完成后停止，不自动启动Seed888。

## 7. 阶段C：B0同划分完整验证

在P20相同936张、39个source_group上评价B0的12k、25k、50k三个固定checkpoint，并与P21 E0 50k结果进行同样本、同mask、同指标口径比较。

必须报告：
- 未观测域MAE、RMSE、Bias；
- Gradient MAE；
- HP σ=1/2 MAE；
- 梯度方向cosine和角误差；
- Raw输出越界比例（低于0、高于1分别统计）；
- 按观测距离分层的误差；
- 按GT梯度强度分层的误差；
- 低GT支持区域高梯度响应代理；
- 39个source_group等权结果及成对bootstrap 95% CI。

统计规则：
- 以source_group为主要汇总和bootstrap单位。
- 5,000次bootstrap，seed固定为`20261117`。
- 不以像素作为独立样本做显著性检验。
- 不clamp、不min-max、不逐图归一化。
- 50k为本次固定主终点，12k/25k作为训练过程节点。
- 旧Dev84的固定剖面结果不可冒充P20的936张剖面评价；只有P20有预先冻结的同一剖面清单时才报告剖面指标。

交付：`B0_12k_25k_50k_per_sample.csv`、`B0_12k_25k_50k_by_source_group.csv`、`B0_vs_E0_50k_paired_bootstrap.json`、`B0_same_split_validation_report.md`。

## 8. 阶段D：融合代码可行性验证（不正式训练）

### 8.1 允许的代码工作

- 新建独立P2.2代码分支或实验目录，不修改P20/P21正式实现。
- 设计残差扩散的输入/输出shape、条件拼接方式、归一化和值域。
- 复用现有IR-SDE的SDE调度和A1采样实现；若必须修改，列出最小diff。
- 确认残差可能为负值，不能直接套用假设输入始终在[0,1]的clamp或归一化逻辑。
- 输出基础分支、残差分支、融合输出的shape与数值范围。
- 检查梯度是否按设计回传、NaN/Inf、4卡DDP和峰值显存。

### 8.2 禁止的代码工作

- 不得复用P2.0失败的Terminal HP Loss。
- 不得新增HP、梯度、感知或血管分割损失并直接开训。
- 不得默认把B0训练集in-sample预测当作无偏残差目标。
- 不得更改E0 50k checkpoint或P21正式指标。
- 不得把8×8输入送入4×4模型作为性能实验。
- 不得加入不确定性门控、动态阈值或后处理锐化。

### 8.3 Smoke Test

最多100次成功optimizer updates，仅用于验证：
- 输入输出shape正确；
- 残差正负值范围处理正确；
- SDE forward/reverse代码可运行；
- 观测mask坐标一致；
- 4卡DDP梯度同步正常；
- checkpoint可保存与恢复；
- 峰值显存和吞吐可记录。

Smoke Test权重必须标记`DISCARD_SMOKE_TEST_ONLY`，不得用于性能结论，不得续训成正式模型。

## 9. 融合模型正式训练前的决策

Codex完成阶段A—D后，必须提交：
1. 同划分B0与E0 50k的指标差异，哪些指标支持B0，哪些支持E0？
2. B0残差是否集中在强GT梯度、远离观测点或低GT支持区域？
3. 213/936高频幅度与空间位置不一致的现象，能否由B0残差空间分布提供补充解释？
4. 5-fold source_group OOF残差生成是否可行？计算预算是多少？
5. 残差IR-SDE应沿用哪一套SDE实现？需要修改哪些输入通道、归一化和输出头？
6. 如何保证观测一致性投影不会掩盖缺失域性能？
7. 哪些结构收益指标可以作为正式主终点，哪些只能作为探索性代理？

**最终停止点：** 输出完整报告、配置diff、模型结构说明、OOF方案和训练成本估算，等待用户明确批准后，才可另立P2.3正式融合训练任务。

## 10. 停止条件

以下任一情况发生时停止对应阶段：
- P20 Train/Validation清单、source_group或mask哈希不一致；
- E0 50k checkpoint或模型配置无法核验；
- B0配置与E3-A正式实现不一致且无法解释；
- GPU被其他用户占用或4卡DDP不安全；
- 数据配对、归一化或观测点一致性失败；
- 残差训练/推理分布存在未解决的明显偏移；
- 需要改动系统CUDA、驱动、全局环境或安装未批准依赖；
- 需要访问Fold 2～5、F1或任何未授权held-out GT；
- 需要正式训练融合模型才能继续。

状态使用`P22_COMPLETE_BASELINE_AND_SMOKE`、`P22_PARTIAL`或`P22_BLOCKED`。不允许把smoke test状态写成融合模型训练完成。

## 11. 输出目录与交付物

新目录：

```text
/data1/tw/xishu/PAM_Training/experiments/P22_NAFNet_IRSDE_residual_prior_20261116/
```

建议结构：

```text
00_preflight/
01_B0_same_split_seed777/
02_residual_prior_design/
03_smoke_test_discard/
04_analysis/
manifests/
logs/
```

必须交付：
1. `p22_asset_audit.md`
2. `dataset_pair_audit.csv`
3. `split_overlap_audit.json`
4. `checkpoint_inventory.csv`
5. `metric_protocol_audit.json`
6. `gpu_environment.json`
7. `B0_training_config.yaml`
8. `B0_train.log`
9. `B0_checkpoints/step_012000.pt`
10. `B0_checkpoints/step_025000.pt`
11. `B0_checkpoints/step_050000.pt`
12. `B0_12k_25k_50k_per_sample.csv`
13. `B0_12k_25k_50k_by_source_group.csv`
14. `B0_vs_E0_50k_paired_bootstrap.json`
15. `B0_same_split_validation_report.md`
16. `residual_diffusion_architecture.md`
17. `residual_target_distribution_audit.md`
18. `OOF_crossfit_plan.md`
19. `joint_training_alternative.md`
20. `model_shape_and_parameter_audit.json`
21. `smoke_test.log`
22. `smoke_test_status.json`
23. `p22_decision_report.md`
24. `deliverables_manifest.json`（所有产物记录SHA-256）

## 12. Codex执行顺序与最终指令

1. 读取本任务书和P21最终报告。
2. 只读审计P20/P21、E0 50k、P20数据清单、E3-A B0代码和配置。
3. 审计通过后，在P20完全相同的Train4296/Validation936上训练B0 Seed777，50k成功更新。
4. 完成B0的12k/25k/50k固定节点验证，并与E0 50k同划分比较。
5. 设计B0残差目标与IR-SDE条件输入，审计OOF与联合训练两种方案。
6. 完成最多100次成功更新的废弃Smoke Test。
7. 输出所有交付物、SHA-256和最终决策报告。
8. **停止等待用户确认；不启动正式残差IR-SDE融合训练，不启动Seed888，不启动8×8推理，不启动Fold 2～5或F1，不修改正式OOF权重。**

---

**本阶段预期产出不是“一个已经训练成功的新模型”，而是：一个与P21完全同划分的直接监督基准，以及一个经过代码、数据和残差分布审计的NAFNet–IR-SDE融合候选框架。只有这些证据通过，才进入P2.3正式融合训练。**
