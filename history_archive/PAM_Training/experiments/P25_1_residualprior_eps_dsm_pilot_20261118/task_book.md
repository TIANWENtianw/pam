# P25.1：ResidualPrior新参数化模型训练与真实PAM Pilot评估执行方案

**Codex服务器端执行文档｜V1.0｜2026-11-18**

> **阶段目标：** 在P25.0技术审计通过、数据清单冻结的基础上，建立独立的正式训练入口，使用全新seed=777权重训练Route A ResidualPrior，并在三个checkpoint上对冻结的39组Validation B12k monitor进行Learned、Zero及受限Oracle诊断。
>
> **执行配置：GPU0单卡、global batch=4、FP32、最多1000次成功更新、K16。**
>
> **授权边界：** 本文件是训练方案和Codex执行规范，不等于正式启动授权。Codex可以完成训练入口实现、静态检查和无真实PAM的合成预检；在用户明确批准正式训练前，不得创建训练进程、执行真实PAM forward或optimizer.step。

## 0. 给Codex的总任务

严格按以下阶段执行：

1. 读取P25.0结果核查总结、P25.0冻结清单、P24.1决策报告、真实PAM诊断方案和P25 pilot JSON。
2. 复核P25.0 PASS证据及所有输入manifest、代码/配置哈希；不得重新生成或替换冻结数据。
3. 建立独立的P25.1正式训练入口。P25.0的`SYNTHETIC_AUDIT_ONLY` wrapper/loss和CPU-only dataset入口不能直接当作正式训练入口；旧P22的in-sample/L1训练入口也不得复用。
4. 在不运行真实PAM数据forward的前提下，完成训练入口静态检查、合成batch计算图检查、optimizer/scheduler配置检查和checkpoint读写演练（只用合成数据）。
5. 输出启动前报告并停止，等待用户明确批准正式训练。
6. 获得明确批准后，才允许按本方案启动单卡Pilot；最多1000次成功更新，checkpoint为100、300、1000。
7. 每个checkpoint按固定39组monitor执行Learned/Zero/受限Oracle诊断；严格控制K16 NFE和6 GPU小时总预算。
8. 最终输出训练、恢复、尺度、细节和风险报告。不得把39组pilot结果写成完整936张Validation结论。

## 1. 来源依据与已冻结事实

### 1.1 必须读取的来源

```text
P25.0结果核查总结_20261118.md
P25.0:
  p25_0_decision_report.md
  p25_0_status.json
  train_oof12k_manifest_frozen.csv
  validation_B12k_39_monitor_manifest.csv
  monitor_selection_protocol.json
  p25_0_code_hash_manifest.json
  p25_0_config_hash_manifest.json
  deliverables_manifest.json
P24.1:
  p24_1_decision_report.md
  Route A公式、时间、score转换和K16协议文件
P25候选方案:
  real_PAM_diagnostic_and_pilot_plan.md
  p25_pilot_proposal_DRAFT.json
```

P25.0服务器结果目录：

```text
/data1/tw/xishu/PAM_Training/experiments/P25_0_full_model_interface_data_freeze_audit_20261118
```

P25.1建议独立目录：

```text
/data1/tw/xishu/PAM_Training/experiments/P25_1_residualprior_eps_dsm_pilot_20261118
```

创建目录前必须检查路径是否已存在。若已存在，不覆盖、不清理，先报告并等待用户决定新目录名。

### 1.2 P25.0已通过的事实

P25.0于2026-11-18完成，`technical_audit_status=PASS`。已核实：
- ResidualPrior width=64，4输入通道、1输出通道，可训练参数76,606,081。
- 合成B=1、B=4和255×253输入forward通过。
- B=4 backward的668个梯度张量存在且有限。
- 实际输入顺序经hook逐元素核实为`[x_tau, LQ4, M4, B0]`。
- 每个样本保留独立非整数时间；模型时间为float32、shape `[B]`。
- K16为100个原始物理区间×16子步，mock网络调用1600次、随机项1599次，末子步关闭随机项，tau递减且始终为正，alpha=1。
- Train冻结4296个样本、157个source_group，held-out映射正确，in-sample混入0。
- Validation B12k共936张；39个source_group各按sample_id字典序取首个样本，形成39张固定monitor；未按GT像素或预测效果筛选。
- Train/Validation在sample_id、source_id、source_group和解码GT哈希层面交集为0。
- P25.0独立修复了DeviceSafeClock候选路径；P24.1历史代码未修改。
- 本轮没有optimizer update、没有新checkpoint、没有真实PAM learned/zero/oracle forward。

**P25.0 PASS只证明工程接口和数据准备核验通过，不证明模型已学会epsilon/score，也不证明真实PAM恢复效果改善。**

### 1.3 P25.1必须沿用的Route A

- 连续OU前向扰动；
- 网络预测dimensionless epsilon；
- 唯一训练目标为epsilon MSE；
- 采样路径按`score = -epsilon_hat / b(tau)`转换；
- `b(tau)`必须取自P24.1冻结的OU前向扰动定义；
- 训练时间使用积分theta时钟`tau`，模型时间为`100*tau/H`；
- `tau ∈ (0,H]`，不得在tau=0做epsilon-to-score除法；
- 残差目标为有符号`float32(GT/255 - OOF12k_B0)`；
- 恒等残差归一化，不做逐图归一化；
- `alpha=1`；
- K16保持100个原始物理时间区间、每区间16子步，总NFE=1600；
- 最后一个子步按A1定义关闭随机项；
- Raw与DC分开输出、分开保存、分开评价。

不得重新发明OU系数、改变theta时钟、改用旧T=100整数时间checkpoint或将网络输出重新解释成残差/score/posterior mean。

## 2. P25.1训练配置冻结表

| 项目 | P25.1配置 |
|---|---|
| 执行设备 | GPU0 |
| 训练方式 | 单卡，不启用DDP |
| Global batch | 4 |
| Gradient accumulation | 1 |
| 随机种子 | 777 |
| 权重初始化 | 全新初始化，不warm-start |
| 网络 | 原4通道ResidualPrior架构 |
| Width | 64 |
| Middle blocks | 1 |
| Encoder blocks | `[1,1,1,28]` |
| Decoder blocks | `[1,1,1,1]` |
| 输出 | 单通道dimensionless epsilon |
| 参数量核对 | 76,606,081（若代码版本不同必须阻断并解释） |
| 精度 | FP32，不启用AMP |
| Optimizer | AdamW |
| Learning rate | `4e-5` |
| Betas | `(0.9, 0.9)` |
| Weight decay | `0` |
| Scheduler | CosineAnnealingLR |
| `T_max` | `1000` |
| `eta_min` | `1e-7` |
| Loss | epsilon MSE only |
| Gradient clipping | 关闭 |
| EMA | 关闭 |
| Data augmentation | 关闭 |
| 残差归一化 | identity |
| 最大成功更新 | 1000 |
| Checkpoint | 100 / 300 / 1000 |
| 采样 | K16，1600 NFE/样本 |
| GPU总预算 | 6 GPU小时上限 |

### 2.1 训练数据

- Train样本数：4296。
- source_group：157。
- 监督来源：P23冻结OOF12k。
- 每个sample必须使用对应held-out fold生成的B0。
- 目标残差：`float32(GT/255 - OOF12k_B0)`。
- 禁止in-sample B0、非OOF替代、非负截断、clamp、逐图归一化。
- Validation B12k不得进入训练、梯度计算、scheduler选择或训练早停决策。

### 2.2 四通道输入与训练目标

实际网络输入契约已由P25.0 hook核实：

```text
channel 0: x_tau
channel 1: LQ4
channel 2: M4
channel 3: matching OOF12k B0
time input: modeltime = 100 * tau / H, float32, shape [B]
network output: epsilon_hat, one channel
target: sampled standard Gaussian epsilon
loss: epsilon MSE only
```

每个训练样本从真实有符号残差目标出发，按P24.1冻结OU前向过程和该样本的`tau`、Gaussian epsilon构造`x_tau`。不得自行替换为其他扩散过程或使用不同噪声尺度。

### 2.3 启动前必须显式冻结的两个实现细节

P25 JSON规定了epsilon MSE和时间均匀采样，但若实现代码/协议未唯一确定以下细节，Codex不得自行悄悄选择：

1. **MSE reduction与像素聚合方式**：从P24.1冻结loss实现读取实际定义，记录`mean/sum`、张量shape和是否有mask权重。若冻结实现没有明确规定，提出候选并停止等待确认；不得添加mask加权或其他loss。
2. **Train sampler顺序**：优先沿用P23/P25已冻结loader中可追溯的确定性策略。若无既定策略，建议使用seed=777控制的shuffle、每个epoch无放回遍历4296个样本、batch=4；将其标记为P25.1新增执行约定并写入config hash，启动前向用户报告。不得静默改变样本采样分布。

## 3. 正式训练入口实现要求

### 3.1 与P25.0审计入口隔离

P25.0报告明确指出：
- 当前wrapper/loss带`SYNTHETIC_AUDIT_ONLY`限制；
- dataset入口只完成CPU读取与collate；
- 旧P22 in-sample/L1训练入口不能直接复用。

因此P25.1必须建立独立的正式训练入口，例如：

```text
train_p25_1_eps_dsm.py
```

该入口可复用已审核的模型结构、DeviceSafeClock、OU系数和score转换实现，但必须：
- 使用独立P25.1 namespace；
- 显式检查P25.0冻结manifest和SHA；
- 只读取冻结Train OOF12k清单；
- 不加载旧20-update checkpoint；
- 不导入或调用旧P22 in-sample/L1训练目标；
- 不绕过`SYNTHETIC_AUDIT_ONLY`限制直接将测试wrapper用于训练；
- 保存实际运行代码、配置和依赖版本hash。

### 3.2 训练循环语义

- 每次成功更新的batch大小为4。
- 对batch中每个样本独立采样`tau ~ Uniform(0,H]`，时间张量shape `[B]`。
- 每个样本独立采样标准Gaussian epsilon。
- 使用P24.1冻结OU前向系数构造`x_tau`。
- 网络输出dimensionless epsilon。
- 仅计算冻结定义的epsilon MSE。
- 检查loss和梯度finite后执行一次AdamW更新。
- 每次成功`optimizer.step()`后成功更新计数加1，并按冻结scheduler约定推进一次CosineAnnealingLR。
- 不执行梯度裁剪、EMA或增强。
- 1000次成功更新或6 GPU小时上限先到者触发停止。
- 非有限loss/梯度不得跳过后继续训练；立即停止并保留失败现场。

### 3.3 训练日志

至少记录：
- 成功更新计数、epoch/样本索引；
- 当前learning rate；
- epsilon MSE；
- loss finite状态；
- gradient finite状态和global gradient norm（只记录，不裁剪）；
- 参数norm、模型输出epsilon的均值/std/min/max；
- `tau`分布及modeltime范围；
- `x_tau`、目标残差和epsilon的shape/dtype/device/std；
- GPU0显存allocated/reserved、GPU利用率和单步耗时；
- 当前代码、配置、数据manifest SHA。

不得把随机初始化阶段的epsilon MSE=1.00409当作训练基准或恢复性能结论。

## 4. Checkpoint与可恢复性

在成功更新100、300、1000时分别保存独立checkpoint，不覆盖历史节点。

每个checkpoint至少包含：
- model state；
- optimizer state；
- scheduler state；
- successful_update；
- seed与Python/NumPy/PyTorch CPU/CUDA RNG状态；
- sampler/数据遍历位置；
- 完整训练config；
- 代码commit/hash；
- Train manifest hash；
- P24.1 Route A协议hash；
- checkpoint文件SHA-256。

保存采用临时文件写入后原子替换；写完立即重新计算SHA-256并检查可读性。任何哈希不一致立即停止。

旧20-update checkpoint仅保留为历史对照资产，不得加载、微调或改名冒充P25.1新权重。P25.1权重使用独立namespace：

```text
P25_PILOT_EPS_DSM_CLOCK_NEW_WEIGHTS
```

## 5. 39组Validation B12k Pilot评估

### 5.1 固定monitor

使用P25.0冻结的`validation_B12k_39_monitor_manifest.csv`：
- 39个source_group，每组一个固定sample。
- 选择规则为每组sample_id字典序首个。
- 不重新抽样，不依据GT、B0误差、血管密度或模型输出换样。
- 使用冻结single-fold routing B12k及matching B0。
- 不用A或C路由替代B主策略。
- 不把39组结果写成完整936张Validation结论。

### 5.2 三条诊断路径

对每个checkpoint执行：

**Learned**
- 使用当前P25.1 checkpoint预测epsilon。
- 按Route A转换score。
- 使用K16完整逆向采样。
- 只使用允许的条件输入：LQ4、M4、matching B0及采样状态。
- 不将Validation GT作为模型条件或采样输入。

**Zero**
- score设为零，作为反向过程控制。
- 使用与Learned相同的样本、K16时间网格、初始随机状态和预先冻结的随机数流。
- 用于判断学习到的score是否提供有效修正，不是竞争模型。

**Oracle**
- 标记为`ORACLE_NOT_DEPLOYABLE`。
- 只能沿用已冻结真实PAM诊断方案中明确定义的Oracle条件代数/数值对照。
- 不得自行发明Oracle公式；若冻结定义无法复现，标记`SKIPPED`并说明原因。
- Oracle不能作为可部署模型、不能作为主要恢复性能，也不能与Learned并列宣称为实际方法。

三路使用同一固定样本和同一预先冻结的采样随机性。训练seed=777必须记录；验证采样RNG单独冻结并记录，不能与训练中可变RNG状态共享。若原方案未指定验证采样seed，启动前先写入配置并等待确认。

### 5.3 K16计算量

- 每张图：1600次score网络评估。
- 39张monitor、每个checkpoint：62,400次网络评估。
- 100/300/1000三个checkpoint：187,200次Learned网络评估。
- Zero/Oracle数值计算成本单独记录；不得把它们虚报为网络NFE。
- 完整936张Validation三个节点需要4,492,800次网络评估，本阶段不执行。

每个checkpoint均保存Raw与DC两个输出，但主指标只使用Raw。DC用于检查观测点一致性，不得用DC结果替代Raw恢复能力。

## 6. 评价指标与报告口径

### 6.1 主指标

固定39个monitor，使用matching B0作为配对基线：

\[
\Delta MAE_g =
MAE(\mathrm{ResidualPrior\ Raw}_g)-
MAE(\mathrm{matching\ B0}_g)
\]

主统计为39个source_group等权平均：

\[
\overline{\Delta MAE}
=\frac{1}{39}\sum_{g=1}^{39}\Delta MAE_g
\]

- 负值：ResidualPrior Raw未观测区域误差更低。
- 正值：ResidualPrior Raw未观测区域误差更高。
- 同时报告每组delta、均值、中位数、标准差、正负组数和分布。
- 未观测区域定义严格沿用P25.0冻结的M4 mask语义，不得自行猜测0/1含义。
- GT只用于恢复结果评价，不用于monitor选择、训练、score条件或采样输入。

不得只报告全局像素池化MAE而隐藏source_group差异。

### 6.2 辅助指标

每个checkpoint、每条适用路径分别报告：
- HP1 MAE；
- HP2 MAE；
- Gradient MAE；
- Direction cosine及coverage；
- Observed区域MAE；
- 预测残差std；
- Raw输出范围；
- epsilon target MSE；
- score相关性、cosine及范数比。

HP1/HP2、gradient、direction和coverage的滤波器、边界处理、mask及聚合口径沿用已冻结的真实PAM诊断方案；若该方案没有完整定义，先列为未定义项，不得自行修改后与旧结果混比。

### 6.3 已知forward状态上的score诊断

可在独立诊断支路中使用Validation GT对应的真实残差构造已知OU forward扰动状态，检查网络在已知epsilon目标下的epsilon MSE及score相关性/cosine/范数比。

该支路必须标记为`GT_CONDITIONED_FORWARD_DIAGNOSTIC`：
- 只用于检查网络是否学到条件扰动score相关信息；
- 不得与Learned逆向恢复结果混为一谈；
- 不得把GT派生的扰动状态输入主Learned采样链；
- 不得据此声称模型部署时可以访问GT。

另将forward-state score统计与off-distribution reverse-chain状态/范数增长分开报告。

## 7. 残差尺度与异常停止

以下条件来自P25 pilot草案，必须严格执行：

| 触发条件 | 动作 |
|---|---|
| loss、gradient、state或score出现NaN/Inf | 立即停止训练/推理，保留日志和最后有效checkpoint |
| checkpoint、manifest或代码hash不匹配 | 立即停止，不得继续 |
| 采样残差std > 10 | 暂停pilot，标记`SCALE_BLOCKED` |
| 采样残差std相对同一固定样本目标std的ratio > 100 | 暂停pilot，标记`SCALE_BLOCKED` |
| GPU0资源冲突 | 停止或等待，不抢占 |
| GPU1–3被意外触碰/占用 | 立即停止并报告 |
| 达到1000次成功更新 | 停止训练 |
| 达到6 GPU小时总预算 | 停止整个pilot，不自动延长 |

尺度ratio按同一样本的预测残差std与目标残差std计算；分子、分母、统计区域和mask必须在首次运行前写入配置并冻结。若P25冻结代码对ratio有不同明确定义，以冻结代码为准并在报告中说明，不得改变阈值。

禁止通过clamp、alpha缩放、逐图归一化、后处理锐化或自动增加训练步数来绕过尺度停止条件。出现尺度阻断后，保留现场并分析原因，不能自动“修到能跑”。

CUDA OOM、checkpoint写入失败或数据worker异常也必须安全停止；不得自动降低Batch、切换FP16、减少monitor或切换GPU后继续声称执行原方案。

## 8. GPU、运行时间与资源约束

- 只使用GPU0。
- GPU1–3不占用、不发送任务、不终止其他进程。
- 不启动DDP，不使用四卡，不改变global batch。
- 不修改CUDA、驱动、NVML或系统环境。
- GPU0启动前检查显存和进程；资源冲突时停止或等待。
- P25.0合成forward峰值allocated约10.11GiB，不包含AdamW状态；不能据此保证正式训练显存充足。
- FP32、Batch=4为固定方案；OOM时停止并报告，不自动改为Batch=1或AMP。
- 6 GPU小时是训练、checkpoint及pilot评估的总预算上限，不是实测完成时间承诺。
- 预算耗尽时报告已完成更新数、已完成checkpoint和已完成monitor评估范围；不得把未完成部分标成PASS。

## 9. 训练与评估执行顺序

### 阶段A：正式训练入口准备（不运行真实PAM）

1. 复核P25.0状态、冻结manifest和hash。
2. 创建独立P25.1代码与配置目录。
3. 建立正式训练入口，保留P25.0合成审计入口原样。
4. 完成训练数据CPU读取、collate、OU合成扰动、loss、反向梯度的合成数据测试。
5. 演练optimizer/scheduler配置和checkpoint保存/读取，只用合成数据。
6. 检查GPU0资源、显存预算、磁盘空间和checkpoint路径。
7. 输出`p25_1_prelaunch_report.md`、config hash和代码hash。
8. **停止等待用户明确授权正式训练。**

### 阶段B：正式训练（获批后）

1. 使用全新seed=777初始化网络。
2. 确认GPU0、Batch=4、FP32、AdamW和Cosine配置。
3. 从冻结Train OOF12k清单加载数据。
4. 按Route A进行OU扰动和epsilon MSE训练。
5. 更新100后保存checkpoint并运行39组monitor评估。
6. 更新300后保存checkpoint并运行39组monitor评估。
7. 更新1000后保存checkpoint并运行39组monitor评估。
8. 任一停止条件触发立即停止；不得跳过停止条件继续运行。

### 阶段C：最终整理

1. 汇总三个checkpoint的训练曲线和epsilon预测诊断。
2. 汇总Learned、Zero、Oracle适用范围内的对照。
3. 汇总39组Raw未观测MAE配对差值及source_group等权统计。
4. 汇总细节、方向、观测区域和残差尺度指标。
5. 说明所有未完成节点、未完成样本及SKIPPED项目。
6. 输出P25.1决策报告并等待下一阶段审批。

## 10. P25.1验收与决策原则

现有冻结方案定义了主指标和停止阈值，但没有给出可据以宣布模型成功的最小MAE改善量。因此Codex必须报告实际数值和组间分布，不能自行设定事后阈值。

最终决策至少回答：

1. 训练loss是否稳定，是否出现梯度或参数异常？
2. epsilon预测是否相对于随机初始化表现出可解释的学习变化？
3. forward-state score诊断是否合理？
4. reverse-chain残差std是否正常，有无幅度放大？
5. Learned相对matching B0的Raw未观测MAE是否下降？
6. 改善是否集中在少数source_group，还是具有较广泛一致性？
7. HP1/HP2、Gradient和Direction是否同步改善，还是出现平滑/伪细节代价？
8. Raw与DC差异是否符合预期观测约束？
9. 100、300、1000三个节点中，哪个节点呈现更好的综合证据？
10. 39组pilot是否足以支持下一步完整936张评估，还是需要先修正方法？

**delta_MAE<0是有利方向，不自动等于模型已成功；39组pilot也不能替代完整936张验证。**

## 11. 本阶段禁止事项

- 不加载旧20-update checkpoint，不warm-start。
- 不复用旧P22 in-sample/L1训练入口。
- 不修改P23 OOF、P22主终点或P24.1数学定义。
- 不改变epsilon MSE、OU时钟、`b(tau)`、alpha=1或K16。
- 不增加HP、Terminal、感知、分割或mask加权损失。
- 不启用EMA、增强、梯度裁剪、AMP或DDP。
- 不更改Batch=4、GPU0单卡或自动降低训练配置。
- 不用Validation GT训练、筛选monitor或作为Learned采样输入。
- 不把Oracle写成可部署恢复模型。
- 不把39组结果宣称为完整936张Validation结论。
- 不运行完整936张三节点K16评估。
- 不自动增加训练更新、GPU小时或monitor缩减。
- 不使用clamp、alpha调节、逐图归一化或锐化绕过尺度问题。
- 不删除、移动或覆盖P22/P23/P24/P25.0历史资产。

## 12. 必须交付的文件

P25.1独立目录至少交付：

1. `p25_1_prelaunch_report.md`
2. `p25_1_config_frozen.json`
3. `p25_1_code_hash_manifest.json`
4. `p25_1_data_hash_manifest.json`
5. `p25_1_train_entrypoint_audit.md`
6. `p25_1_synthetic_train_path_test.json`
7. `p25_1_checkpoint_io_test.json`
8. `p25_1_train_log.csv`
9. `checkpoint_step100.pt`
10. `checkpoint_step300.pt`
11. `checkpoint_step1000.pt`
12. `checkpoint_hash_manifest.json`
13. `monitor_learned_zero_oracle_results.csv`
14. `monitor_groupwise_delta_mae.csv`
15. `monitor_secondary_metrics.csv`
16. `forward_state_score_diagnostics.csv`
17. `reverse_chain_scale_diagnostics.csv`
18. `p25_1_resource_usage.csv`
19. `p25_1_decision_report.md`
20. `p25_1_status.json`
21. `deliverables_manifest.json`

若正式训练未获批准，只交付第1–7项及状态文件；不得创建训练checkpoint或真实PAM评估结果文件冒充已完成。

`p25_1_status.json`至少包含：

```json
{
  "status": "PRELAUNCH_READY | NOT_AUTHORIZED | RUNNING | COMPLETED | BLOCKED | PARTIAL",
  "execution_profile": "GPU0_SINGLE_CARD",
  "global_batch": 4,
  "gradient_accumulation": 1,
  "seed": 777,
  "precision": "FP32",
  "max_successful_updates": 1000,
  "successful_updates": 0,
  "real_pam_forward_executed": false,
  "optimizer_updates": 0,
  "old_20update_checkpoint_loaded": false,
  "monitor_manifest_hash_verified": true,
  "train_manifest_hash_verified": true,
  "four_gpu_ddp": false,
  "gpu_hour_budget": 6,
  "waiting_for_user_approval": true
}
```

字段必须按真实执行状态填写，不得为了符合模板把未完成项目标为true或PASS。

## 13. Codex最终执行指令

1. 读取本方案及所有来源文件。
2. 核对P25.0 PASS、P24.1 Route A、Train OOF12k和39组Validation monitor的冻结哈希。
3. 建立独立正式训练入口，确保不复用synthetic-only wrapper或旧P22 in-sample/L1入口。
4. 完成无真实PAM数据的合成训练路径与checkpoint I/O预检。
5. 检查GPU0资源、配置、显存和6小时预算。
6. 生成prelaunch报告、配置hash、代码hash及状态文件。
7. **停止等待用户明确授权。**
8. 获得授权后才运行1000-update单卡Pilot及三个checkpoint的39组评估。
9. 严格遵守所有停止条件，输出完整决策报告。

---

**P25.1真正要验证的不是训练loss能否下降，而是网络能否学到与OU逆向过程一致的残差信息，并在真实PAM上改善未观测微血管区域，同时不通过无依据的细节生成来换取表面锐度。**
