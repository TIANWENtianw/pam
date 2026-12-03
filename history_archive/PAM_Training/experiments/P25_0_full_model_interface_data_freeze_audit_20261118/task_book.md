# P25.0：ResidualPrior整网接口集成与训练数据冻结审计执行书

**Codex服务器端执行文档｜V1.0｜2026-11-18**

> **目标：** 将P24.1通过数学与合成验证的Route A定义，逐项核对到实际ResidualPrior完整网络、OU时间输入、K16采样器和P23冻结数据资产；冻结P25 pilot所需的Train OOF12k及Validation B12k monitor清单。
>
> **边界：只审计、不训练。** 允许静态代码审计、manifest/哈希核验、合成张量整网forward/backward（不执行optimizer.step）和合成输入K16接口测试。禁止真实PAM图像forward、训练更新和启动P25.1。

## 0. Codex总任务

1. 读取P24.1决策报告、真实PAM诊断方案、P25 pilot JSON草案和P23 GPU0结果核查报告。
2. 核对Route A在真实ResidualPrior完整网络中的实现：网络预测dimensionless epsilon，使用epsilon MSE；score转换、OU时间时钟和K16采样必须来自同一套定义。
3. 用合成张量测试完整网络输入通道、时间shape、输出shape、dtype、device、有限值和反向梯度；不执行optimizer update。
4. 用合成输入测试K16：100个原始物理区间×16子步、NFE=1600、非整数时间输入和末子步随机项规则。
5. 冻结P23 Train OOF12k的4296个样本及source_group/fold/数组哈希。
6. 冻结Validation B12k的39组monitor：每组按sample_id字典序取首个样本，不得依据GT像素、预测质量或任何结果筛选。
7. 核对设备与预算。当前P25 JSON是GPU0单卡、global batch=4；四卡DDP与该草案不一致，必须单独记录，不得擅自切换。
8. 输出审计报告、冻结清单、代码/配置哈希和阻断项。
9. **完成后停止等待用户批准；不启动训练，不执行真实PAM forward。**

成功标准是证明“完整网络接口、时间参数化、采样器和数据清单”与P24.1定义一致，而不是证明模型已经恢复微血管。

## 1. 来源文件与冻结事实

### 1.1 必须读取的来源

```text
p24_1_decision_report.md
real_PAM_diagnostic_and_pilot_plan.md
p25_pilot_proposal_DRAFT.json
P23_GPU0_结果核查_20261118.md
P23 active_execution.json / deliverables_manifest.json / migration_protocol.json
P23 OOF12k预测、残差及sample/fold/source_group清单
Validation B routing manifest及对应12k预测清单
实际ResidualPrior模型、训练入口、dataset/loader、OU前向、epsilon loss、score转换、A1/K16采样器
```

P23有效任务目录：

```text
/data1/tw/xishu/PAM_Training/experiments/P23_group_OOF_residual_preparation_20261117/gpu0_batch4_20261117
```

P24.1目录：

```text
/data1/tw/xishu/PAM_Training/experiments/P24_1_score_parameterization_alignment_20261118
```

P22独立收尾目录（只读参考）：

```text
/data1/tw/xishu/PAM_Training/experiments/P22_closeout_20261117/
```

若`active_execution.json`或manifest指向的实际子目录不同，以有效manifest为准，并记录差异；不得自行挑选历史目录。

### 1.2 P24.1已通过的范围

P24.1记录：数学候选Route A、实现一致性、Gaussian目标恢复、训练—采样数学对象一致性均PASS（最后一项仅限数学与合成接口范围）。整体状态仍为`P24_1_BLOCKED`：旧权重/真实PAM支路尚未解除；没有新optimizer update、真实PAM forward或P25训练。

P25必须采用的Route A定义：

- 连续OU前向扰动；
- 网络预测dimensionless epsilon；
- 唯一训练目标为epsilon MSE；
- `score = -epsilon_hat / b(tau)`，`b(tau)`必须来自P24.1实际OU前向扰动定义；
- 训练时间使用积分theta时钟`tau`，模型时间嵌入为`100*tau/H`；
- `tau ∈ (0,H]`，不得在`tau=0`执行epsilon-to-score转换；
- 残差为有符号`GT/255 - OOF12k_B0`，恒等归一化；
- `alpha=1`；
- K16为100个原始物理时间区间、每区间16个子步，总NFE=1600；
- 末子步随机项按A1定义关闭；
- Raw与DC分开导出和评价。

P24.1的K16 Gaussian两种固定seed、三种案例通过2%门槛，只证明解析Gaussian和合成接口；不证明真实PAM模型已学会score，也不证明真实PAM残差尺度异常已经解决。

### 1.3 P23数据事实

- Train：4296个sample、157个source_group。
- Validation：936个sample、39个source_group。
- 12k/25k/50k三个节点各有4296个OOF预测及4296个有符号残差；每个sample在每个节点恰好出现一次。
- P23交付清单43,685项、约33.49GB；核验缺失0、哈希不一致0。
- OOF残差已核验为`float32(GT/255 - base)`逐元素一致。
- Train与Validation在sample_id、source_id、source_group和GT哈希层面保持独立。
- P23状态为`P23_OOF_COMPLETE`；这不等于ResidualPrior正式训练获批。

P25草案选择12k作为pilot基础预测候选，不代表改写P22预注册的50k主终点，也不代表12k已获批为最终部署节点。

Validation策略B是当前pilot候选。P23报告指出B的构造与单模型OOF条件较接近，但B−OOF来源组bootstrap区间跨0不等于统计等价；不得声称二者已证明等价。

### 1.4 数据源混淆警告

历史`DATA_PAIR_AUDIT_REPORT.md`中的6768组训练数据/84组开发数据属于另一套IR-SDE数据配对核验口径。**不得用该6768组清单替代P23的4296组Train OOF12k，也不得把其stride、phase或loader约定直接套用到P25。**

P25必须以P23 OOF12k、Validation B12k及其实际manifest为准。若代码引用其他数据目录，必须报告并阻断，不得自动拼接或重建。

## 2. 阶段A：只读预检与资产定位

定位并记录：
- P24.1最终报告、protocol、代码hash、K16结果和manifest；
- P25 JSON草案及真实PAM pilot方案；
- P23有效执行目录、OOF12k预测、残差数组、fold/source_group/sample_id映射；
- Validation B12k routing manifest、B0预测、对应LQ4/M4和样本映射；
- 当前ResidualPrior模型定义、训练入口、dataset/loader、OU前向、epsilon loss、score转换、A1/K16采样器；
- P23使用的B0模型结构与输出接口（只核对接口，不重新推理）。

只读要求：
- 源文件记录绝对路径、大小、mtime、SHA-256；关键Python文件记录类/函数名和行号。
- 不复制33.49GB P23全目录；只读取P25依赖的manifest和必要12k资产。
- 不重算五折、不重跑B0、不重新生成OOF、不改写历史报告。
- 不覆盖任何原代码、checkpoint、数组、日志或manifest。
- 所有新测试代码写入P25.0独立目录。

## 3. 阶段B：完整ResidualPrior网络接口审计

### 3.1 网络结构

P25候选配置：
- 现有4通道ResidualPrior架构，全新seed=777初始化权重；
- width=64；
- middle block数量=1；
- encoder配置`[1,1,1,28]`；
- decoder配置`[1,1,1,1]`；
- 输出为dimensionless epsilon。

必须从实际代码核对，不允许仅按JSON声明认定实现正确。记录总参数量、可训练参数量、输入/输出通道、各stage feature shape、padding/cropping和输出空间尺寸。

### 3.2 四通道输入契约

预期语义来自既有ResidualPrior设计：

```text
channel 0: 当前OU残差状态 x_tau
channel 1: LQ4
channel 2: M4
channel 3: 冻结的OOF12k B0基础预测
```

这是待核实契约，不是允许直接硬编码的假设。必须通过实际`forward()`、数据拼接代码和hook/shape trace确认顺序、dtype和数值来源。

逐项核验batch/channel/height/width、单通道属性、256×256空间对齐、LQ4/M4真实含义和取值集合、B0是否来自对应sample的OOF12k、x_tau是否由有符号残差按P24.1 OU公式扰动得到。不得仅凭`M4`名称推断mask编码；必须读取P23数据构造代码/manifest确认0/1语义和观测位置。

### 3.3 输出与loss契约

- 模型输出必须为与残差同空间尺寸的单通道dimensionless epsilon。
- 输出不得被当作残差本身、score或posterior mean。
- 训练监督只允许epsilon MSE；核对实际计算图，确认没有隐含L1、HP、Terminal、感知、分割、mask加权或其他未批准附加项。
- `score=-epsilon_hat/b(tau)`只在采样路径按P24.1定义转换；训练loss直接监督epsilon。
- 检查输出、loss及梯度的finite状态和shape。
- 不允许clamp、逐图Min-Max、z-score、经验缩放或后处理锐化。

## 4. 阶段C：OU时间输入、广播与score转换审计

### 4.1 时间契约

- 采样时间：`tau ∈ (0,H]`；
- 模型时间：`t_model = 100*tau/H`；
- 时间输入保持float32连续值；
- 不得round、floor、long化或转换成旧整数时间索引；
- 不得将旧T=100 checkpoint用于新时间定义；
- `tau=0`时不得执行`-epsilon_hat/b(tau)`。

### 4.2 shape与广播

逐项核验：
- OU扰动系数`a(tau)`、`b(tau)`的shape和广播；
- epsilon噪声与残差状态shape；
- 网络接收时间张量是否为`[B]`；
- 空间广播是否为`[B,1,1,1]`；
- time embedding是否接受非整数float并保留batch维；
- batch大于1时每个样本时间是否独立、没有错位；
- CPU/GPU迁移后时间dtype/device是否一致。

至少用B=1和B=4两种合成batch；B=4时为每个样本指定不同的非整数tau，证明没有把一个标量时间错误广播给整个batch。

### 4.3 epsilon与score转换

从P24.1实际函数核验：
- `b(tau)`与OU前向扰动标准差一致；
- score符号为负；
- 除法只发生在合法正tau；
- 训练和采样采用同一个H、theta时钟和系数表；
- 不存在重复除以255、重复乘scale或混用sigma与sigma²。

输出逐环节表：输入变量、数学含义、shape、dtype、单位、公式、代码位置、核验结果。

## 5. 阶段D：K16采样器完整接口审计

固定采样定义：

```text
original physical intervals = 100
substeps per original interval = 16
total score network evaluations (NFE) = 1600 / sample
alpha = 1
Raw and DC = separate outputs
last stochastic substep = off per A1 definition
```

必须从实际采样代码确认：
- 100个原始区间物理theta/sigma时间范围没有改变；
- 每个区间16个子步；
- 子步时间顺序、反向方向正确；
- 网络时间输入为连续`100*tau/H`；
- 每个子步score转换、漂移、扩散和随机项符合P24.1；
- 末子步随机项关闭位置正确；
- NFE计数器实际为1600；
- `alpha=1`没有被隐式覆盖；
- Raw与DC分开保存；DC只在真实观测位置执行A1规定的替换，未观测位置保持Raw。

合成测试允许：
- 用随机合成张量和mock epsilon网络跑完整K16时间网格，核对1600次调用、时间顺序、边界和随机项次数；
- 用真实ResidualPrior网络对合成张量执行少量代表性非整数时间forward；
- 对合成loss执行backward核验梯度有限，但不得调用optimizer.step。

禁止真实PAM图像、GT、LQ、M4或B0预测参与forward；禁止运行39张或936张真实PAM K16推理。

使用合成mask和合成图像验证Raw/DC逻辑：Raw不被DC覆盖；DC只修改观测位置；未观测位置DC与Raw逐元素一致；无全图替换、错误stride、phase偏移或mask广播错误。

## 6. 阶段E：Train OOF12k数据清单冻结

P25候选Train必须使用P23冻结的4296个sample、157个source_group、12k节点OOF基础预测和对应有符号残差目标。

每个sample唯一映射到：

`sample_id → source_group → held_out_fold → OOF12k base prediction → signed residual target`

必须核验：
1. 4296个sample_id唯一，157个source_group计数正确。
2. 每个sample在12k OOF预测中恰好出现一次。
3. base prediction来自其source_group被held-out的fold。
4. 禁止使用模型训练时见过该sample/source_group的in-sample B0预测。
5. residual target遵循`float32(GT/255 - OOF12k_B0)`，sample与空间坐标一致。
6. residual不得截断为非负，不得clamp，不得逐图归一化。
7. LQ4、M4、B0、residual target的sample_id和空间坐标一一对应。
8. Train source_group不得与Validation 39组交叉。
9. 12k仅为P25 pilot候选，不得改写P22预注册50k主终点。

任一sample缺失、重复、fold路由错误或in-sample base混入，立即标记`BLOCKED_DATA_LINEAGE`。

生成`train_oof12k_manifest_frozen.csv`，至少包含sample_id、source_id、source_group、held_out_fold、LQ4/M4/OOF12k B0/residual target路径及哈希、shape/dtype、manifest来源版本和行级状态。只冻结清单和必要哈希，不复制大型数组。

## 7. 阶段F：Validation B12k与39组monitor冻结

### 7.1 Validation主策略

P25候选主策略为冻结的single-fold routing B12k：
- Validation总量936个sample；
- 39个source_group；
- 每组按`sample_id`字典序取首个样本；
- 合计39个固定monitor样本。

必须从P23冻结routing manifest读取每组对应fold及B12k预测。不得重新分组、临时选择fold或用C五折均值替代B。

### 7.2 Monitor选择规则

- 只依据sample_id字典序和source_group分组；
- 不读取GT像素用于选择；
- 不依据B0误差、血管密度、清晰度、模型输出或任何结果筛选；
- 某组无可用sample或ID重复，报告并阻断，不得临时挑选其他patch。

冻结`validation_B12k_39_monitor_manifest.csv`，包含sample_id、source_id、source_group、routing_fold、B12k预测路径/哈希、匹配B0路径/哈希、LQ4/M4路径/哈希、GT文件哈希（优先从既有manifest读取；如必须新算，只允许计算文件字节SHA，不解码、不查看像素、不参与筛选）、选择规则和选择前manifest版本。

### 7.3 后续指标（本阶段只冻结，不计算）

主指标：
- 固定39个monitor；
- Raw输出、未观测区域MAE；
- source_group等权；
- 与同sample、同routing、同输入B0配对比较。

统一差值符号：

`delta_MAE = MAE(ResidualPrior Raw) - MAE(matching B0 Raw)`

负值表示ResidualPrior误差更低，正值表示更差。

辅助指标：HP1/HP2 MAE、gradient MAE、direction cosine及coverage、observed区域MAE、residual std、Raw输出范围、前向扰动状态上的epsilon target MSE/score相关性/cosine/范数比。

39组monitor只用于pilot诊断，不能宣称等同完整936张Validation，也不能作为最终泛化结论。

## 8. 阶段G：设备配置与四卡DDP冲突审计

### 8.1 当前P25 JSON配置

当前草案明确：
- physical GPU `[0]`；
- 单卡运行，不启动DDP；
- global batch=4；
- gradient accumulation=1；
- GPU1–3不占用、不干预。

P25.0先按该单卡草案核验GPU0环境和完整网络设备迁移，不得擅自将JSON改成四卡。

### 8.2 与此前四卡要求的冲突

此前提出过四张RTX 3090训练，但当前P25 pilot JSON明确是GPU0单卡。两者不是同一执行配置。

在`ddp_profile_conflict_note.md`中记录：
- 当前单卡方案：GPU0、global batch4、accumulation1。
- 若四卡仍是必须条件，需另行形成DDP方案并由用户确认。
- 若四卡保持global batch4，算术上对应每卡batch1（world_size=4、accumulation1）；这只是配置推演，不是批准设置。
- 若每卡batch4，则global batch变为16，不再是当前草案的同一有效batch。
- 四卡方案还需单独审查DistributedSampler、每rank RNG、梯度同步、loss归约、checkpoint恢复和有效更新计数。

P25.0不启动torch.distributed、不运行四卡测试、不更改global batch。**用户明确确认单卡或四卡之前，不得启动P25.1训练。**

### 8.3 GPU资源检查

- 只读执行`nvidia-smi`和进程检查。
- GPU0若被其他任务占用，停止或等待，不抢占。
- GPU1–3不发送任务、不杀进程、不修改显存占用。
- 不修改CUDA、驱动、NVML或系统环境。
- GPU0可用时，最多进行本文件规定的合成forward/backward与接口测试。

## 9. 阶段H：运行预算

依据P25草案：
- 单张图K16需要1600次score网络评估。
- 39张monitor每个checkpoint需要62,400次网络评估。
- 100/300/1000三个节点全部评估共187,200次网络评估。
- 完整936张Validation三个节点需4,492,800次网络评估；本轮和当前pilot草案均不自动执行。
- 6 GPU小时是P25 pilot预算上限，不是实测运行时间或完成保证。
- 超出预算必须暂停并报告，不得自动增加GPU、延长时间或减少monitor后声称完成原方案。

P25.0可对少量合成forward记录耗时作为粗略参考；不得宣称已准确预测完整pilot壁钟时间。

## 10. 验收矩阵与停止条件

| 类别 | PASS条件 | 不通过时 |
|---|---|---|
| 来源资产 | P24.1/P23有效manifest与hash可追溯 | BLOCKED |
| 网络结构 | 实际代码与P25结构配置一致 | BLOCKED |
| 输入通道 | 四通道语义、顺序、shape逐项验证 | BLOCKED |
| 输出 | 单通道dimensionless epsilon，空间尺寸一致 | BLOCKED |
| 时间 | tau连续float，modeltime=100tau/H，无整数化 | BLOCKED |
| Score | score=-epsilon/b(tau)，b与OU扰动一致 | BLOCKED |
| Loss | epsilon MSE only，无未批准附加项 | BLOCKED |
| K16 | 100×16、NFE1600、边界/随机项正确 | BLOCKED |
| Train | 4296样本、157组、12k OOF唯一、无in-sample base | BLOCKED |
| Validation | B12k routing冻结，39组各1个字典序首patch | BLOCKED |
| 资源 | GPU0映射清楚，GPU1–3未干预 | BLOCKED |
| 历史资产 | P22/P23/P24原文件未修改 | BLOCKED |

立即停止条件：
- 任一manifest、checkpoint或代码SHA不匹配；
- OOF12k预测或残差缺失、重复、错配；
- 发现in-sample B0进入Train；
- Validation B无法从冻结manifest复现；
- monitor选择使用GT像素或预测结果；
- 网络输入/输出通道或时间shape不一致；
- 时间被round/floor/long化，或tau=0参与score除法；
- K16实际NFE不是1600，或末子步随机项规则不符；
- GPU0资源冲突；
- GPU1–3被意外占用或干预；
- 代码意图自动训练、自动执行真实PAM forward或自动启动DDP。

遇到问题只记录证据、保留失败日志、停止当前子任务；不得自行修补后继续。允许的修复仅限P25.0独立测试副本，并须有单变量记录。不得修改P22/P23/P24原始代码和资产。

## 11. 本阶段禁止事项

- 不执行optimizer.step，不增加ResidualPrior训练更新。
- 不创建或保存新的训练checkpoint。
- 不加载旧20-update ResidualPrior checkpoint作为warm start。
- 不执行真实PAM图像的learned/zero/oracle forward。
- 不读取Validation GT像素，不以GT筛选39组monitor。
- 不运行39张或936张完整K16真实PAM评估。
- 不重训NAFNet-B0，不重跑P23五折，不重建OOF。
- 不把6768组历史IR-SDE数据替代P23的4296组OOF训练数据。
- 不将12k pilot候选写成已批准的最终主终点。
- 不擅自从GPU0切换到四卡DDP，也不擅自把global batch改为16。
- 不改alpha，不clamp，不逐图归一化，不锐化，不增加HP/Terminal/感知/分割损失。
- 不删除、移动、覆盖P22/P23/P24历史资产。
- 不修改系统CUDA、驱动、NVML或其他用户进程。

## 12. 输出目录与交付物

新建独立目录：

```text
/data1/tw/xishu/PAM_Training/experiments/P25_0_full_model_interface_data_freeze_audit_20261118/
```

建议结构：

```text
00_preflight/
01_asset_and_code_audit/
02_full_model_synthetic_test/
03_time_score_contract/
04_k16_sampler_test/
05_train_oof12k_freeze/
06_validation_B12k_monitor_freeze/
07_device_and_ddp_review/
08_decision/
logs/
manifests/
```

必须交付：
1. `p25_0_asset_inventory.csv`
2. `p25_0_code_hash_manifest.json`
3. `p25_0_config_hash_manifest.json`
4. `full_model_io_contract.md`
5. `time_and_score_contract.md`
6. `data_source_lineage.md`
7. `train_oof12k_manifest_frozen.csv`
8. `validation_B12k_39_monitor_manifest.csv`
9. `monitor_selection_protocol.json`
10. `synthetic_full_model_forward_test.json`
11. `synthetic_backward_no_optimizer_test.json`
12. `sampler_K16_integration_test.json`
13. `raw_dc_mask_logic_test.json`
14. `gpu_device_resource_report.md`
15. `ddp_profile_conflict_note.md`
16. `p25_0_decision_report.md`
17. `p25_0_status.json`
18. `deliverables_manifest.json`

每个产物记录完整路径、字节数、SHA-256、生成时间、状态和来源。状态只能使用`PASS`、`WARN`、`BLOCKED`、`SKIPPED`。

`p25_0_status.json`至少包含：

```json
{
  "technical_audit_status": "PASS | WARN | BLOCKED",
  "p25_1_launch_status": "NOT_AUTHORIZED",
  "real_pam_forward_executed": false,
  "optimizer_updates": 0,
  "new_checkpoint_created": false,
  "old_20update_checkpoint_loaded": false,
  "train_manifest_frozen": true,
  "validation_monitor_manifest_frozen": true,
  "execution_profile": "GPU0_SINGLE_CARD_DRAFT",
  "four_gpu_ddp_status": "NOT_APPROVED",
  "waiting_for_user_approval": true
}
```

若某冻结清单无法生成，相应字段设为false并将整体状态标记为BLOCKED；不得用空清单冒充冻结成功。

## 13. Codex最终执行顺序

1. 读取本执行书及第1节所有来源文件。
2. 只读核验P24.1、P23有效目录和P25 JSON草案的版本、路径及SHA。
3. 静态审计完整ResidualPrior、dataset/loader、OU扰动、epsilon MSE、score转换和A1/K16代码。
4. 生成完整网络输入/输出、时间、单位和设备契约。
5. 用合成张量完成B=1/B=4整网forward及无optimizer的backward测试。
6. 用mock网络验证完整K16时间网格和1600次调用；用真实网络对少量合成非整数时间做接口forward。
7. 用P23冻结manifest生成Train OOF12k清单并核验4296样本/157组。
8. 从冻结Validation B12k routing manifest按字典序规则冻结39组monitor；不读取GT像素。
9. 检查GPU0与GPU1–3状态，记录当前P25单卡草案与此前四卡要求的配置冲突。
10. 输出报告、冻结清单、状态JSON和SHA-256 manifest。
11. **停止等待用户确认。不得训练、不得执行真实PAM forward、不得启动P25.1。**

---

**P25.0完成后，Codex应能明确回答四个问题：完整网络是否真的预测epsilon；OU时间和K16是否与P24.1一致；Train是否只使用真正的OOF残差；Validation B的39个monitor是否在不看GT结果的前提下被冻结。只有这些问题全部有可复核证据，P25.1才值得进入训练审批。**
