# P25.1-R3A：Synthetic OU优化持续性验证执行方案

**Codex服务器端执行文档｜V1.0｜2026-11-19**

> **本阶段唯一研究问题：** P25.1-R3在固定Synthetic OU任务上已经表现出持续学习信号，但Update 100时epsilon幅度仍明显不足。若从R3的Update 100完整恢复模型、AdamW、Scheduler及随机数状态，在数据、网络、损失、学习率和时间节点完全不变的条件下继续训练至累计Update 500，模型能否继续改善，并逐步学到正确的时间相关epsilon幅度映射？
>
> **本阶段定位：** 单变量优化持续性验证。只增加训练更新次数；不改变模型、数据、优化器配置、OU定义、输入条件或评估标准。
>
> **重要授权边界：** 本文档允许先执行CPU只读预检。GPU续训、模型forward、backward和optimizer.step必须在预检通过后由用户另行明确批准。不得把本文件视为GPU续训授权。

---

## 0. 当前研究状态与本阶段位置

| 阶段 | 状态 | 已有结论 |
|---|---|---|
| P25.1 | NO-GO | 真实PAM残差先验Pilot在逆向采样中出现尺度失控 |
| P25.1-R | CPU审计完成 | 未发现已审计的OU公式、K16时间网格及数据契约差异 |
| P25.1-R Stage2 | 完成 | 780次条件前向诊断显示epsilon预测幅度明显不足 |
| P25.1-R2 | CPU审计完成 | 39/39来源组存在幅度压缩；未发现输出头固定缩放或零初始化证据 |
| P25.1-R3 | PARTIAL | R=0合成OU任务100次更新，两个tau节点均有学习信号，但未达到预注册PASS标准 |
| **P25.1-R3A** | **待CPU预检及单独GPU授权** | 从R3 Update100原状态续训至累计Update500，检验单纯增加优化步数是否改善幅度映射 |

R3A是R3合成实验的受控延续，不是P25.1真实PAM实验续训，不是Checkpoint100真实PAM权重修复，也不是PAM恢复能力验证。P25.1原始NO-GO结论保持不变。

## 1. P25.1-R3已确认结果（续训起点）

### 1.1 实验条件

根据R3决策报告：
- 纯合成任务，固定 \(R=0\)；
- GPU0、FP32、Batch=4；
- 全新seed=777初始化；
- 不加载P25.1 Checkpoint100及历史optimizer；
- 训练4个Gaussian场，seed=20261120；
- 独立验证4个Gaussian场，seed=20261121；
- 训练/验证场不混用；每个场在两个tau节点下复用；
- tau节点为正物理索引39和95；对应zero-based正节点列表索引38和94；
- 合成条件：LQ4=0、B0=0，mask为CPU独立构造的phase00 stride4；训练和验证条件一致，不含PAM结构信息；
- 100次成功更新，120次GPU batch forward，100次backward及optimizer更新；
- 总GPU进程耗时117.039960秒；
- 解析恒等式及80份保存预测复算通过；
- R3 Checkpoint仅位于R3命名空间，标记`SYNTHETIC_ONLY_NO_PAM`。

**R3A必须从R3证据包中由manifest唯一定位的Update100训练Checkpoint和对应训练状态恢复。不得猜测文件名或路径。**

### 1.2 Update100独立验证集结果

| 指标 | tau节点39 | tau节点95 |
|---|---:|---:|
| epsilon MSE | 0.773836821 | 0.729831248 |
| Zero预测MSE | 0.997022989 | 0.997022989 |
| Pearson | 0.911014 | 0.924965 |
| beta0 | 0.00121954 | 0.00109011 |
| beta1 | 0.120701 | 0.146543 |
| std ratio | 0.132491 | 0.158431 |
| 节点PASS | 否 | 否 |

训练集与验证集Update100结果接近：

| 集合 | tau节点 | MSE | beta1 | std ratio |
|---|---:|---:|---:|---:|
| Train | 39 | 0.773923233 | 0.122840 | 0.134619 |
| Validation | 39 | 0.773836821 | 0.120701 | 0.132491 |
| Train | 95 | 0.729581356 | 0.148823 | 0.160726 |
| Validation | 95 | 0.729831248 | 0.146543 | 0.158431 |

R3的五个评估点显示验证MSE持续下降、Pearson持续上升，但beta1和std ratio仍远低于预注册目标。R3报告将结果判为PARTIAL，而不是PASS。

### 1.3 R3A需要检验的假设

- **H1：优化步数不足。** 延续相同优化过程后，beta1和std ratio继续提高，验证MSE继续下降。
- **H2：学习信号持续但幅度收敛缓慢。** Pearson已较高，幅度标定仍需更多更新。
- **H3：当前优化配置存在平台期。** 继续训练后指标改善明显减速或停滞。
- **H4：时间条件利用仍不足。** tau39与tau95的标定斜率无法逐渐体现各自不同的输入—目标映射。

R3A只用于观察这些现象，不进行结构消融或因果干预。不得在报告中把某个假设直接写成已证实根因。

## 2. 冻结数学定义与合成任务

沿用R3已经验证的定义，不重新推导、不更换参数：

\[
x_\tau=a(\tau)R+b(\tau)\epsilon
\]

固定：

\[
R=0,\qquad x_\tau=b(\tau)\epsilon
\]

目标：

\[
\epsilon_{\mathrm{target}}=\epsilon
\]

解析参照：

\[
\epsilon_{\mathrm{analytic}}=\frac{x_\tau}{b(\tau)}
\]

解析参照只用于验证合成数据构造及数值正确性，不是PAM Oracle，也不是可部署模型。

R3A必须复用R3冻结的：
- tau节点映射及精确tau/model_time；
- OU系数a(tau)、b(tau)；
- 训练4个Gaussian场及其原始数组；
- 独立验证4个Gaussian场及其原始数组；
- 每个样本对应的x_tau；
- LQ4、M4、B0及mask条件；
- sample/tau调用顺序和Batch组成规则。

**不得重新生成Gaussian场，不得更换seed，不得重新采样mask，不得重新构造不同版本的训练/验证数据。** 若R3保存的数组或manifest不足以无歧义恢复原始数据，标记`BLOCKED`，不得自行重建近似替代数据。

## 3. 唯一允许改变的变量

R3A唯一计划改变的变量是累计成功更新次数：

- R3已完成：Update 1–100；
- R3A新增：最多400次成功更新；
- 目标累计：Update 500；
- 不得超过累计Update 500。

除更新次数外，以下全部冻结：

| 类别 | 冻结要求 |
|---|---|
| 网络 | 与R3完全相同的ResidualPrior结构及源码版本 |
| 初始化 | 不重新初始化；从R3 Update100模型状态恢复 |
| Optimizer | 恢复R3 Update100的AdamW完整状态 |
| Scheduler | 恢复R3 Update100的Scheduler完整状态 |
| RNG | 按R3保存状态恢复Python、NumPy、CPU Torch及CUDA RNG（如实际保存） |
| 数据 | 原4个训练场、原4个验证场及原始数组 |
| tau | 节点39、95 |
| 输入条件 | R3原始LQ4/M4/B0/mask条件 |
| Batch | 4 |
| 精度 | FP32 |
| Loss | 原epsilon MSE |
| 学习率 | 沿用恢复后的Scheduler状态，不重置、不手工指定新LR |
| Optimizer参数 | AdamW betas、weight decay、eps及param groups均按R3状态恢复 |
| 数据顺序 | 尽可能按R3保存的sampler/iterator状态连续恢复；若R3没有保存，必须按R3实际采样规则明确记录续训序列，不能声称完全逐位连续 |
| 训练更新 | 最多新增400次，累计最多500次 |

**禁止只加载模型权重而不恢复Optimizer/Scheduler状态。** 如果任一关键状态缺失、参数组映射不一致或恢复行为无法验证，R3A不得开始GPU续训。

## 4. R3A训练与评估安排

### 4.1 评估检查点

沿用R3相同的训练/验证评估协议，建议在累计更新节点执行：

`100（恢复后基线）、125、150、200、300、400、500`

其中：
- Update100基线优先读取R3已保存的评估结果；
- 如需在R3A进程中重新评估Update100，必须计入GPU时间和forward次数；
- 每个评估节点分别评估Train与Validation；
- 每个集合分别报告tau39和tau95；
- 不得只报告overall平均值；
- 验证集不参与梯度更新；
- 评估时模型处于正确的eval模式，评估后恢复训练模式；
- 评估随机性、噪声数组和样本顺序沿用R3冻结定义。

### 4.2 必须记录的训练动态

每次成功更新至少记录：
- cumulative_update；
- additional_update；
- pre-update train epsilon MSE；
- tau node及sample ID；
- learning rate；
- gradient norm；
- parameter norm；
- epsilon target mean/std；
- epsilon prediction mean/std（若训练路径能直接记录且不改变训练计算）；
- finite状态；
- optimizer step状态；
- wall-clock和累计GPU预算用时。

不得为了补充日志而额外执行未批准的模型forward。若某个量在训练路径中没有自然产生，标记`NOT_LOGGED`，不要另做前向补齐。

### 4.3 固定验证指标

每个评估节点、每个tau、每个样本分别计算：
- epsilon MSE、MAE；
- Zero预测基线MSE；
- Pearson、Cosine；
- beta0、beta1，回归方向固定为：

\[
\hat\epsilon=\beta_0+\beta_1\epsilon_{\mathrm{target}}+\eta
\]

- `std_ratio=std(epsilon_hat)/std(epsilon_target)`；
- 预测/目标RMS比；
- 预测均值与目标均值差；
- 解析基线MSE及max absolute error；
- Train与Validation差异。

聚合结果必须同时保留逐样本数据和按预注册规则计算的汇总值。不能只保留总体平均值。

## 5. 预注册成功标准与结果分级

R3的原始PASS标准在R3A中保持不变，不得根据R3结果或R3A中途表现放宽。

### 5.1 PASS：Synthetic OU拟合通过

在累计Update500的独立验证集上，tau39和tau95必须分别满足：

- epsilon MSE ≤ 0.25；
- Pearson ≥ 0.90；
- beta1处于[0.80, 1.20]；
- abs(beta0) ≤ 0.05；
- std_ratio处于[0.80, 1.20]；
- 所有关键值finite；
- epsilon MSE优于Zero预测基线；
- 解析基线继续满足R3冻结的FP32容差；
- Train/Validation结果没有明显失控分离。

PASS只说明当前模型和优化配置在这组固定Synthetic OU任务上达到预注册拟合标准，不代表真实PAM Score有效，也不代表微血管结构恢复可信。

### 5.2 PARTIAL：仍有学习但未通过

符合以下任一情况：
- 验证MSE继续下降，但beta1/std ratio仍低于0.80；
- Pearson保持较高，但幅度标定未通过；
- 一个tau节点通过，另一个未通过；
- 训练集通过而验证集未通过；
- 指标持续改善但到Update500仍未达到全部标准。

PARTIAL不能作为启动真实PAM续训或K16的充分依据。

### 5.3 PLATEAU：出现平台期

只有在报告明确展示连续评估节点的MSE、beta1和std ratio变化后，才可描述平台期。建议将“连续三个评估区间内，验证MSE相对改善均小于1%，且beta1绝对变化均小于0.01、std ratio绝对变化均小于0.01”作为本次操作性平台期标记。

该标记仅描述当前观测区间，不代表数学收敛，也不自动触发结构修改。

### 5.4 FAIL / INCOMPLETE / BLOCKED

- **FAIL：** 出现NaN/Inf、训练数值发散，或关键数据/状态完整性被破坏。
- **INCOMPLETE：** 达到600秒GPU预算但未完成累计500次更新或最终评估。
- **BLOCKED：** Checkpoint/Optimizer/Scheduler/RNG/数据/代码无法按R3证据无歧义恢复。
- 如果只因预算到限而未完成，不得标记为FAIL。

## 6. GPU预算与停止条件

建议GPU0单卡、FP32、Batch=4，新增更新最多400次，总GPU进程预算不超过600秒。

GPU预算从GPU进程启动开始计时，包含：
- 模型和状态恢复；
- 数据读取；
- 训练forward/backward/optimizer.step；
- 固定评估；
- Checkpoint保存。

不得只统计纯训练时间而忽略初始化、评估和保存。

立即停止并保留现场的情况：
1. 任意loss、输出、梯度或参数出现NaN/Inf；
2. CUDA OOM；
3. GPU0资源与预检条件不符或被其他任务干扰；
4. Checkpoint、Optimizer、Scheduler、RNG或数据SHA不匹配；
5. 恢复后optimizer step、scheduler step或累计更新计数不连续；
6. 总GPU进程计时达到600秒；
7. 累计成功更新达到500次。

禁止：
- 自动增加到600、1000或更多更新；
- 自动调整学习率、Batch、精度或Scheduler；
- 自动切换GPU或DDP；
- 自动重启失败任务；
- 修改网络、损失、OU系数、时间节点或输入条件；
- 对epsilon输出乘逆斜率、alpha缩放、clamp或归一化；
- 根据中途指标临时修改PASS阈值。

## 7. 分阶段执行与授权

### Stage A：CPU只读预检

Codex可以在未获得GPU训练授权前执行：

1. 从R3 `deliverables_manifest.json`、`P25_1R3_status.json`和Checkpoint hash manifest定位Update100训练Checkpoint。
2. 核验Checkpoint、Optimizer、Scheduler、RNG、源码、配置、训练/验证数据及预测数组SHA。
3. 确认Checkpoint内部模型参数与R3报告对应。
4. 确认Optimizer参数组与模型参数映射一致。
5. 确认Optimizer step计数、Scheduler状态和累计Update100相容。
6. 核对R3的原始数据、sample/tau顺序、Batch组成和mask构造规则。
7. 明确恢复后下一次更新应为Update101，而不是重新从Update1开始。
8. 形成R3A冻结配置、状态恢复清单、预算估算和哈希manifest。
9. 不创建GPU模型，不执行任何模型forward/backward/optimizer.step。

若R3没有保存某项状态，必须明确列出影响。不得通过猜测补齐并宣称完整恢复。

Stage A完成后状态为`WAITING_FOR_USER_APPROVAL`，停止。

### Stage B：GPU续训（必须另行明确批准）

只有Stage A所有关键项目通过、用户明确批准后，才允许：
- 恢复R3 Update100模型权重；
- 恢复对应AdamW、Scheduler和可用RNG状态；
- 从Update101继续训练；
- 最多新增400次成功更新；
- 在预定累计更新节点执行固定评估；
- 总GPU预算不超过600秒。

任何状态不完整时不得进入Stage B。

## 8. 必须交付的文件

建议独立目录：

`P25_1R3A_synthetic_OU_continuation_<date>/`

### Stage A交付

1. `P25_1R3A_preflight_report.md`
2. `P25_1R3A_resume_state_audit.json`
3. `P25_1R3A_source_hash_manifest.json`
4. `P25_1R3A_data_identity_audit.json`
5. `P25_1R3A_optimizer_scheduler_audit.json`
6. `P25_1R3A_frozen_config.json`
7. `P25_1R3A_gpu_budget_estimate.json`
8. `P25_1R3A_status.json`

### Stage B获批后交付

9. `P25_1R3A_train_log.csv`
10. `P25_1R3A_eval_by_update_tau_sample.csv`
11. `P25_1R3A_eval_summary_by_tau.csv`
12. `P25_1R3A_checkpoint_hash_manifest.json`
13. `P25_1R3A_resume_continuity_audit.json`
14. `P25_1R3A_runtime_manifest.json`
15. `P25_1R3A_decision_report.md`
16. `deliverables_manifest.json`

优先CSV/JSON/Markdown，不生成图像集、PDF或绘图脚本。所有来源文件只读保留，不覆盖R3原始资产。

`P25_1R3A_status.json`至少包含：

```json
{
  "status": "PREFLIGHT_PENDING | PREFLIGHT_COMPLETE | BLOCKED | WAITING_FOR_USER_APPROVAL | RUNNING | PASS | PARTIAL | PLATEAU | FAIL | INCOMPLETE",
  "source_r3_status": "PARTIAL",
  "source_r3_cumulative_update": 100,
  "target_cumulative_update": 500,
  "max_additional_updates": 400,
  "r3_checkpoint_sha_verified": false,
  "optimizer_state_verified": false,
  "scheduler_state_verified": false,
  "rng_state_verified": false,
  "data_hashes_verified": false,
  "code_config_hashes_verified": false,
  "resume_continuity_verified": false,
  "gpu_forward_calls": 0,
  "backward_calls": 0,
  "optimizer_updates": 0,
  "gpu_seconds": 0,
  "gpu_budget_seconds": 600,
  "pam_data_used": false,
  "p251_checkpoint_loaded": false,
  "k16_started": false,
  "r3_source_assets_modified": false,
  "waiting_for_user_approval": true
}
```

状态字段按真实执行填写，不得预先填PASS或true。

## 9. 最终决策规则

R3A结束后只按证据决定下一步，不自动启动新实验：

- **PASS：** 当前ResidualPrior能在固定Synthetic OU任务上达到预注册的幅度和误差标准。下一步仍需单独设计真实PAM条件验证；不能直接宣称PAM恢复有效。
- **PARTIAL且持续改善：** 说明额外优化带来收益，但尚未完成标定。需要根据曲线判断是否值得另行申请更长训练预算；本轮不得自动延长。
- **PLATEAU：** 说明当前冻结配置在观测区间内改善有限。下一阶段应设计单变量诊断，例如时间条件利用或内部归一化/门控路径分析；不得同时修改多个组件。
- **FAIL：** 优先检查恢复连续性、数值稳定性和训练日志，不直接归因于模型容量不足。
- **BLOCKED/INCOMPLETE：** 先解决状态完整性或预算问题，重新申请，不自动重跑。

任何R3A结果都不能覆盖P25.1原始NO-GO，也不能被当作真实微血管恢复证据。

## 10. Codex最终执行指令

1. 读取R3决策报告、R3完整证据包、R3配置、Checkpoint manifest和训练日志。
2. 只用CPU完成Update100模型/Optimizer/Scheduler/RNG/数据/代码状态恢复预检。
3. 验证累计更新计数、参数映射、Scheduler步数和数据身份连续。
4. 冻结R3A配置：只允许新增最多400次更新，累计最多500次，GPU预算600秒。
5. 保持R3全部数据、模型、输入、损失、优化器和评估定义不变。
6. 生成Stage A全部报告与manifest。
7. **停止并等待用户明确批准Stage B。**
8. 未获批准前，GPU模型forward、backward和optimizer.step必须为0。

---

**本阶段核心判定：如果在完全不改变训练任务和模型的前提下，继续优化能使beta1与std ratio逐步接近1、验证MSE继续下降，则支持“当前训练尚未充分”的解释；如果指标在累计500步前后明显平台化，则应停止单纯增加步数，转向单变量机制诊断。两种结果都必须由独立验证集和完整状态恢复证据支持。**
