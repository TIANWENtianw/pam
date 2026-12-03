# P25.1-R2：Checkpoint 100 epsilon 输出幅度与模型学习能力审计执行书

**Codex服务器端执行文档｜V1.0｜2026-11-19**

> **本阶段目标：** 在不新增模型前向、不训练、不执行逆向采样的前提下，基于P25.1 Checkpoint 100、P25.1训练日志和P25.1-R Stage2已保存的780次条件前向诊断数值证据，审计epsilon预测幅度压缩、输出层参数、训练动态、输入条件使用路径及尺度契约，判断当前证据更支持哪类问题。
>
> **当前状态：P25.1 = NO-GO；P25.1-R Stage2 = STAGE2_COMPLETE；P25.1-R2 = 尚未执行。**
>
> **执行边界：CPU只读审计。禁止任何设备上的新模型forward、backward、optimizer.step、训练续跑、K16采样或Checkpoint修改。完成后输出报告并停止，等待用户审批下一步实验。**

---

## 0. 给Codex的总任务

请按以下顺序执行，不得跳步：

1. 读取本执行书、`P25.1启动前报告`、P25.1最终决策报告、P25.1-R CPU审计报告、P25.1-R Stage2报告及Stage2证据包。
2. 核对Checkpoint 100、Stage2配置、Stage2代码manifest、Stage2结果CSV/JSON、call ledger、训练日志和所有可用原始NPZ数组的哈希。
3. 对Stage2已保存的780次结果进行独立CPU数值复核；不得调用网络重新生成预测。
4. 审计epsilon预测的均值、标准差、幅度比、回归标定斜率/截距、Pearson、Cosine及误差分解。
5. 检查ResidualPrior实际输出头、输出路径、归一化/激活/缩放、残差连接和Checkpoint参数统计。
6. 读取P25.1前100次训练日志及Checkpoint内可用optimizer状态，判断训练loss下降是否伴随epsilon输出幅度变化；缺少证据的字段明确标记缺失。
7. 静态追踪四通道输入和时间条件从数据入口到模型输出的代码路径，核对训练与Stage2诊断的一致性。
8. 建立根因证据矩阵，区分“已有证据支持”“尚待验证”“当前无法判断”。
9. 输出`P25.1-R2_decision_report.md`及CSV/JSON证据。
10. **立即停止，等待用户批准。不得自动进入Stage3、K16重放或新训练。**

本阶段不负责提出并实施修复，不得在审计过程中顺手修改模型、loss、数据、采样器或历史文件。

## 1. 本阶段使用的冻结来源与路径

### 1.1 P25.1 Checkpoint

```text
/data1/tw/xishu/PAM_Training/experiments/P25_1_residualprior_eps_dsm_pilot_20261118/checkpoints/checkpoint_step100.pt
```

冻结SHA-256：

```text
82106a5dc0350753474c33da8c3cf4546946076e80322e699d161fe56b06a4d9
```

模型core SHA-256：

```text
30a35518bee029f284622184a8970437a070e77fbdcc39f7e06992fe5035df36
```

参数量：76,606,081；参数dtype：FP32。

### 1.2 Stage2证据目录

```text
/data1/tw/xishu/PAM_Training/experiments/P25_1R_reverse_instability_audit_20261119/stage2_forward_only_20261119
```

重点核对：
- `stage2_config_frozen.json`
- `stage2_code_manifest.json`
- `P25_1R_stage2_result_summary.json`
- `P25_1R_forward_score_diagnostics.csv`
- `forward_by_tau_source_group_summary.csv`
- `forward_groupwise_mean4noise.csv`
- `forward_call_ledger.csv`
- `P25_1R_status.json`
- `model_initialization_and_load_audit.json`
- `source_preservation_and_CPU_recheck.json`
- `diagnostic_arrays/call_XXXX.npz`（780个调用的原始数值数组，按服务器实际保存情况核验）

**重要：** 用户上传的Stage2 ZIP包含CSV、JSON、代码和哈希账本，但没有复制大型`diagnostic_arrays/*.npz`。Stage2报告说明原始NPZ数组保留在服务器。Codex必须在上述服务器目录核查原数组是否存在，并用call ledger中的数组SHA/container SHA验证。若服务器端原数组不可访问，不得从CSV伪造或反推原始数组；应标记`RAW_ARRAYS_UNAVAILABLE`，只完成基于CSV/JSON的审计。

### 1.3 Stage2冻结执行配置

- 诊断范围：`GT_CONDITIONED_FORWARD_DIAGNOSTIC_STAGE2_ONLY`
- GPU0、FP32、batch=1；这些是已经完成的历史执行配置，不代表本阶段可使用GPU。
- 计划及实际模型forward：780/780。
- 来源组：39。
- 时间点：5。
- 每个来源组/时间点独立噪声重复：4。
- 统计聚合：先在来源组内对4次噪声求平均，再对39个来源组等权汇总。
- 780次调用不等于780个独立来源组。
- Checkpoint100权重未改变；没有optimizer、backward或训练更新。
- Stage3和训练均未授权。

## 2. Stage2已确认结果：本次审计的起点

以下数值来自Stage2冻结结果。主分析区域为未观测区域，统计单位为39个来源组等权平均；不是把780次噪声调用当作独立样本。

### 2.1 五个时间节点的epsilon诊断

| tau | a(tau) | b(tau) | Learned epsilon MSE | Zero epsilon MSE | 相对Zero改善 | Pearson | 预测/目标std比 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.526650 | 0.590580 | 0.158231 | 0.795232 | 0.999977 | 20.48% | 0.935058 | 0.116791 |
| 1.564545 | 0.209183 | 0.191740 | 0.756765 | 0.999599 | 24.29% | 0.948615 | 0.138099 |
| 2.650343 | 0.070627 | 0.195589 | 0.752824 | 1.000157 | 24.69% | 0.949943 | 0.140564 |
| 3.668711 | 0.025509 | 0.196015 | 0.752161 | 0.999833 | 24.77% | 0.950090 | 0.140797 |
| 4.779183 | 0.008403 | 0.196072 | 0.752218 | 1.000089 | 24.78% | 0.950105 | 0.140877 |

已知事实：
- 五个时间点的epsilon MSE均优于零epsilon预测。
- 五个时间点的Pearson约为0.935–0.950。
- 预测epsilon标准差仅为目标Gaussian epsilon标准差的约11.7%–14.1%。
- 这说明存在噪声相关学习信号，但不能证明模型已经学到足以支撑可信残差恢复的条件Score。

### 2.2 零残差输入基线

Stage2另计算了不使用网络权重、假设目标残差为零的输入参照：

\[
\hat\epsilon_{\mathrm{zero\ residual}}=\frac{x_\tau}{b(\tau)}
\]

其定义是：仅使用已有`x_tau`和冻结`b(tau)`，忽略LQ4、M4、B0条件，假设残差为零。它不是PAM Oracle，也不是可部署恢复模型。

| tau | 网络epsilon MSE | 零残差输入基线MSE | 网络/基线MSE比 |
|---:|---:|---:|---:|
| 0.526650 | 0.795232 | 0.0200541 | 39.65 |
| 1.564545 | 0.756765 | 0.00171339 | 441.68 |
| 2.650343 | 0.752824 | 0.000187709 | 4,010.60 |
| 3.668711 | 0.752161 | 0.0000243810 | 30,850.25 |
| 4.779183 | 0.752218 | 0.00000264397 | 284,503.15 |

39个来源组中：
- Learned epsilon MSE优于零epsilon预测：39/39；
- Learned epsilon MSE优于零残差输入基线：0/39；
- 代数残差估计MSE优于恒零残差：0/39。

随着`a(tau)`减小，`x_tau/b(tau)`越来越接近epsilon，这是OU前向表达式的直接结果。该基线在大tau处变得极强，不应被称为Oracle，也不能单独据此断言网络结构错误。

### 2.3 代数残差评分

Stage2只为评分而计算：

\[
\hat r_{\mathrm{alg}}=
\frac{x_\tau-b(\tau)\hat\epsilon}{a(\tau)}
\]

该值只用于与冻结目标残差`GT/255-B0`比较；没有生成恢复图像，没有进入逆向采样，也不是一个部署输出。

未观测区域结果：

| tau | 代数残差MSE | 恒零残差MSE | MSE比值 | 残差Pearson | 优于恒零来源组 |
|---:|---:|---:|---:|---:|---:|
| 0.526650 | 0.057085 | 0.00143956 | 39.65 | 0.127894 | 0/39 |
| 1.564545 | 0.635822 | 0.00143956 | 441.68 | 0.036527 | 0/39 |
| 2.650343 | 5.773514 | 0.00143956 | 4,010.60 | 0.011718 | 0/39 |
| 3.668711 | 44.410934 | 0.00143956 | 30,850.25 | 0.003287 | 0/39 |
| 4.779183 | 409.560597 | 0.00143956 | 284,503.15 | 0.000324 | 0/39 |

注意：
- 代数残差误差与epsilon误差通过OU恒等式相关，不是两份完全独立的证据。
- `1/a(tau)`会放大epsilon预测误差；大tau处的代数残差误差急剧增加，必须结合`a(tau)`解释。
- 不得把该代数结果称为K16恢复结果、真实恢复图或PAM Oracle。

## 3. 第一项任务：证据完整性与独立数值复核

### 3.1 文件与哈希

逐项核对：
- Checkpoint100 SHA和model core SHA；
- Stage2 config/code manifest SHA；
- Stage2 CSV/JSON和call ledger；
- 780个call对应的五个数组SHA及NPZ容器SHA；
- 训练日志、Checkpoint内optimizer状态和训练配置；
- P25.1冻结Train manifest、Route A协议和数据哈希。

不得覆盖或重写任何来源文件。输出一份只读审计清单，列明路径、大小、SHA、核验结果。

### 3.2 780次结果独立复算

若服务器端原始NPZ可用：
1. 按call ledger定位每个调用的`epsilon`、`epsilon_hat`、`x_tau`、`predicted_score`、`conditional_score`数组。
2. 验证数组字节SHA和NPZ容器SHA。
3. 使用独立CPU代码重新计算epsilon MSE、Zero MSE、Pearson、Cosine、std ratio、norm ratio。
4. 重新计算`x_tau/b`输入基线及代数残差评分。
5. 分别对`full_patch`和`unobserved`区域计算。
6. 先对每个source_group的4次噪声重复求平均，再对39组等权汇总。
7. 与原CSV/JSON逐项对照，列出最大绝对误差、相对误差和容差。

若NPZ缺失，只复核CSV/JSON内部聚合一致性，并标记原始数组级独立复算未完成。

## 4. 第二项任务：epsilon输出幅度与标定审计

这是P25.1-R2的核心。

### 4.1 必须计算的统计量

对每个tau、每个来源组、每个区域（full_patch/unobserved）计算：
- `epsilon_hat`均值、标准差、RMS、min、max；
- 真实epsilon均值、标准差、RMS；
- `std_ratio = std(epsilon_hat)/std(epsilon)`；
- `norm_ratio`；
- Pearson、Cosine；
- MSE、MAE；
- 与零epsilon基线的误差差值；
- 与`x_tau/b`零残差输入基线的误差差值。

聚合时保持4次噪声重复先组内平均、39组等权；不得把780次调用当作独立来源组。

### 4.2 线性幅度标定分析

仅作为诊断，拟合：

\[
\hat\epsilon = \beta_0+\beta_1\epsilon+\eta
\]

并报告：
- 截距`beta0`；
- 斜率`beta1`；
- 决定系数`R2`；
- Pearson；
- 预测/目标std比；
- 预测均值与目标均值差；
- 残差项标准差。

同时可拟合无截距版本作为补充，但必须分别标记，不得混淆。

**禁止将拟合出的斜率用于修正Checkpoint输出。** 不得将epsilon_hat乘以逆斜率后送入score或K16。该分析只用于判断模型输出是否存在系统性幅度压缩、偏置或非线性偏差。

### 4.3 时间依赖分析

比较五个tau节点的：
- `a(tau)`、`b(tau)`、`1/b(tau)`；
- epsilon预测幅度；
- 标定斜率；
- epsilon MSE；
- `x_tau/b`基线MSE；
- 代数残差MSE。

判断幅度压缩是：
- 各时间点近似恒定；
- 随tau变化；
- 仅在某些来源组或区域明显；
- 还是受少数样本驱动。

不得用五个节点以外的未测时间区间作结论；尤其不得宣称已覆盖极小tau尾部。

## 5. 第三项任务：ResidualPrior输出头与结构路径审计

### 5.1 先定位真实输出路径

以Checkpoint100对应的实际执行代码版本为准，追踪：
- 网络forward入口；
- 四通道输入的拆分/拼接；
- 时间条件注入位置；
- Encoder/Middle/Decoder路径；
- 最后一个输出卷积/投影层；
- 输出层前后的归一化、激活、乘法系数、残差相加或缩放；
- 最终`epsilon_hat`返回位置。

每个节点记录文件路径、函数名、代码行范围和SHA。

### 5.2 输出头参数统计

只读取Checkpoint参数，不执行forward/backward。对最终输出层及关键末端模块统计：
- weight shape；
- bias shape及数值范围；
- weight mean/std/RMS/L2 norm；
- bias mean/std/min/max；
- 参数dtype；
- 是否存在零初始化、极小初始化、显式缩放或固定乘数；
- optimizer state中对应参数的`exp_avg`、`exp_avg_sq`是否存在及其有限性。

若Checkpoint没有保存可核验的初始权重，不得根据当前权重推断其相对初始化变化量。若不能唯一映射optimizer参数ID与模型参数名，标记`PARAM_STATE_MAPPING_UNRESOLVED`。

### 5.3 结构性缩放检查

重点排查但不预设存在：
- 输出头是否采用零初始化或接近零的初始化；
- 输出是否经过额外乘数/除数；
- 输出前是否存在归一化导致动态范围压缩；
- 最终激活是否限制输出范围；
- 是否存在错误的残差相加或错误通道取值；
- 时间嵌入是否按预期进入输出相关路径；
- 是否有训练入口与Stage2入口不同的输出变换。

不得因为输出std偏小就直接修改输出层初始化或添加scale。只有源码和Checkpoint参数证据才能支持结构性判断。

## 6. 第四项任务：前100次训练动态审计

### 6.1 训练日志定位

在P25.1实验目录内查找原始：
- `p25_1_train_log.csv`或实际等价训练日志；
- checkpoint metadata；
- frozen config；
- scheduler/optimizer state；
- 训练入口和loss实现的实际执行版本。

不得根据旧报告里的少数摘要数字重建不存在的逐步日志。

### 6.2 训练曲线重算

逐更新或逐日志记录分析：
- epsilon MSE；
- epsilon target std；
- epsilon prediction mean/std（若日志实际记录）；
- `x_tau` std；
- residual target std；
- tau分布/范围；
- gradient norm；
- parameter norm；
- learning rate；
- finite状态。

按Update 1–10、11–50、51–100分段汇总，并检查：
- loss下降是否伴随epsilon预测std上升；
- 输出幅度是否在早期快速变化后停滞；
- loss改善主要发生在哪个时间区间（仅当日志有对应信息）；
- 是否存在某些batch或样本驱动平均值变化。

如果训练日志没有保存epsilon预测std或分时间指标，明确标记`NOT_LOGGED`，不能通过重新forward补齐。

### 6.3 Optimizer状态检查

只读检查Checkpoint100内AdamW状态：
- 参数组和学习率；
- state step；
- `exp_avg`、`exp_avg_sq` finite状态；
- 输出头参数对应的一阶/二阶矩统计；
- 输出头参数state是否缺失或异常。

Optimizer moments不是初始权重差分，也不能单独证明训练充分或不足。不要创建optimizer或调用step。

## 7. 第五项任务：训练/诊断输入契约静态审计

只读追踪实际代码，不做新的网络前向。

核对以下内容：
1. 训练网络输入是否严格为`[x_tau, LQ4, M4, B0]`。
2. Stage2诊断是否使用相同通道顺序、dtype、尺度、padding和时间映射。
3. `epsilon_hat`是否始终被解释为dimensionless epsilon。
4. 是否在训练或诊断入口对epsilon输出额外乘除、归一化或裁剪。
5. `x_tau`构造是否严格沿用冻结OU系数`a(tau)`和`b(tau)`。
6. 训练target残差是否为有符号`float32(GT/255-B0)`，没有clamp和逐图归一化。
7. 训练与Stage2是否使用同一模型版本、相同Checkpoint和相同输出语义。
8. mask语义、未观测区域定义和数据边界处理是否一致。

若代码静态检查无法证明某项，写`UNVERIFIED`，不得凭经验填PASS。

Stage2 ZIP未保存LQ4/M4/B0等全部输入张量的逐调用副本时，不得声称已完成逐元素输入重放。可以核对manifest、代码路径和已有hash，但要区分“接口契约核验”与“逐元素张量复现”。

## 8. 根因假设矩阵与判定规则

请对每项填写：支持证据、反证、缺失证据、结论状态、最小后续验证。

| 假设 | 需要核对的证据 | 当前不能直接下的结论 |
|---|---|---|
| H1：训练尚未充分收敛 | 100步loss/输出幅度动态、optimizer状态、训练时间覆盖 | 不能仅凭100步就认定训练不足 |
| H2：输出头/结构性幅度压缩 | 输出层初始化、权重/偏置、输出路径乘数/激活/归一化 | 不能仅凭std ratio小就认定输出头有错 |
| H3：模型学到相关方向但幅度标定不足 | beta1、beta0、Pearson、std ratio、MSE分解 | Pearson高不等于幅度正确 |
| H4：网络没有充分利用x_tau | 代码路径、保存输入与输出统计、基线差距 | 不能仅凭x_tau/b基线强就断言网络没使用x_tau |
| H5：条件通道或时间条件利用不足 | 四通道静态路径、时间嵌入路径、训练/诊断契约 | 无消融forward时不能做因果归因 |
| H6：训练目标/尺度契约问题 | residual/epsilon定义、a/b系数、归一化与输出语义 | 不得擅自更改OU或loss定义 |
| H7：小tau尾部覆盖不足 | 训练tau实际分布与K16尾部覆盖 | Stage2五节点没有覆盖极小tau，不能由此判断尾部表现 |

允许多个假设同时成立。若关键原始证据缺失，结论应为`INSUFFICIENT_EVIDENCE`，不能强行选一个根因。

## 9. 本阶段禁止事项

- 不执行任何新的模型forward（GPU或CPU均禁止）。
- 不执行backward、optimizer.step或训练续跑。
- 不运行K16、reverse SDE、Learned/Zero/Oracle采样。
- 不创建Checkpoint101或任何新权重。
- 不修改Checkpoint100及其SHA。
- 不修改P24.1数学定义、P25.1训练目标、OU系数、时间网格或K16。
- 不通过epsilon输出乘常数、score缩放、alpha调节、clamp、逐图归一化、锐化等方式修复结果。
- 不把`x_tau/b`称为Oracle或部署模型。
- 不把GT条件前向诊断称为真实PAM恢复结果。
- 不把代数残差估计称为恢复图像或逆向采样结果。
- 不把780次噪声调用当作780个独立来源组。
- 不将39组monitor结果扩展为完整936张Validation结论。
- 不生成图像集、PDF或绘图脚本；优先CSV/JSON/Markdown。
- 不删除、移动、覆盖任何P22/P23/P24/P25.0/P25.1/P25.1-R历史资产。

## 10. 必须交付的文件

P25.1-R2独立目录至少交付：

1. `P25_1R2_preflight_report.md`
2. `P25_1R2_evidence_integrity.json`
3. `P25_1R2_npz_metric_recheck.csv`
4. `P25_1R2_epsilon_calibration_by_group.csv`
5. `P25_1R2_epsilon_calibration_by_tau.csv`
6. `P25_1R2_output_head_parameter_audit.json`
7. `P25_1R2_output_path_static_audit.md`
8. `P25_1R2_train_dynamics_audit.csv`
9. `P25_1R2_optimizer_state_audit.json`
10. `P25_1R2_input_condition_static_audit.md`
11. `P25_1R2_scale_contract_audit.json`
12. `P25_1R2_root_cause_matrix.csv`
13. `P25_1R2_status.json`
14. `P25_1R2_decision_report.md`
15. `deliverables_manifest.json`

若原始NPZ、逐步训练日志或optimizer参数映射缺失，相关文件仍需交付，但明确记录缺失原因和未完成范围，不得补造数据。

`P25_1R2_status.json`至少包含：

```json
{
  "status": "PENDING | CPU_AUDIT_RUNNING | CPU_AUDIT_COMPLETE | BLOCKED | INSUFFICIENT_EVIDENCE",
  "source_p251_status": "NO_GO_LEARNED_SCALE_BLOCKED",
  "source_stage2_status": "STAGE2_COMPLETE",
  "checkpoint_step": 100,
  "checkpoint_sha256_verified": false,
  "stage2_csv_json_verified": false,
  "stage2_raw_npz_verified": false,
  "training_log_verified": false,
  "output_head_audit": "PENDING",
  "optimizer_state_audit": "PENDING",
  "input_contract_static_audit": "PENDING",
  "new_model_forward_calls": 0,
  "new_gpu_forward_calls": 0,
  "new_cpu_forward_calls": 0,
  "backward_calls": 0,
  "optimizer_updates": 0,
  "training_resumed": false,
  "stage3_started": false,
  "checkpoint_modified": false,
  "waiting_for_user_approval": true
}
```

所有状态必须按真实执行填写。没有检查的字段不得预先设为true或PASS。

## 11. 最终报告必须回答的问题

1. Stage2原始数组和CSV/JSON是否通过独立CPU复核？
2. epsilon预测的幅度压缩是否在39个来源组中普遍存在？
3. `beta0/beta1`是否显示明显的系统性偏置或斜率压缩？
4. 预测幅度压缩是否随tau变化？
5. 输出头是否存在可由源码和Checkpoint参数直接证明的结构性缩放？
6. 训练loss下降是否伴随输出幅度改善？
7. optimizer state是否完整、有限，输出头参数是否有有效更新痕迹？
8. 训练和Stage2诊断的输入/输出语义是否一致？
9. 当前证据更支持H1–H7中的哪些，哪些仍无法区分？
10. 下一步最小验证应是什么？其是否需要新GPU forward、训练或K16重放？若需要，必须另行提交授权申请。

最终报告不得把“可能训练不足”“可能输出头初始化”等假设写成已确认根因。

---

## 12. Codex最终执行指令

1. 读取本文件及P25.1、P25.1-R、Stage2的完整来源报告。
2. 核验Checkpoint、训练日志、Stage2 CSV/JSON、call ledger和服务器端原始NPZ。
3. 只用CPU和只读方式独立复核已有780次诊断数值。
4. 审计epsilon输出幅度、线性标定、输出头参数和模型静态输出路径。
5. 审计前100步训练动态及Checkpoint内optimizer状态。
6. 静态核对四通道、时间条件、OU扰动、epsilon目标和输出语义。
7. 建立H1–H7根因矩阵，严格区分事实、推断和未知。
8. 输出所有CSV/JSON/Markdown交付物。
9. **停止等待用户审批。不得执行新forward、Stage3、K16重放或任何训练。**

---

**本阶段的核心判定原则：高Pearson只说明预测方向相关，不代表幅度正确；epsilon MSE优于零预测也不代表模型学到了有用残差信息。必须同时检查幅度标定、零残差输入基线、代数残差误差、输出结构和训练动态，才能决定下一步是否值得继续训练或修改模型。**
