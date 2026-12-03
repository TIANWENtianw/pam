# P25.1-R：ResidualPrior逆向采样失稳根因审计执行书

**Codex服务器端工作文档｜V1.0｜2026-11-19**

> **本阶段目标：** 基于P25.1正式Pilot已保存的Checkpoint 100、1600步K16轨迹、训练日志、实际执行代码哈希和最终决策报告，定位ResidualPrior逆向采样残差尺度持续放大的原因。先区分“epsilon/score学习能力”“OU参数化与score转换”“逆向SDE离散实现”“终端先验匹配”“训练状态与逆向轨迹分布偏移”等可能因素，再决定是否设计下一轮训练。
>
> **当前结论：P25.1 = NO-GO。** 本阶段是根因审计，不是继续训练，也不是降低停止阈值。
>
> **执行边界：** Codex先完成CPU只读审计、代码/公式核对和已有轨迹重分析。任何新的GPU模型forward、真实PAM数据forward或新的K16采样，都必须先形成审计预检报告并等待用户对P25.1-R诊断阶段单独授权。禁止optimizer.step和继续训练。

## 0. 给Codex的总任务

严格按阶段执行，不得跳步：

1. 完整读取本地P25.1停止证据包及`P25_1_final_decision_report.md`，不要只依据聊天摘要。
2. 封存并核对Checkpoint 100、模型SHA、实际执行代码版本、配置、Train/Validation manifest及原始1600步trace。
3. 只读检查P25.1实际执行的`DeviceSafeClock`、`build_sde`、`ContinuousEpsilonDSM.loss`、`epsilon_objective`、`k16`和训练数据入口，逐项对照P24.1 Route A冻结定义。
4. 对已有trace做CPU统计重建，确认残差放大在哪些区间开始、增长速度如何，以及阈值何时被越过。
5. 建立根因假设矩阵。每个假设必须写明支持证据、反证、尚缺证据和可区分它的最小测试。不得直接宣布根因。
6. 完成CPU只读审计和独立数值参考测试后，输出`P25.1-R_preflight_report.md`并停止。
7. 若需要新的GPU前向Score诊断或Checkpoint 100逆向重放，先列出精确样本、调用次数、输入、随机种子、预算和预期产物，等待用户单独授权。
8. 本阶段任何时候都不继续训练，不生成Checkpoint 300/1000，不改变P25.1权重。

## 1. 本次Pilot已确认的事实

### 1.1 正式训练与恢复完整性

- P25.1于2026-11-18 23:41:23首次启动。
- 首次monitor启动前发生NumPy seed超出32位范围错误；当时Learned/Zero网络采样forward均为0。
- 随后从本次Pilot自己的`checkpoint_step100.pt`恢复；模型、optimizer、scheduler、RNG和sampler指纹一致，前100次更新没有重复训练。
- 仅NumPy初始化seed使用`seed mod 2^32`兼容旧接口；Torch/Python seed和模型/采样随机流保持不变。
- 2026-11-19 00:03:02，Checkpoint 100的首个固定monitor在Learned路径触发尺度停止；00:03:03进程退出。
- 正式训练100次成功更新，未加载旧20-update权重；未启用DDP或AMP。
- 第300和第1000更新节点未训练到，Zero路径未执行，39组配对完成数为0/39。
- Oracle依冻结约定SKIPPED。
- 累计GPU计费215.637851秒，约0.059899 GPU小时；停止不是由6小时预算触发。

### 1.2 训练日志证据

| 训练日志区间 | epsilon MSE均值 |
|---|---:|
| Update 1–10 | 0.986193 |
| Update 11–50 | 0.930377 |
| Update 51–100 | 0.837140 |
| Update 100 | 0.753353 |

Update 100训练batch日志：
- `epsilon_mean = 0.001367`
- `epsilon_std = 0.135724`
- `epsilon_target_std = 0.995609`
- `target_residual_std = 0.034215`
- `x_tau_std = 0.192591`
- `global_gradient_norm = 0.887091`
- `parameter_norm = 331.958235`

全100步日志的epsilon预测std均值约0.076714，范围约0.044732–0.135724；epsilon target std均值约0.999795。

**解释限制：** 这些是训练batch的汇总统计，不是Validation的前向score诊断。epsilon预测std小于epsilon target std本身不能单独证明模型欠拟合；epsilon网络学习的是条件期望，必须在固定Validation GT条件前向扰动状态上与真实epsilon及零预测基线比较。

### 1.3 第一个固定monitor的停止证据

- `sample_id = s062651cae759_new000.png`
- `source_group = s062651cae759`
- `checkpoint = 100`
- K16网络调用：1600
- 随机噪声调用：1599
- 所有保存状态均为有限值，没有NaN/Inf。
- 最终预测残差population std：15.3669842844
- 同一样本目标残差std：0.01515395610
- ratio：1014.05759573
- Raw输出范围：[-74.80125, 84.43871]
- 目标残差范围：[-0.242107, 0.271618]
- Learned Raw未观测MAE：12.07459919
- matching B0未观测MAE：0.008851822

这是一张被停止样本的诊断结果，不是39组均值或完整Validation结论。DC只替换冻结观测位置；未观测区域与Raw逐位相同，不能修复未观测区域尺度爆炸。

### 1.4 逆向轨迹的关键节点

以下数值来自保存的`post_stop_cpu_audit/reverse_chain_scale_trace.csv`：

| 网络评估NFE | tau | residual std | std / target std |
|---:|---:|---:|---:|
| 1 | 5.298317 | 0.198483 | 13.10 |
| 64 | 4.889152 | 0.339834 | 22.43 |
| 160 | 4.273043 | 0.607475 | 40.09 |
| 256 | 3.674836 | 0.992299 | 65.48 |
| 320 | 3.290746 | 1.345414 | 88.78 |
| 400 | 2.831819 | 1.927550 | 127.20 |
| 640 | 1.637225 | 4.875793 | 321.75 |
| 800 | 1.022764 | 7.844887 | 517.68 |
| 960 | 0.566058 | 11.095467 | 732.18 |
| 1280 | 0.088247 | 15.329441 | 1011.58 |
| 1440 | 0.014989 | 15.663974 | 1033.66 |
| 1600 | 0.000011 | 15.366984 | 1014.06 |

轨迹显示残差尺度在整个逆向过程逐渐扩大，而非只在最后一个子步突然出现。ratio约在NFE 400附近超过100，std约在NFE 960附近超过10；本次冻结配置把尺度停止判定放在最终采样残差，intermediate std仅作诊断记录。不得擅自改变该历史规则或重写历史结果。

### 1.5 资产和代码来源完整性

必须核对以下记录：
- `execution_version_restoration_audit.json`
- `execution_recovery_v2.json`
- `recovery_v2_restore_audit.json`
- `checkpoint_hash_manifest.json`
- `post_stop_cpu_audit/checkpoint_hashes.csv`
- `p25_1_code_hash_manifest.json`
- `p25_1_config_frozen.json`
- `p25_1_data_hash_manifest.json`
- `final_submission_manifest.json`

已知正式Checkpoint SHA：
- `checkpoint_step100.pt`：`82106a5dc0350753474c33da8c3cf4546946076e80322e699d161fe56b06a4d9`
- `checkpoint_last_valid100.pt`：`810db14ff149426e9b48a3103c17485f6bcc64c936c209553ca4f11f787dbeb7`

报告记录了一次训练退出后、归档前的执行文件修改事件；随后根据Checkpoint内代码manifest恢复了实际执行版本，原授权SHA与启动记录一致，权重未被该修改改变。Codex必须以恢复审计和Checkpoint代码manifest确认“实际执行版本”，不得仅凭当前磁盘目录中同名文件推断。

## 2. 根因审计需要回答的核心问题

本次审计只回答以下问题，不预设任何一个是假设中的真实根因：

1. 网络在真实OU前向扰动状态上，是否学到了有用的条件epsilon/score？
2. `epsilon_hat -> score`转换、`b(tau)`和时间坐标是否与P24.1冻结数学定义逐项一致？
3. K16每个子步的时间间隔、漂移项、扩散项和噪声尺度是否与冻结逆向SDE一致？
4. 初始先验`randn * clock.s`是否与OU终端分布相匹配？
5. 训练时间分布与逆向采样时间分布是否覆盖一致，尤其是小tau区间？
6. 训练状态与逆向链状态是否出现明显分布偏移，网络是否在逆向链进入训练未覆盖区域后持续放大误差？
7. 上述因素是否同时存在？

## 3. 第一阶段：CPU只读审计（立即执行，不需要GPU）

### 3.1 证据封存和SHA核验

1. 对整个停止证据包建立只读清单。
2. 验证Checkpoint 100、模型core、config、code manifest、data manifest、Route A协议、monitor manifest和原始trace的SHA。
3. 确认`checkpoint_step100.pt`与`checkpoint_last_valid100.pt`的用途和保存时刻差异；不得互相改名或覆盖。
4. 复核100条训练日志更新连续且无重复。
5. 复核39组monitor只执行了第一个样本Learned；其余样本、Zero、300/1000节点均未执行。
6. 输出证据缺失列表。任何关键SHA不匹配即标记`BLOCKED`，不得继续解释数值根因。

### 3.2 锁定实际执行代码版本

从Checkpoint代码manifest和恢复审计中定位并读取实际运行版本，至少包括：

- `route_a_integration.py`中的`DeviceSafeClock`；
- `pam_common.py`中的`build_sde`及SDE系数定义；
- P24.1的`aligned_epsilon_dsm.py`或实际冻结的`ContinuousEpsilonDSM.loss`；
- P25.1实际执行的`p251_common.py`；
- P25.1实际执行的`p251_model_data.py`；
- P25.1实际执行的`train_p25_1_eps_dsm.py`；
- P25.1实际执行的`p251_evaluate.py`；
- P25.1数据读取、collate、OU perturb和epsilon objective实现。

对每个函数记录：来源路径、SHA、输入shape/dtype/device、输出shape/dtype/device、数学公式、调用位置。不要把`runtime`、`runtime_recovery_v2`、历史尝试目录中的同名文件混用。

### 3.3 建立Route A公式对照表

逐项从P24.1冻结文件和实际运行代码提取，不得凭记忆补公式：

| 环节 | 必须核对的定义 |
|---|---|
| OU前向扰动 | `x_tau = a(tau) * residual + b(tau) * epsilon`的实际冻结系数与单位 |
| 时间时钟 | `tau_nodes`、`theta`、`H`、`original_dt`和model time映射 |
| epsilon到score | `score = -epsilon_hat / b(tau)`的符号、b定义、broadcast和dtype |
| 逆向漂移 | 实际`reverse_step`中的drift系数、符号、时间方向和dt |
| 随机扩散 | diffusion系数、噪声标准差、是否包含sqrt(dt)及随机项调用位置 |
| 终端先验 | `clock.s`的定义、初始分布及与OU终端边缘分布的关系 |
| K16时间网格 | 100个物理区间×16子步的tau位置、端点、步长和索引 |
| 末端处理 | tau接近0时的数值处理；最后一个子步关闭随机项的准确实现 |
| 输出组合 | `raw = B0 + residual`及DC观测位置替换逻辑 |

必须同时提供“冻结数学表达式”和“代码实际表达式”，逐项标注一致/不一致/证据不足。不得在本阶段直接修改代码。

### 3.4 终端先验匹配审计

检查K16初始状态的实际实现：

```python
x = torch.randn_like(B0) * clock.s
```

必须从冻结OU定义推导终端时刻的均值和方差，并检查：
- `clock.s`是否等于冻结定义的终端标准差；
- 终端信号系数`a(H)`是否足够接近冻结方案假设的终端先验；
- 初始噪声是否与训练前向扰动的终端边缘分布匹配；
- 训练与采样是否对残差使用完全一致的identity尺度；
- `B0`、`LQ4`、`M4`的实际数值范围、mask语义和通道顺序是否一致。

若终端先验不匹配，记录具体差值及来源，不得自行更换先验或缩放初始噪声。

### 3.5 时间网格和K16索引审计

逐步核对实际采样代码中的：

```python
h = theta[t] * original_dt / 16
tau = tau_nodes[t-1] + h * j
reverse_step(x, score, t, 16, "sde", final)
```

检查：
- 计算`tau`使用的`theta[t]`是否与`tau_nodes[t]-tau_nodes[t-1]`对应；
- `j=16...1`是否与`reverse_step`内部子步时间一致；
- `tau`是否严格沿逆向方向递减且始终为正；
- 每个网络输入的`model_time`是否等于冻结映射；
- `reverse_step`实际使用的dt是否等于本子步应使用的dt；
- 100×16是否存在重复、遗漏、错位或off-by-one；
- 1599次随机项与末端关闭随机项是否严格一致。

输出1600行逐子步对照CSV；只读重算，不执行模型forward。

### 3.6 训练时间覆盖审计

利用`p25_1_train_log.csv`及冻结时间采样实现，统计：
- 400个训练样本时间（100 updates × batch4）的实际覆盖；
- tau和modeltime的直方/分位统计；
- 按低、中、高tau分区的样本数；
- 逆向K16的1600个tau点在训练时间覆盖中的位置；
- 尤其检查小tau端的训练样本覆盖和`1/b(tau)`放大程度。

不能只看tau最小值和最大值；要看各时间区间的覆盖密度。不要生成图像，优先交付CSV/JSON/Markdown数值统计。

### 3.7 独立CPU数值参考

在CPU float64上，根据P24.1冻结公式独立实现最小标量/小张量参考，不依赖`DeviceSafeClock.reverse_step`本身作为唯一真值。

至少测试：
1. OU前向扰动的理论均值/方差与大量合成样本统计是否一致。
2. 对已知`x_tau = a*r + b*epsilon`，`-epsilon/b`是否与条件Gaussian score解析式一致。
3. epsilon到score转换的符号、b(tau)定义和广播是否一致。
4. 单步逆向drift和stochastic term是否与冻结公式一致。
5. K16的时间步长和噪声方差是否随dt正确变化。
6. 一个可解析Gaussian参考例子中，使用解析score的逆向过程是否按预期收敛。

测试应输出公式、输入、数值误差、容差和PASS/FAIL。若P24.1冻结数学本身未给出某个量的唯一约定，标记`UNSPECIFIED`并停止，不得自行选公式。

## 4. 第二阶段：Checkpoint 100前向Score诊断（需单独授权）

**此阶段涉及GPU模型forward和Validation GT派生的诊断输入。CPU审计完成前不得执行。**

目的：区分“网络没有学到有用epsilon/score”与“前向score估计可用、但逆向链失稳”。

### 4.1 数据与模型约束

- 使用P25.0冻结的39组Validation monitor，不重新抽样。
- 使用原Checkpoint 100正式权重，核对SHA及模型core SHA。
- 不更新权重、不创建optimizer、不执行backward/optimizer.step。
- 输入顺序保持`[x_tau, LQ4, M4, B0]`。
- 残差目标只用于独立构造OU前向扰动和事后评分；不得作为模型额外输入。
- 明确标记`GT_CONDITIONED_FORWARD_DIAGNOSTIC`，不得将结果描述为可部署恢复性能。

### 4.2 时间点和随机重复

建议在冻结tau网格上选取5个时间分位点：10%、30%、50%、70%、90%。Codex必须从真实`tau_nodes`中选择最近的合法正tau节点，并在运行前输出精确tau、modeltime和节点索引，等待用户确认。

每个monitor、每个时间点使用4个独立且可复现的Gaussian epsilon重复。所有seed、样本ID、tau、噪声流SHA必须记录。不得使用tau=0。

### 4.3 指标

对全patch和未观测区域分别报告：
- epsilon MSE；
- 零预测基线MSE，即`mean(epsilon^2)`；
- epsilon Pearson、cosine；
- epsilon预测std/真实epsilon std；
- predicted score与解析条件score的MAE、Pearson、cosine和L2范数比；
- `b(tau)`及`1/b(tau)`；
- 不同tau分位区间的组均值、组中位数、离散程度。

解释时必须注意：epsilon预测是条件期望，预测std小于Gaussian target std并不自动等于欠拟合。应看相对于零预测基线的误差改善、相关性和score范数比，并按时间分层。

## 5. 第三阶段：单样本K16分项重放（需单独授权）

**此阶段涉及Checkpoint 100对真实PAM固定样本的GPU逆向采样。只允许一个样本，不允许扩展到39组或936张。**

固定样本：
` s062651cae759_new000.png `

### 5.1 重放前提

- CPU审计已确认实际代码版本和公式没有未解释差异。
- 用户单独批准该重放。
- 使用原Checkpoint 100、原validation seed和原sample seed。
- 初始状态SHA必须与原trace中的`6dea13a6...`一致。
- 代码、模型、输入文件和配置SHA必须与原执行证据匹配。
- 若无法重现初始状态或原始轨迹，立即停止，不得改seed“追结果”。

### 5.2 必须记录的逐步分项

在不改变原始数学运算顺序和数值结果的前提下，为每个K16子步记录：

- interval、substep、tau、modeltime、dt；
- `x_before`的std、min、max、L2 norm；
- `epsilon_hat`的std、min、max、L2 norm；
- `b(tau)`、`1/b(tau)`；
- `score`的std、min、max、L2 norm；
- reverse drift系数及drift增量的std/L2 norm；
- stochastic diffusion系数、随机噪声std及扩散增量std/L2 norm；
- `delta_x`的std/L2 norm；
- `x_after`的std、min、max、L2 norm；
- 每一步finite状态。

drift与stochastic项的分解必须直接从实际冻结`reverse_step`源码中提取。不得根据通用SDE模板猜测公式。

### 5.3 同初态Zero对照

在相同样本、相同初始状态和相同随机流下，允许单独执行Zero-score控制路径，作为诊断对照：
- Zero尺度超过10/100时记录异常，不触发Learned的尺度停止逻辑；
- Zero任意NaN/Inf仍立即停止整个诊断进程；
- 只运行这一张固定样本；
- 不生成39组Learned/Zero性能统计；
- 不将Zero解释成可部署模型。

### 5.4 重放一致性

- 记录重放最终residual std与原值15.3669842844的差异。
- 记录重放Raw与原始保存Raw数组的最大绝对差、MAE差、SHA（若可逐位一致）。
- 若instrumented replay与原始`reverse_step`输出不一致，先在合成输入上验证instrumentation；不得继续解释drift/noise归因。

## 6. 根因假设矩阵

Codex必须逐项填充以下矩阵，不能只写“可能是训练不足”。

| 假设 | 需要的支持证据 | 关键反证/区分测试 |
|---|---|---|
| H1：epsilon/score学习不足 | Validation GT条件前向epsilon MSE不优于零预测基线，score相关性/范数比差 | 分tau的forward score诊断 |
| H2：epsilon-to-score转换或`b(tau)`不一致 | 转换符号、b定义、时间单位或broadcast与P24.1公式不一致 | CPU解析Gaussian score对照、逐行源码公式核对 |
| H3：reverse drift或随机扩散实现错误 | dt、drift、diffusion、噪声方差或子步索引与冻结公式不一致 | 独立CPU float64参考、instrumented step对照 |
| H4：终端先验不匹配 | `clock.s`与OU终端边缘标准差/均值假设不一致 | 从冻结OU公式推导并核对初始分布 |
| H5：训练/逆向状态分布偏移 | 前向扰动状态score诊断尚可，但逆向链输入逐渐偏离训练扰动状态 | 对比训练扰动状态与reverse-chain每个tau的输入统计/分位数 |
| H6：小tau误差放大 | epsilon误差随tau变化，且score误差按`1/b(tau)`明显增大 | 分tau报告epsilon误差、score误差和`1/b(tau)` |
| H7：数据/尺度或通道语义不一致 | residual、B0、LQ4、M4的数值范围、归一化或mask语义在训练/采样不同 | 冻结样本逐元素数据契约核对 |

多个假设可以同时成立。根因判定必须引用可复核的数值或源码行，不得凭单一指标作结论。

## 7. 停止条件与禁止事项

### 7.1 停止条件

- 任一输入、Checkpoint、代码或配置SHA不匹配：立即`BLOCKED`。
- 无法找到实际执行版本或P24.1唯一冻结公式：标记`UNRESOLVED`并停止。
- 任意新诊断forward出现NaN/Inf：立即停止GPU诊断并保留现场。
- 初始状态、随机流或重放无法复现：停止分项归因。
- GPU资源冲突、OOM或预算到限：停止，不抢占、不自动降Batch。
- 任何阶段都不得绕过原有Learned尺度停止规则。

### 7.2 明确禁止

- 不执行optimizer.step，不继续训练到300或1000。
- 不加载其他Checkpoint替代Checkpoint 100。
- 不修改P25.1历史代码、P24.1数学定义或历史trace。
- 不修改std=10、ratio=100阈值。
- 不使用clamp、alpha缩放、逐图归一化、锐化或其他后处理。
- 不改变K16步数、时间网格、噪声调用次数或终端先验来“让结果通过”。
- 不运行完整39组K16恢复或936张验证。
- 不把GT条件前向诊断称为真实恢复结果。
- 不把低GT支持区域直接称为解剖学无血管区域；当前没有血管级人工/组织学真值。
- 不删除、移动或覆盖P22/P23/P24/P25.0/P25.1任何历史资产。

## 8. 必须交付的文件

### CPU只读阶段（当前允许执行）

1. `P25_1R_preflight_report.md`
2. `P25_1R_evidence_hash_audit.json`
3. `P25_1R_actual_runtime_version_map.json`
4. `P25_1R_RouteA_equation_to_code_audit.md`
5. `P25_1R_tau_grid_audit.csv`
6. `P25_1R_training_time_coverage.csv`
7. `P25_1R_terminal_prior_match.json`
8. `P25_1R_cpu_gaussian_reference_tests.json`
9. `P25_1R_trace_reanalysis.csv`
10. `P25_1R_root_cause_hypothesis_matrix.csv`
11. `P25_1R_status.json`

### 需要用户单独授权后才可交付

12. `P25_1R_forward_score_diagnostics.csv`
13. `P25_1R_reverse_step_decomposition.csv`
14. `P25_1R_single_sample_learned_replay.json`
15. `P25_1R_single_sample_zero_control.json`
16. `P25_1R_replay_reproducibility.json`
17. `P25_1R_decision_report.md`

所有表格优先使用CSV，汇总和配置使用JSON/Markdown。不要生成图片集、PDF或绘图脚本；如确实需要图，另行提出。

`P25_1R_status.json`至少包含：

```json
{
  "status": "CPU_AUDIT_PENDING | CPU_AUDIT_COMPLETE | WAITING_FOR_GPU_DIAGNOSTIC_APPROVAL | RUNNING_DIAGNOSTIC | COMPLETED | BLOCKED",
  "source_p25_1_status": "NO_GO_LEARNED_SCALE_BLOCKED",
  "checkpoint_step": 100,
  "checkpoint_sha256_verified": false,
  "actual_runtime_version_verified": false,
  "route_a_equation_audit": "PENDING",
  "cpu_reference_tests": "PENDING",
  "new_gpu_forward_executed": false,
  "new_real_pam_reverse_sampling_executed": false,
  "optimizer_updates": 0,
  "training_resumed": false,
  "waiting_for_user_approval": true
}
```

状态字段必须按实际情况填写，不得预先把尚未检查的字段设为true或PASS。

## 9. Codex最终执行指令

1. 先读取P25.1最终决策报告和整个停止证据包。
2. 核对所有SHA，确认实际执行代码版本。
3. 只读审查P24.1 Route A公式与实际运行代码，建立公式—代码映射。
4. 只用CPU重建1600步trace、tau网格、训练时间覆盖和终端先验统计。
5. 完成独立CPU float64 Gaussian/OU参考测试。
6. 建立根因假设矩阵，区分已有证据、待验证假设和未定义事项。
7. 输出CPU审计报告、CSV/JSON和状态文件。
8. **停止，等待用户单独批准任何新的GPU模型forward或真实PAM K16重放。**
9. 未经新授权，绝不继续训练或启动新的恢复实验。

---

**本阶段最重要的判定原则：先证明网络学到的score是否正确，再证明逆向SDE是否按冻结公式实现，最后才讨论训练步数或网络结构。训练loss下降不等于score正确，图像变锐不等于微血管恢复。**
