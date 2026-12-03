# P25.1 正式 Pilot 最终决策报告

结论：**NO-GO / Learned 尺度停止**。已完成 100/1000 次成功更新；第100步首个冻结monitor触发全局停止。300/1000节点没有执行，不能记作已完成。

启动与停止：2026-11-18 23:41:23 首次正式启动；2026-11-19 00:01:17 从本次Pilot自身的100步完整状态恢复；00:03:02触发Learned停止，00:03:03进程退出。GPU预算累计计费 215.637851 秒（0.059899 GPU小时），含失败尝试，低于6小时；停止后仅做CPU读取和指标计算。

## 直接证据

固定样本 `s062651cae759_new000.png`，来源组 `s062651cae759`；完整1600次网络调用、1599次随机噪声调用，最终状态仍为有限值。

|末态残差尺度|实测值|停止阈值|
|---|---:|---:|
|全patch总体std|15.3669842844|>10|
|同样本目标残差std|0.0151539560959|作为ratio分母|
|预测std / 目标std|1014.05759573|>100|

该单张未观测区域Raw MAE=12.0745991925，匹配B0（冻结B12k）MAE=0.00885182197198，单样本delta=12.0657473705。这些数字是**被拒绝样本的停止诊断**，不是已通过评估，也不是39组均值。

## 预定节点与对照完整性

|节点|Learned|Zero|39组配对完成数|
|---|---|---|---|
|100|首个样本SCALE_BLOCKED；拒绝|全局停止后未运行|0/39|
|300|未训练到该节点|未运行|0/39|
|1000|未训练到该节点|未运行|0/39|

Zero已获准的尺度异常记录规则保持有效，但本次由Learned触发全局停止，所以没有继续采样Zero。不存在可用的Learned/Zero配对结论。Oracle按冻结约定SKIPPED，没有创造公式。Forward专用诊断因全局停止未运行，训练epsilon loss不能替代逆向恢复结果。

## 细节保真指标（仅一个拒绝样本，CPU读取原始保存输出）

下表使用冻结P21/P23 features/summarize_features，未改阈值、区域或公式；全指标、Raw/DC和四个区域详见CSV。

|未观测区域指标|匹配B0 Raw|Learned Raw（拒绝）|
|---|---:|---:|
|MAE|0.008851821971984464|12.074599192458333|
|HP1_MAE|0.004435183367223213|10.841183124928545|
|HP2_MAE|0.0068528721125158416|11.77368558815114|
|Gradient_MAE|0.004235514915674798|4.773795052901142|
|direction_cosine|0.9928197204427095|0.011571335567853815|
|direction_coverage|1.0|1.0|
|HP1_energy_ratio|0.6581698522834262|1638245.0262882425|
|out_of_range_fraction|0.02333984375|0.972900390625|

DC是冻结的观测点替换，未观测区域与Raw逐位相同；它不能解决该区域的尺度爆炸。没有对预测做clamp、alpha缩放、逐图归一化、锐化或其他修饰。指标内部的余弦数值保护沿用原实现，不改变预测数组。

strong_GT_gradient_unobserved与low_GT_support采用既有GT梯度/低强度定义。后者只是图像支持度代理，不能等同于解剖学“无血管”标签，不能将错误像素统计直接称为假血管数量。

## 对核心科学问题的回答

在本次冻结配置、已到达的100步节点和首个固定样本上，ResidualPrior的逆向输出未满足最基本的残差尺度约束，且Raw误差明显增大。因此，本次Pilot没有提供“恢复真实微血管同时避免虚构细节”的支持证据，当前checkpoint不能认定为可信恢复模型。

该结果不证明ResidualPrior在理论上不可行，也不能回答未执行的300/1000步模型是否会改善。由于严格停止，未完成39组配对、更未执行完整936张Validation；也没有血管级人工或组织学真值。仅凭本次停止不能确定是训练不足、参数化、逆向采样分布还是其他机制导致，不能给出已验证的根因。

## 训练、恢复与完整性

训练严格为GPU0单卡、FP32、global batch4、梯度累积1、seed777全新初始化、AdamW lr4e-5及冻结Cosine调度，未加载旧20-update权重，未启用DDP或AMP、未调整预算和超参数。100条成功更新日志连续无重复。

首次100步后的首次monitor因NumPy种子宽度兼容错误退出，实际Learned/Zero网络采样尚未开始。已从本次100步checkpoint恢复模型、优化器、调度器、RNG和采样器，逐项指纹一致；没有重训100步。只对未参与OU/模型噪声的NumPy初始化使用seed mod2^32，Torch/Python原63位种子和采样流保持不变。相关审计和两次原始日志全部保留。

归档期间曾在尚未核对退出状态时补改一个已封存执行文件。修改发生在训练退出后，未影响100步权重；随后依据checkpoint内代码manifest逐字节恢复实际执行版本，原授权SHA与启动记录一致，原版和修订版均已归档。恢复版本独立存放runtime_recovery_v2并重新绑定哈希；不存在未说明的输入数据或配置哈希变化。见execution_version_restoration_audit.json、history及recovery_v2_restore_audit.json。

## Checkpoint SHA256

|文件|成功更新|SHA256|
|---|---:|---|
|checkpoint_step100.pt|100|`82106a5dc0350753474c33da8c3cf4546946076e80322e699d161fe56b06a4d9`|
|checkpoint_last_valid100.pt|100|`810db14ff149426e9b48a3103c17485f6bcc64c936c209553ca4f11f787dbeb7`|

Checkpoint保留在服务器，不在本机复制大权重。两个文件的保存时刻/封装状态不同，文件SHA不同；恢复使用正式checkpoint_step100.pt。

## 后续决策

本次按既定协议结束并保留失败证据，不自动继续训练、不自动修改停止阈值或后处理。若开展下一阶段，应先审查100步逆向尺度轨迹与参数化/训练时间覆盖，再用独立版本和明确假设设计实验；本报告没有执行新的实验配置。

## 交付索引

- p25_1_train_log.csv：完整100步训练日志。
- pilot_stdout.log / pilot_attempt_02_stdout.log：首次与恢复执行原始输出。
- blocked_outputs/step_000100/Learned：未经修饰的拒绝输出与1600步trace。
- post_stop_cpu_audit/blocked_sample_detail_fidelity.csv：拒绝样本细节指标。
- post_stop_cpu_audit/residual_scale_report.json：末态尺度和随机流证据。
- post_stop_cpu_audit/planned_nodes_and_control_status.csv：未完成节点和对照状态。
- post_stop_cpu_audit/training_integrity_and_budget.json：训练完整性与累计预算。
- post_stop_cpu_audit/checkpoint_hashes.csv：权重文件SHA。
- final_submission_manifest.json：完整交付文件哈希清单。
