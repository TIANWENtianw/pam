# P24.1：Score参数化与离散训练目标统一及解析验证执行书

**Codex服务器端执行文档｜V1.0｜2026-11-18**

> **目标：** 基于P24实际诊断与方案审核，统一ResidualPrior的score参数化、训练监督目标与逆向采样器使用的数学对象；在真实项目采样代码上完成可复现的解析Gaussian验证。
>
> **边界：** 只做代码/公式审计、独立实验分支和合成数据测试。不训练模型、不增加optimizer update、不执行新的PAM模型forward、不启动P25。P24.1通过只代表具备提交P25 pilot方案的资格，不代表自动获准训练。

## 0. 给Codex的执行摘要

严格按顺序执行：

1. 读取`p24_decision_report.md`、`p24_plan_review.md`及P24完整manifest。
2. 只读定位OU/SDE前向过程、训练loss、score/noise输出定义、A1逆向采样器和时间嵌入。
3. 不根据变量名猜测网络预测的是noise、epsilon或score；从张量公式和loss反推数学含义。
4. 分别审计连续时间score对象与有限步离散转移对象。
5. 明确当前“Euler反向均值拟合exact OU posterior mean”的有限步长目标不一致，并推导差异。
6. 在真实OU/SDE前向与A1采样代码上建立一维窄Gaussian、相关二维Gaussian、一维宽Gaussian三组解析测试。
7. 使用**Gaussian边际解析score**测试反向恢复；GT条件score只允许作为条件转移代数单元测试，不能冒充Gaussian边际score。
8. 比较并确定一组数学自洽的“训练目标—score转换—采样更新”组合。只做合成测试，不训练网络。
9. 全部测试完成后输出P24.1决策报告并停止等待用户确认，不自动启动P25。

**核心不是把输出std调到某个数字，而是让网络被训练去预测的量，与逆向采样器实际需要的量完全一致。**

## 1. P24结果与必须保留的事实

以下来自`p24_decision_report.md`和`p24_plan_review.md`，不得改写成更乐观的结论。

### 1.1 当前状态

- P24最终状态：`P24_BLOCKED`；没有新训练更新，没有启动P25；原P22/P23资产保持不变。
- 20-update ResidualPrior checkpoint SHA-256：

```text
5d9453ca629efd3292a2b8c742324bfe4a86a3695772c4c4b4868c001d33a182
```

- checkpoint日志恰好20次成功更新；`intro`权重shape为64×4×3×3。
- 本轮未创建optimizer，没有新PAM模型forward；GPU1–3未干预。
- P24新增产物约19.3MB，未复制大型训练checkpoint。

### 1.2 P24解析测试结论

原100步A1能精确复现自身Euler离散公式，但没有达到预先设定的2%协方差恢复精度：

| Gaussian案例 | 原100步协方差相对误差 | 每段细分8步 |
|---|---:|---:|
| 1D_small | 12.0657% | 1.3868% |
| 2D_correlated | 10.1466% | 1.1914% |
| 1D_broad | 1.4464% | 0.1785% |

小Gaussian的SDE协方差误差随步数变化：100/200/400/800步分别为12.07%/6.77%/3.50%/1.77%。

必须保留以下解释：
- 这是可量化、随步长收敛的离散精度问题。
- 不能据此把旧T=100 checkpoint直接改成T=800使用。
- 每段细分8步只是独立合成分支结果，不代表旧模型已支持非整数时间输入或新时间网格。
- 前向闭式边际与前向Euler的理论分布不同，必须分别与各自理论矩比较。
- “实现复现自身离散公式”不等于“达到目标分布恢复精度”。

### 1.3 当前训练目标存在的关键问题

P24发现：
- 网络输出变量名为`noise`，但实际loss不是标准epsilon MSE。
- 训练使用Euler反向均值去拟合exact OU posterior mean，存在有限步长目标不一致。
- 正式训练前必须明确究竟训练连续时间score，还是训练某个有限步离散转移的预测量。
- 不能把两种目标的公式混搭。

### 1.4 真实smoke异常与尚未执行的诊断

- 历史20-step learned输出std约42。
- zero-score解析std约45.07196；反向反漂移累乘约164.56359，与历史zero控制吻合。
- 正确Gaussian score在原100步下输出std约0.02117，接近目标0.02。
- 证据支持“短smoke中的score没有有效抵消反向OU幅度增长”，但不能完整排除条件输入、模型训练目标和模型实现问题。
- P24在解析Gaussian门槛失败后，没有执行新的learned/zero/oracle PAM推理、OOF12k或Validation B诊断。这些必须继续标记为`SKIPPED`，不得写成已完成。

### 1.5 OOF残差尺度基线

P24从封存的12,888份残差重新核验并计算：

| 节点 | 域 | 全局残差std | 全局残差MAE |
|---|---|---:|---:|
| 12k | full | 0.04072002 | 0.01979289 |
| 12k | unobserved | 0.04205371 | 0.02105792 |
| 25k | full | 0.04294919 | 0.02098337 |
| 25k | unobserved | 0.04435686 | 0.02234592 |
| 50k | full | 0.04556438 | 0.02236199 |
| 50k | unobserved | 0.04705834 | 0.02383778 |

以上为全局像素池化描述性统计，与source_group等权指标口径不同。不得混用，也不得用rank0 std代替全体Train OOF尺度。任何新归一化scale只能从Train OOF估计，不能用Validation GT选择。

## 2. 阶段A：只读代码审计与变量数学定义

### 2.1 必须定位的实现

- OU/SDE前向过程及时间调度；
- `q(x_t | x_0)`均值、方差或等价系数；
- ResidualPrior网络输出头及实际输出；
- score/noise/epsilon转换函数；
- 训练样本扰动代码、loss完整计算图；
- A1反向采样器每一步更新公式；
- 时间输入、时间嵌入和边界处理；
- 残差归一化/反归一化与最终融合；
- P24已封存的Gaussian测试和容差协议。

### 2.2 每个变量都必须定义

不得仅使用代码变量名。对每个关键张量写明：

| 项目 | 要求 |
|---|---|
| 数学含义 | score、epsilon、noise、x0、posterior mean或状态变量 |
| 单位/尺度 | 原始残差、归一化残差或无量纲 |
| shape | 完整batch/channel/spatial/time维 |
| 时间定义 | 连续t、离散index、归一化时间或实际时间 |
| 目标来源 | 条件扰动噪声、条件score、边际score或离散转移目标 |
| 使用位置 | 训练loss、score转换、A1漂移或终点反归一化 |

变量叫`noise`不代表它就是标准正态epsilon；loss叫`score_loss`也不代表它就是score matching。

### 2.3 代码定位证据

每个关键环节记录文件路径、函数/类名、行号范围、实际公式、输入输出shape与单位、与P24描述是否一致、SHA-256和风险等级。原代码只读；所有新公式、测试适配器和候选实现写入P24.1独立目录或分支。

## 3. 阶段B：明确区分两种数学目标

本阶段最重要的工作。两条路线分别推导，不能混为一个目标。

### 路线A：连续时间score参数化

目标是估计扩散边际分布的score：

\[
s^*(x_t,t,c)=\nabla_{x_t}\log p_t(x_t\mid c)
\]

若采用denoising score matching，可用前向条件扰动分布的score构造监督；但必须证明该训练目标在期望意义上对应条件边际score。

若前向扰动为线性Gaussian形式：

\[
x_t=\mu_t+a_t(x_0-\mu_0)+\sigma_t\epsilon,\quad
\epsilon\sim\mathcal N(0,I)
\]

则条件扰动score由真实均值和方差推导；各向同性Gaussian情形为：

\[
\nabla_{x_t}\log q(x_t\mid x_0)
=-\frac{x_t-\mu_t(x_0)}{\sigma_t^2}
\]

若网络预测epsilon，其到条件score的转换必须由同一个前向扰动方程推导。OU过程存在非零均值、非单位噪声系数或各向异性协方差时，必须使用实际公式。

**重要区分：**
- `q(x_t | x_0)`的条件score是denoising score matching的单样本监督对象。
- `p_t(x_t | c)`的条件边际score是反向SDE需要的score。
- 在适当条件下，denoising score matching可学习边际score。
- 直接把给定GT的条件score当作已知Gaussian边际score是错误的。

### 路线B：有限步离散转移参数化

若网络训练目标是某个有限时间步的后验均值、反向转移均值或离散噪声参数，则必须：
1. 明确离散前向转移核；
2. 推导对应的有限步后验/反向转移；
3. 明确网络输出对应哪个参数；
4. 让采样器使用同一个离散转移定义；
5. 不得把该输出未经推导直接当作连续时间score塞进Euler漂移项。

对Gaussian测试数据，应显式推导每一步的条件均值、协方差及反向转移，再与实现逐项核对。

### 3.1 目标一致性矩阵

| 项目 | 当前实现 | 路线A候选 | 路线B候选 |
|---|---|---|---|
| 网络输出含义 | 从代码反推 | 连续时间score或等价参数化 | 明确的离散转移参数 |
| 训练监督 | 从loss反推 | 条件扰动score/等价DSM目标 | 离散后验/转移目标 |
| loss | 写出实际公式 | 与A目标一致 | 与B目标一致 |
| 采样器使用量 | 写出实际公式 | score进入反向SDE/ODE | 离散转移参数进入对应更新 |
| 时间输入 | 实际约定 | 连续t或明确离散近似 | 明确离散index |
| 理论一致性 | 标记差异 | 推导证明 | 推导证明 |
| 适用限制 | 说明 | 仍需评估时间离散误差 | 仅适用于定义好的离散过程 |

Codex必须推荐一条主路线及理由。如果两条都可行，优先推荐实现改动较少、数学定义清楚、能通过Gaussian测试的一条；不得同时保留两个含糊的训练目标。

## 4. 阶段C：重新推导A1采样器与训练目标的配对关系

必须输出：
- 当前OU前向SDE漂移和扩散系数；
- 前向边际均值与协方差；
- 连续时间score进入反向SDE漂移的准确系数；
- Euler离散更新的每一项；
- 对应有限步离散转移均值与协方差；
- 当前训练loss所拟合的目标；
- 训练目标与A1每一步实际需要量之间的转换；
- 所有`dt`、`sqrt(dt)`、`sigma`、`sigma²`、`alpha`和时间广播项。

重点回答：
1. P24所说的posterior mean具体是哪一个条件分布的均值？
2. 它与反向SDE Euler一步的均值是否相同？
3. 若不同，差异项是什么，随dt如何变化？
4. 当前loss到底拟合哪个量？
5. A1使用网络输出时是否按正确关系转换？
6. 选择路线A或B后，训练目标和采样器分别需要怎样调整？

不得只给概念描述；必须给符号公式、代码行范围和数值验证。

## 5. 阶段D：解析Gaussian验证协议

### 5.1 测试分布与协议冻结

沿用P24三组案例：`1D_small`、`2D_correlated`、`1D_broad`。运行前将协议写入`protocol.json`并冻结。优先复现P24主种子20261118、样本量65,536，再用预先指定的确认种子20261119独立复核。不得看结果后更换种子。

### 5.2 三种score必须严格区分

A. **Gaussian marginal analytic score（主要验收）**

已知Gaussian边际分布时，使用：

\[
s_t(x)=\nabla_x\log p_t(x)=-\Sigma_t^{-1}(x-m_t)
\]

验证反向采样能否恢复预先定义的Gaussian目标分布。多维测试必须使用完整协方差矩阵，不得用逐通道方差近似相关Gaussian。

B. **Conditional perturbation score（条件扰动单元测试）**

根据`q(x_t|x_0)`的解析Gaussian条件分布计算score，用于检查前向扰动、score单位和epsilon转换。它不是Gaussian边际score，不能单独作为反向生成恢复通过证据。

C. **GT-conditioned PAM oracle**

只允许作为历史诊断对照或条件代数测试，标记`ORACLE_NOT_DEPLOYABLE`。它不是Gaussian边际score，不能作为模型性能或真实PAM恢复结论。

### 5.3 必须覆盖的测试

1. 前向闭式边际均值/协方差；
2. 前向Euler离散矩递推；
3. 反向Gaussian marginal score恢复；
4. conditional perturbation score与epsilon/score往返；
5. 零score控制；
6. 原100步A1复现；
7. 固定物理时间区间内的时间细分候选；
8. t=0、t=T及最后一步索引；
9. 随机项开启和关闭的正确方程；
10. 一维与相关二维情形。

前向闭式边际与前向Euler离散分布必须分别对照各自理论值，不得视为同一个有限步长目标。

### 5.4 预先冻结的验收门槛

必须区分三个门槛：

**门槛1：实现一致性**
- Monte Carlo实测均值/协方差与当前代码所实现离散递推的理论值一致；
- 使用预先登记的6SE加舍入容差；
- 所有时间步、边界和维度均通过；
- 不能只看最终一步。

**门槛2：目标分布恢复精度**
- 对`1D_small`、`2D_correlated`、`1D_broad`，Gaussian marginal analytic score反向恢复的协方差相对误差均不超过2%；
- 均值、协方差、相关系数误差分别报告；
- 2%门槛沿用P24预先定义，不得看过结果后放宽；
- 主种子与确认种子均须通过；
- 若固定T=100原A1仍不通过，可比较同一物理时间区间内的子步积分或其他有明确方程的积分器；记录函数评估次数、时间输入和理论误差。不得把单纯增加T后直接喂给旧checkpoint当作修复。

**门槛3：训练—采样目标一致性**
- 训练目标、网络输出、score转换、A1更新属于同一数学参数化；
- 所有单位转换有公式和往返测试；
- 不允许“训练预测posterior mean、推理当score”等未经推导的跨参数化使用；
- 路线A或B必须在代码和文档中只保留一个明确主路径。

三个门槛全部通过，才可建议进入真实PAM诊断。

## 6. 阶段E：时间离散与旧checkpoint兼容性

### 6.1 禁止事项
- 不允许直接把旧T=100 checkpoint改成T=800使用。
- 不允许把非整数时间输入旧模型，除非从训练时间嵌入定义证明兼容并完成独立验证。
- 不允许仅细分采样步数就宣称旧模型score有效。
- 不允许通过修改alpha、clamp或输出缩放掩盖采样错误。
- 不允许用P24合成细分结果替代新的完整验证。

### 6.2 必须评估的时间方案

至少比较：
1. 原T=100 Euler A1；
2. 固定物理时间区间、每段细分的Euler方案；
3. 如有明确推导，可增加高阶SDE/ODE积分候选。

每种方案报告数学方程、时间网格、网络调用次数、时间输入格式、随机项处理、Gaussian均值/协方差误差及与网络训练时间约定的兼容性。

probability-flow ODE必须使用自身正确方程及0.5 score系数。不得把反向SDE简单删除随机项后称为probability-flow ODE。

### 6.3 旧checkpoint处理

旧20-update checkpoint只作为历史诊断资产保留。若P24.1改变score参数化、训练loss、时间条件或残差归一化：
- 不得把旧checkpoint当作新定义下的有效模型；
- 不得通过重命名配置让旧权重“兼容”；
- 仅允许在明确兼容的纯推理单元测试中使用；
- 新定义必须有独立config、代码hash和checkpoint命名空间；
- P24.1本阶段仍不训练新checkpoint。

## 7. 阶段F：资源与存储约束

- 只使用GPU0；GPU1–3不干预、不占用、不终止其他作业。
- 优先在CPU执行解析Gaussian和矩递推测试；CPU统计最多2线程并使用`nice 10`。
- 若必须使用GPU0，先检查占用；GPU0被占用则停止或等待，不抢占。
- 不复制大型P22/P23 checkpoint。
- 不保存每一步完整图像或大量中间tensor；只保存必要数值轨迹、统计、公式和源码快照。
- P22/P23核心资产只读保留，不清理、不覆盖。
- 新建P24.1独立目录。

## 8. P24.1完成后的决策规则

### 可以提交P25 pilot方案评审

必须同时满足：
1. 训练目标和网络输出数学含义明确；
2. score/epsilon/其他参数化转换推导正确；
3. 训练目标与采样器更新完全匹配；
4. Gaussian实现一致性门槛通过；
5. Gaussian目标分布2%恢复门槛通过；
6. 时间网格与模型时间条件兼容；
7. 边界、随机项、维度和单位测试通过；
8. 形成真实PAM三路诊断方案，明确OOF12k与Validation B的条件分布限制。

通过后只提交P25 pilot方案，不自动训练。P24已有候选pilot为：单seed=777、GPU0、有效batch=4、最多1,000次成功更新，checkpoint节点100/300/1000。该预算不是自动批准；须在P24.1报告中重新确认配置、优化器、学习率、归一化和采样器后等待用户批准。

### 必须保持`P24_1_BLOCKED`

任一情况发生：
- 训练目标仍无法明确对应score或离散转移；
- 解析Gaussian marginal score无法通过2%恢复门槛；
- 代码只复现自身离散公式，但无法满足目标分布精度；
- 训练—采样参数化不一致；
- 旧checkpoint时间条件与新采样网格不兼容；
- 需要用clamp、alpha或经验缩放才能通过；
- 真实PAM验证前置条件不完整。

## 9. 本阶段禁止事项

- 不训练ResidualPrior，不增加optimizer update。
- 不重训NAFNet-B0，不重跑P23五折。
- 不执行新的PAM learned/zero/oracle forward。
- 不启动P25，不自动扩展为五折残差训练。
- 不访问外层Fold 2–5、F1或未授权held-out GT。
- 不使用Validation GT估计残差归一化scale。
- 不把GT-conditioned oracle写成Gaussian marginal score。
- 不把变量名`noise`直接解释成epsilon。
- 不把Euler reverse mean与exact OU posterior mean视为天然相同。
- 不直接把T=800喂给旧T=100 checkpoint。
- 不通过clamp、任意alpha、逐图归一化或后处理掩盖问题。
- 不修改系统CUDA、NVIDIA驱动或GPU1–3作业。
- 不删除、移动或覆盖P22/P23历史资产。

## 10. 输出目录与交付物

新建：

```text
/data1/tw/xishu/PAM_Training/experiments/P24_1_score_parameterization_alignment_20261118/
```

建议目录：

```text
00_preflight/
01_code_formula_audit/
02_parameterization_candidates/
03_gaussian_protocol/
04_gaussian_results/
05_time_grid_comparison/
06_decision/
logs/
manifests/
```

必须交付：
1. `p24_1_asset_inventory.csv`
2. `p24_1_code_hash_manifest.json`
3. `current_score_parameterization_audit.md`
4. `training_target_sampler_alignment.csv`
5. `continuous_score_derivation.md`
6. `discrete_transition_derivation.md`
7. `time_grid_compatibility_audit.md`
8. `gaussian_protocol.json`（运行前冻结）
9. `gaussian_forward_moment_audit.csv`
10. `gaussian_marginal_score_reverse_results.csv`
11. `conditional_score_conversion_tests.json`
12. `zero_score_control_reproduction.json`
13. `integrator_comparison.csv`
14. `p24_1_decision_report.md`
15. `p24_1_status.json`
16. `deliverables_manifest.json`

所有文件记录路径、大小、SHA-256、状态和生成时间。报告明确区分PASS、WARN、BLOCKED和SKIPPED。

## 11. Codex最终执行顺序

1. 读取本执行书、`p24_decision_report.md`和`p24_plan_review.md`。
2. 只读核验P24目录、manifest、原SDE/score/loss/A1代码和旧checkpoint SHA。
3. 反推当前网络输出与loss的真实数学含义，不能按变量名判断。
4. 分别推导连续时间score路线和有限步离散转移路线。
5. 明确当前Euler反向均值与exact OU posterior mean的差异。
6. 形成唯一推荐的训练目标—参数化—采样器配对方案。
7. 运行前冻结Gaussian protocol、随机种子、样本数、2%目标恢复门槛及6SE实现容差。
8. 在真实代码路径上完成三组Gaussian边际score反向恢复和条件score代数测试。
9. 比较时间积分候选，并审计其与模型时间嵌入的兼容性。
10. 输出P24.1报告、状态和SHA-256 manifest。
11. **停止等待用户确认；不执行真实PAM推理，不训练模型，不启动P25。**

---

**P24.1的成功标准，是把“网络学什么、loss约束什么、采样器使用什么”统一成同一个数学对象，并在已知Gaussian边际score下通过预先登记的恢复精度测试。只有做到这一点，下一步训练才有可信的数学基础。**
