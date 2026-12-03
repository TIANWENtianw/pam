# P25.1-R3：Synthetic OU可拟合性验证执行方案

**Codex服务器端工作文档｜V1.0｜2026-11-19**

> **研究目的：** 在不使用真实PAM图像、不使用真实残差、不加载P25.1 Checkpoint 100的条件下，验证当前ResidualPrior网络能否学习最简单、目标完全已知的OU噪声映射。
>
> **核心构造：** 令真实残差 \(R=0\)，则冻结OU前向过程为 \(x_\tau=b(\tau)\epsilon\)，因此精确目标为 \(\epsilon=x_\tau/b(\tau)\)。该实验用于检查网络对简单输入—输出映射的可拟合性，不代表PAM恢复能力。
>
> **授权边界：** 本文档允许Codex先完成CPU只读预检和配置冻结；GPU训练、模型forward、backward及optimizer.step仍需用户在预检报告完成后另行明确批准。不得把“整理方案文档”视为训练授权。

---

## 0. 本阶段在研究主线中的位置

| 阶段 | 当前状态 | 说明 |
|---|---|---|
| P25.1 | NO-GO | 100次更新后Learned逆向采样尺度失控 |
| P25.1-R | CPU审计完成 | 未发现未解释的Route A公式、K16时间网格和数据契约差异 |
| P25.1-R Stage2 | 完成 | 780次GT条件前向诊断，发现epsilon预测普遍幅度压缩 |
| P25.1-R2 | CPU审计完成 | 39/39来源组均有幅度压缩；未发现末端固定缩放或零初始化输出头 |
| **P25.1-R3** | **待预检与单独授权** | 验证ResidualPrior是否能拟合精确已知的Synthetic OU映射 |

P25.1原始NO-GO结论保持不变。R3是独立的新合成实验，不是P25.1续训，不是Checkpoint 100修复，也不是PAM恢复实验。

## 1. 为什么需要R3

P25.1-R2已经确认：

- 五个已测tau节点的epsilon预测线性斜率约为0.109–0.134；
- 39/39来源组均观察到预测幅度压缩；
- 输出头为线性Conv2d，没有发现固定epsilon乘数、末端归一化或零初始化；
- 输出头参数在100次更新后确实发生变化；
- loss下降，但预测幅度在前100步并非单调增长；
- NAF块内存在LayerNorm、时间scale/shift和可学习beta/gamma门控，其因果作用尚未证明。

因此，当前仍不能区分：
1. 训练步数/优化过程不足；
2. 网络在当前条件任务下没有学好简单映射；
3. 时间条件或其他输入条件影响了映射学习；
4. NAF块内部归一化/门控影响了输出幅度；
5. 真实PAM残差训练分布增加了任务难度。

R3先去掉未知残差因素，建立一个目标精确、可独立核验的最小任务。

## 2. 核心数学构造

沿用P24.1冻结OU定义中的 \(a(\tau)\)、\(b(\tau)\) 和时间映射，不得自行更换参数化。

原始前向形式：

\[
x_\tau=a(\tau)R+b(\tau)\epsilon
\]

R3固定：

\[
R=0
\]

因此：

\[
x_\tau=b(\tau)\epsilon
\]

目标：

\[
\epsilon_{\mathrm{target}}=\epsilon
\]

解析参考：

\[
\epsilon_{\mathrm{analytic}}=\frac{x_\tau}{b(\tau)}
\]

解析参考应在CPU上先验证。它是本合成任务的精确数学参照，不是PAM Oracle，也不是可部署模型。

### 2.1 数学预检

正式训练前必须确认：

- 使用实际冻结时钟取得合法的tau节点39和95；
- 核实节点编号采用0-based还是1-based，不得直接假定；
- 从冻结配置读取实际 `tau`、`model_time`、`a(tau)`、`b(tau)`；
- `b(tau)`必须有限且严格大于0；
- `x_tau=b(tau)*epsilon`；
- `x_tau/b(tau)`与epsilon在FP32数值误差范围内一致；
- 不使用tau=0；
- 不改OU系数、时间节点或模型时间映射。

如果节点39/95无法从冻结时钟唯一定位，或与P24.1定义不一致，标记`BLOCKED`并等待用户，不得自行换节点。

## 3. 实验设计

### 3.1 固定配置草案

| 项目 | 冻结草案 |
|---|---|
| 实验名 | `P25_1R3_synthetic_OU_fit` |
| 设备 | GPU0单卡 |
| 精度 | FP32 |
| Batch | 4 |
| 最大成功更新 | 100 |
| 优化器 | AdamW，沿用P25.1冻结配置 |
| 初始学习率 | 4e-5 |
| Scheduler | 沿用P25.1冻结配置，不自行更改 |
| 随机种子 | 777 |
| 时间节点 | 冻结tau节点39、95 |
| 总GPU预算 | 不超过600秒 |
| 网络 | P25.1相同ResidualPrior结构 |
| 初始化 | 全新seed=777初始化 |
| 训练目标 | epsilon MSE |
| 真实PAM输入 | 不使用 |
| P25.1 Checkpoint 100 | 只读封存，不加载 |

AdamW的betas、weight decay、scheduler类型与步进顺序、模型初始化细节等，必须从P25.1冻结配置中逐项读取并写入R3配置。若来源不明确，CPU预检阶段标记`UNRESOLVED`，不得凭经验补值。

### 3.2 合成样本

建议采用可复现的固定合成样本，而不是每次运行都不可追溯地生成新噪声：

- 训练集：4个固定Gaussian epsilon场；
- 验证集：独立seed生成的4个Gaussian epsilon场；
- 每个epsilon场均为FP32、零均值、单位方差目标分布；
- 每个训练/验证样本均在tau节点39和95各构造一次；
- 训练与验证epsilon使用不同随机种子；
- 记录每个epsilon数组、构造后x_tau数组的SHA256；
- 验证集只用于评估，不参与梯度更新；
- 不做随机增强、逐图归一化、clamp或后处理。

4个训练样本是固定的空间噪声场；每个场在两个tau节点均有对应输入。Batch=4是每次更新的样本数。每次更新的tau分配必须确定且平衡，使两个节点都被训练覆盖，并记录实际sample/tau调用账本。

### 3.3 条件通道

网络输入仍保持P25.1约定：

\[
[x_\tau,LQ4,M4,B0]
\]

但R3不得读取真实PAM图像或真实GT。`LQ4`、`M4`、`B0`必须由CPU预检根据实际模型输入契约定义为确定、合法的合成条件张量。

要求：
- 先静态检查模型对四个通道的shape、dtype、取值范围和语义；
- 采用固定中性条件，不携带真实PAM结构信息；
- `B0`、`LQ4`和`M4`的具体合成取值必须在预检报告中写明；
- 全零mask只有在源码确认合法时才可使用；
- 若必须使用合法mask，使用固定、可复现的合成mask，不读取真实PAM mask；
- 所有训练和验证条件保持一致；
- 若无法定义无歧义且合法的合成条件，标记`BLOCKED`，等待用户决定。

不得悄悄把真实monitor的LQ4/M4/B0带入R3，否则实验不再是纯合成可拟合性测试。

## 4. 模型与训练约束

1. 使用与P25.1相同的ResidualPrior架构和输入/输出接口。
2. 使用全新初始化，seed=777。
3. 不加载P25.1 Checkpoint 100、Checkpoint 20或任何历史训练权重。
4. 不使用历史optimizer state。
5. 不改变输出头、NAF块、LayerNorm、beta/gamma门控或时间嵌入。
6. 不增加输出缩放、epsilon标定、clamp、梯度裁剪或额外归一化。
7. 不修改OU定义、epsilon目标或P24.1时间映射。
8. 只优化epsilon MSE。
9. 每次成功更新记录loss、预测epsilon均值/std、target epsilon均值/std、梯度范数、参数范数、学习率、tau节点和finite状态。
10. 训练与验证分开；验证不执行backward或optimizer.step。

本实验只验证现有模型在精确Synthetic OU任务上的拟合表现，不在同一轮实验中修改网络结构或优化器超参数。

## 5. 评估计划

### 5.1 固定评估节点

在以下更新节点评估固定训练集和独立验证集：

`Update 0、10、25、50、100`

Update 0表示全新初始化、尚未更新的模型。

每次评估覆盖：
- tau节点39；
- tau节点95；
- 4个固定验证epsilon场；
- 两个时间节点分别报告，不只报告合并平均值。

评估forward计入600秒GPU预算。若预算不足，按已完成节点保存结果并停止，不得超时继续。

### 5.2 必须报告的指标

分别对tau39、tau95和总体计算：

- epsilon MSE、MAE；
- Zero预测基线MSE：`epsilon_hat=0`；
- 解析基线MSE：`epsilon_hat=x_tau/b(tau)`；
- Pearson；
- Cosine；
- `beta0`、`beta1`，拟合方向固定为 `epsilon_hat=beta0+beta1*epsilon_target+eta`；
- `std_ratio=std(epsilon_hat)/std(epsilon_target)`；
- 预测/目标RMS比；
- 预测均值与目标均值差；
- 梯度范数、参数范数；
- 每个样本、每个tau的单独结果。

不得将训练集指标当作泛化指标。主要判定以独立验证集为准。

### 5.3 精确解析基线

在R=0条件下：

\[
\epsilon_{\mathrm{analytic}}=x_\tau/b(\tau)
\]

因此解析基线理论MSE为0，实际FP32误差应仅来自浮点运算。若解析基线误差明显超过预检容差，说明数据构造、b(tau)广播或数组契约存在问题，应停止训练。

## 6. 预注册成功标准与结果分级

以下是本次R3建议预先冻结的工程判定标准，不是P25.1历史结果，也不是普适理论阈值。必须在GPU训练授权前写入冻结配置；训练开始后不得根据结果临时修改。

### 6.1 PASS：简单映射拟合通过

在Update 100的独立验证集上，tau39和tau95必须分别满足：

- epsilon MSE ≤ 0.25；
- Pearson ≥ 0.90；
- `beta1`处于[0.80, 1.20]；
- `beta0`绝对值 ≤ 0.05；
- `std_ratio`处于[0.80, 1.20]；
- 所有值finite；
- 相比Zero预测基线有明确改善；
- 解析基线仍在FP32预检容差内。

PASS只说明网络在该固定Synthetic OU任务上具备基本拟合能力，不代表真实PAM Score或微血管恢复有效。

### 6.2 PARTIAL：有学习信号，但未达到幅度/误差要求

出现以下任一情况：
- 验证MSE优于Zero基线，但大于0.25；
- Pearson较高但beta1或std_ratio未达范围；
- 一个tau节点通过，另一个未通过；
- 训练集通过而验证集未通过。

PARTIAL不能作为批准PAM续训或K16重放的充分依据。

### 6.3 FAIL：简单任务未显示有效拟合

在Update 100时：
- 两个tau节点的验证MSE均未优于Zero基线；或
- 预测与目标几乎无相关性；或
- 出现持续数值异常/NaN/Inf。

FAIL不证明网络理论容量不足，只说明当前冻结结构、优化配置和100步预算下未通过此项合成验证。

### 6.4 INCOMPLETE / BLOCKED

- 600秒预算到限而未完成评估：`INCOMPLETE`；
- 合成输入契约、tau节点或冻结配置无法确认：`BLOCKED`；
- GPU资源冲突或OOM：停止并保留现场，不自动降Batch或切换GPU。

## 7. 停止条件

立即停止当前运行并保存现场的情况：

1. 任意loss、模型输出、梯度或参数出现NaN/Inf；
2. CUDA OOM；
3. GPU0被其他任务占用或资源条件与冻结预检不符；
4. Checkpoint、代码、配置或合成数据SHA不匹配；
5. OU解析恒等式或解析基线误差超过预检容差；
6. 总GPU计时达到600秒；
7. 训练更新达到100次。

不允许：
- 自动增加训练步数；
- 自动调整学习率、Batch或精度；
- 自动切换到其他GPU或DDP；
- 自动重启失败任务；
- 通过clamp、epsilon乘常数、alpha缩放或归一化让指标通过。

## 8. 分阶段执行与授权

### Stage A：CPU只读预检（本文件交付后可执行）

Codex可以：
- 读取P25.1冻结配置和模型接口；
- 核实tau节点39/95及实际tau、a、b、model_time；
- 定义并验证合成条件通道；
- 生成固定训练/验证epsilon数组；
- CPU检查OU恒等式；
- 生成R3配置草案、数据manifest、哈希和预注册指标；
- 估算GPU显存及600秒预算。

Stage A不得创建GPU模型、执行模型forward/backward或optimizer.step。

### Stage B：GPU训练与验证（必须等待用户单独批准）

只有Stage A报告完整、所有契约通过、GPU资源确认且用户明确批准后，才允许：
- 创建全新seed=777模型；
- GPU0 FP32训练；
- 最多100次成功更新；
- 在0/10/25/50/100节点执行固定验证；
- 总GPU时间不超过600秒。

没有明确批准时，Codex必须停在Stage A，状态写为`WAITING_FOR_USER_APPROVAL`。

## 9. 必须交付的文件

建议独立目录：

`P25_1R3_synthetic_OU_fit_<date>/`

### Stage A交付

1. `P25_1R3_preflight_report.md`
2. `P25_1R3_frozen_config.json`
3. `P25_1R3_tau_node_mapping.csv`
4. `P25_1R3_synthetic_data_manifest.json`
5. `P25_1R3_analytic_identity_check.json`
6. `P25_1R3_input_condition_contract.md`
7. `P25_1R3_gpu_resource_estimate.json`
8. `P25_1R3_status.json`

### Stage B获批后交付

9. `P25_1R3_train_log.csv`
10. `P25_1R3_eval_by_update_tau.csv`
11. `P25_1R3_eval_by_sample.csv`
12. `P25_1R3_checkpoint_hash_manifest.json`
13. `P25_1R3_runtime_manifest.json`
14. `P25_1R3_decision_report.md`
15. `deliverables_manifest.json`

所有数值优先CSV/JSON/Markdown，不生成图像集、PDF或绘图脚本。

`P25_1R3_status.json`至少包含：

```json
{
  "status": "PREFLIGHT_PENDING | PREFLIGHT_COMPLETE | BLOCKED | WAITING_FOR_USER_APPROVAL | RUNNING | PASS | PARTIAL | FAIL | INCOMPLETE",
  "source_p251_status": "NO_GO_LEARNED_SCALE_BLOCKED",
  "source_r2_status": "CPU_AUDIT_COMPLETE",
  "checkpoint100_loaded": false,
  "historical_optimizer_loaded": false,
  "new_model_initialized": false,
  "synthetic_R": 0,
  "tau_nodes_verified": false,
  "analytic_identity_passed": false,
  "synthetic_data_hashes_verified": false,
  "gpu_forward_calls": 0,
  "backward_calls": 0,
  "optimizer_updates": 0,
  "gpu_seconds": 0,
  "gpu_budget_seconds": 600,
  "checkpoint100_modified": false,
  "pam_data_used": false,
  "k16_started": false,
  "waiting_for_user_approval": true
}
```

所有状态字段必须按真实执行填写，不得预先填PASS。

## 10. 最终决策规则

R3完成后按以下逻辑决策，不自动启动下一阶段：

- **PASS：** 证明ResidualPrior能够拟合这个精确Synthetic OU映射。下一步应研究真实PAM条件、残差分布和时间覆盖，不等于批准继续训练P25.1。
- **PARTIAL：** 需要根据两个tau节点的差异、训练/验证差距和beta1变化，设计一个单变量受控实验。
- **FAIL：** 优先复核输入条件、时间嵌入、优化器和输出路径；不能直接宣称网络容量不足，也不能直接换网络。
- **BLOCKED/INCOMPLETE：** 修复预检或资源问题后重新申请，不得自动重跑。

任何R3结果都不能覆盖P25.1原始NO-GO结论。

---

## 11. Codex最终执行指令

1. 先完成Stage A CPU只读预检。
2. 从P25.1冻结文件读取优化器、scheduler、模型结构及OU时钟定义，不得猜测。
3. 核实tau节点39/95实际映射。
4. 建立R=0合成数据和独立验证数据，保存SHA。
5. 证明`x_tau/b(tau)`能在FP32容差内恢复epsilon。
6. 冻结输入条件、数据、配置、成功标准和600秒预算。
7. 提交Stage A报告后停止。
8. **等待用户明确批准Stage B。**
9. 未获批准前，GPU模型forward、backward、optimizer.step均必须为0。

**本阶段的核心问题只有一个：当前ResidualPrior能否在目标完全已知、没有PAM残差干扰的最简单OU任务上，学到幅度正确的epsilon映射？先回答这个问题，再决定是否回到真实PAM训练。**
