# P24：ResidualPrior 数值尺度与逆扩散稳定性诊断执行书

**Codex服务器端执行文档｜V1.0｜2026-11-18**

> **目标：** 不重新训练NAFNet-B0、不增加ResidualPrior训练更新，定位P23中残差生成幅度异常的根因；验证IR-SDE前向过程、score参数化和A1逆向采样链的数值正确性，再决定是否进入正式残差先验训练。
>
> **本阶段原则：先验证数学与数值实现，再讨论训练。禁止用clamp、任意缩小alpha、逐图归一化或锐化掩盖异常。**

## 0. 给Codex的总任务

P23已完成五折group OOF基础预测和三节点残差目标准备，但ResidualPrior仍被数值尺度问题阻断。本阶段只进行：

1. P22/P23资产与代码只读核查；
2. 残差、score、OU过程、SDE调度和A1逆向采样的公式审计；
3. 使用已知解析score的合成Gaussian数据做前向/逆向数值单元测试；
4. 使用已有20-update smoke checkpoint做无梯度、无optimizer update的逐步采样诊断；
5. 比较12k/25k/50k基础模型节点的残差尺度敏感性；
6. 输出最小修正方案，以及是否进入P25小规模正式试验的决策。

**本阶段不训练任何正式模型。** 不重新训练B0、不重跑五折、不新增ResidualPrior optimizer update，不启动正式IR-SDE残差训练。

## 1. 当前状态与冻结事实

依据《P23_GPU0_结果核查_20261118.md》：

- P23五折基础模型及三节点OOF准备：`P23_OOF_COMPLETE`。
- 正式残差模型训练评审：`P23_BLOCKED`。
- P22独立收尾材料已齐，但残差幅度审计未通过，仍为`P22_PARTIAL`。
- P23任务于2026-11-18 03:53停止，03:59完成交付封存；核查时无P22/P23运行进程。
- P23有效目录：

```text
/data1/tw/xishu/PAM_Training/experiments/P23_group_OOF_residual_preparation_20261117/gpu0_batch4_20261117
```

- P22独立收尾目录：

```text
/data1/tw/xishu/PAM_Training/experiments/P22_closeout_20261117/
```

### 1.1 OOF与基础模型

- P20冻结Train：4,296张、157个source_group；Validation：936张、39个source_group，保持独立。
- 五折held-out组数29/32/32/32/32；样本数864/864/864/864/840。
- 每折50,000次成功更新，AMP跳步0；五折训练和OOF预测已完成。
- 12k、25k、50k三个节点各有4,296张OOF预测和4,296张有符号残差；每个样本每节点恰好出现一次。
- 本次实际使用GPU0单卡batch=4、有效global batch=4。Fold00含历史四卡12k前缀，之后按迁移协议恢复并完成单卡batch4训练；其他折使用单卡batch4。不得声称本次五折全程为四卡DDP，也不得为了逐位一致重跑五折。
- OOF MAE：12k=0.02179346，25k=0.02312834，50k=0.02468329；157/157个来源组从12k到50k均上升。
- Validation单折路由B MAE：12k=0.02067803，25k=0.02201011，50k=0.02358028。
- Validation五折均值C的MAE最低，但改变了相对单模型OOF的条件分布，不能只凭MAE最低就采用。
- B（single-fold routing）可作为主要Validation诊断策略，因为它在结构上更接近单模型OOF条件；但P23的B−OOF MAE置信区间跨0，不代表已证明统计等价，也不代表最终部署策略获批。

### 1.2 ResidualPrior异常证据

P23的20-update smoke诊断：

| rank | 目标残差std | 模型残差std | Raw最小值 | Raw最大值 |
|---|---:|---:|---:|---:|
| 0 | 0.019002 | 42.3283 | -170.696 | 174.842 |
| 1 | 0.021968 | 42.1430 | -171.627 | 173.377 |
| 2 | 0.037430 | 42.4760 | -189.062 | 192.281 |
| 3 | 0.008262 | 42.2635 | -203.190 | 175.025 |

补充控制：
- 零score控制std约45。
- GT-score oracle控制可回到目标尺度，MAE约2.1×10⁻⁷。
- Oracle使用GT，仅是数值诊断，绝不能部署或称为恢复结果。
- 现有证据支持“短smoke中score不足以抵消零均值OU反向链的幅度增长”这一解释，但尚不能排除公式、时间离散、score单位或归一化实现问题。
- shape、dtype、finite和mask检查通过，不代表采样数值尺度通过。

**注意：** 上表为rank级统计。必须从封存数组另行计算全局、逐样本和逐source_group分布，不能把rank级std当作全数据集唯一目标尺度。

## 2. 阶段A：只读资产与代码定位

### 2.1 必须定位

- P23最终报告、`deliverables_manifest.json`；
- `independent_server_check.json`、`independent_statistics_check.json`；
- `migration_protocol.json`及五折恢复审计；
- ResidualPrior smoke的20-update checkpoint、配置和日志；
- ResidualPrior模型定义及`intro`通道修改；
- IR-SDE/OU前向过程、score训练目标和loss实现；
- A1逆向采样器、Raw/DC导出实现；
- 零score与GT-score oracle控制代码和结果；
- P20/P22/P23三节点B0 checkpoint及配置；
- Train OOF残差和Validation A/B/C预测清单。

### 2.2 审计要求

- 记录代码路径、版本/commit（若有）、SHA-256。
- 核验20-update checkpoint的SHA、真实成功更新数和加载方式。
- 核验`intro`通道顺序是否为`[残差状态, LQ4, M4, B0]`。
- 核验M4的0/1语义、phase=(0,0)及空间坐标约定。
- 核验B0节点、OOF预测、Validation策略B routing manifest的对应关系。
- 不覆盖原代码、日志、checkpoint和报告；所有修复仅在独立副本/分支。
- 若实际代码与P23报告不一致，先报告差异，不能按报告猜测代码。

## 3. 阶段B：逐项追踪残差扩散的数值单位

必须从真实代码中追踪每个变量，不能用其他论文或教科书公式替代当前实现。

| 环节 | 必须确认 |
|---|---|
| 原始图像 | GT是否除以255；LQ4是否同尺度；是否额外归一化 |
| 基础预测 | B0输出是否Raw；是否clamp或逐图归一化 |
| 残差目标 | 是否严格为`GT/255 - B0`；正负号是否一致 |
| 残差归一化 | 是否除以固定scale/std；scale是否只来自Train |
| OU前向过程 | mean、theta、sigma、beta/噪声调度、时间定义、初始分布 |
| Score监督 | 网络预测score、epsilon、noise、x0还是其他参数化 |
| Score转换 | 转换时是否乘/除sigma、sqrt(beta)、时间步或其他系数 |
| 训练loss | 预测与目标是否同单位；是否有额外权重或归一化 |
| A1逆向链 | 时间方向、dt符号、漂移项、扩散项、随机项及系数 |
| 终点输出 | 是否正确反归一化；是否重复乘scale；alpha是否为1 |
| 融合 | 是否严格为`y_base + alpha * r_hat`；有无额外255或scale因子 |
| DC | 是否只在观测位置替换观测值，未观测位置保持Raw |

对每一步输出：代码文件/函数/行范围、实际公式、输入输出单位与shape、scale变换、与设计说明是否一致、风险等级。

重点排查但不得预设一定存在：
- `sigma_t`与`sigma_t²`混用；
- `sqrt(dt)`与`dt`混用；
- score、epsilon和noise转换错误；
- 反向时间方向或dt符号错误；
- OU平稳方差与终端初始化分布不一致；
- 训练与推理残差归一化不同；
- 反归一化重复执行；
- 最后时间步或边界索引错误；
- score预测的通道维、batch维或时间广播错误。

## 4. 阶段C：解析Gaussian合成数据单元测试

这是P24最重要的测试。目的不是训练模型，而是验证当前SDE和A1采样器在已知答案时能否正确工作。

### 4.1 测试设计

构造一维及二维Gaussian残差，显式设定均值与方差。使用解析可计算的score，直接走项目真实的OU前向过程和A1逆向采样实现。

必须覆盖：
1. 前向过程：检查不同t时均值、方差是否符合当前代码实际定义的理论分布。
2. 逆向过程：从当前实现要求的终端分布初始化，用解析score反推，检查是否恢复预期均值与方差。
3. 零score控制：复现无score时的方差变化。
4. 时间离散：若采样器支持，比较不同逆向步数/时间网格，检查减小步长后是否收敛。
5. 随机项：分别测试随机噪声开启与关闭；关闭随机项时必须使用代码中有定义的确定性方程，不能简单删项后声称是同一个SDE。
6. 边界：检查t=0、t=T及最后一步索引。

### 4.2 验收方式

- 按当前代码真实公式推导理论均值和方差，不得套用不同SDE的解析解。
- 记录理论值、实测值、绝对误差、相对误差和随机种子。
- 先确定离散方案的理论误差阶，再设定容差；不得看完结果后再挑宽松阈值。
- 若解析score仍无法使合成数据逆向恢复，优先判定为SDE/A1数学或离散实现问题，禁止进入真实PAM残差训练。
- 解析score测试通过后，才进入真实PAM smoke路径诊断。

每个时间步记录：t、dt、beta/theta/sigma、状态均值/std/RMS/min/max/P1/P50/P99、score统计、drift与diffusion/noise统计、更新前后std比值、NaN/Inf计数。

## 5. 阶段D：已有PAM smoke checkpoint逐步逆链诊断

只使用已封存的20-update smoke checkpoint；不增加optimizer update。

### 5.1 固定诊断输入

- 首选P23冻结的12k B0作为诊断基础节点，因为它在三个预定节点中OOF MAE点估计最低；这只是诊断锚点，不代表正式训练节点已获批准。
- 25k和50k只做必要的尺度敏感性复核，不重新训练。
- Train条件使用对应节点的OOF残差。
- Validation主要诊断使用策略B单折路由；A全Train、C五折均值作为对照。
- routing规则必须读取P23冻结manifest，不能临时重分source_group。

### 5.2 三种score路径

同一批固定输入、随机种子和时间网格下分别运行：

A. **Learned score**：现有20-update checkpoint输出，仅作诊断。

B. **Zero score**：score固定为零，复核约45的std控制。

C. **Oracle score**：仅在诊断脚本中用GT构造oracle score，标记`ORACLE_NOT_DEPLOYABLE`，不得纳入模型性能比较。

### 5.3 逐步追踪

- 保存每个逆向时间步的状态和score统计。
- 对比A/B/C状态std增长曲线。
- 检查learned score是否方向错误、尺度过小/过大或与条件输入无关。
- 计算score与监督目标的相关性、cosine、MSE和范数比。
- 检查不同t下score输出是否符合目标参数化的尺度趋势。
- 检查最终残差是否在反归一化或融合阶段再次放大。
- 保留所有Raw结果；不clamp、不锐化、不逐图归一化。

**20次成功更新的模型非常欠训练。** learned score路径效果差本身不能证明IR-SDE方向无效；本阶段重点是定位数学、尺度和接口问题，不评价模型上限。

## 6. 阶段E：最小修正候选与单变量验证

只有阶段B—D找到可复现问题后才提出修正。每次只改变一个因素，先在合成Gaussian测试中验证，再对已有PAM smoke checkpoint做无训练推理验证。

### E1. Score参数化与单位统一
明确网络输出是score、epsilon、noise还是其他量；统一训练目标、网络输出和A1使用单位；逐时间步检查转换系数。禁止只乘经验常数让最终std看起来正常。

### E2. 残差归一化
从Train OOF残差计算固定、可复现的尺度参数；统计全局和source_group尺度，避免单个rank/少量patch决定scale。归一化参数只能由Train OOF计算，不能用Validation GT选择。归一化和反归一化各执行一次，并做往返测试。归一化不能替代正确SDE方程。

### E3. OU过程与终端初始化
核验OU mean、平稳方差、终端初始化、前向噪声方差与反向score目标是否匹配。不得为减小输出幅度而任意改theta、sigma或终端方差。改变SDE定义必须作为新方法分支记录。

### E4. A1逆向采样器
核验漂移、扩散、随机项、时间方向和dt。先通过解析Gaussian score测试。若改用probability-flow ODE、predictor-corrector或其他采样器，必须独立说明对应方程，不能只替换代码。

### E5. 融合尺度
score与采样器数学正确前，alpha固定为1，不允许用alpha掩盖问题。通过后，其他alpha才可作为预登记消融。Raw与DC分开报告；DC只保证观测点一致，不代表未观测域正确。

## 7. 不把课题锁死在单一ResidualPrior实现上

P24首要任务是判断当前IR-SDE实现是否可修复。若无法通过解析Gaussian测试，或需要不断增加经验系数，应停止在该实现上堆训练量。

| 路线 | 核心做法 | 适用条件 | 当前定位 |
|---|---|---|---|
| A. 修正后的IR-SDE残差先验 | B0基础结果 + 有符号残差扩散 + 正确score与逆链 | 解析测试和尺度审计通过 | 首选诊断对象，未获正式训练批准 |
| B. 直接监督残差校正器 | 学习`GT - B0`，输出可审计的残差修正 | 扩散逆链复杂或不稳定 | 重要备用方案 |
| C. 生成先验作为迭代正则项 | 生成先验参与迭代恢复，与观测一致性共同约束 | 一次性残差生成容易产生无依据细节 | 后续研究候选 |
| D. 其他条件生成模型 | 在相同OOF残差和观测约束下比较其他生成参数化 | IR-SDE无法满足稳定性或计算预算 | 暂不展开 |

课题评价核心始终是：在原始采样信息不足时，恢复有证据支持的微血管细节，同时避免生成没有观测依据的结构。高频能量增加、图像变锐或视觉上更像血管，都不能单独证明恢复正确。

## 8. 进入P25的决策门槛

### 可以进入P25小规模残差模型试验

必须同时满足：
1. SDE前向过程与理论统计一致；
2. 解析Gaussian score通过逆向恢复测试；
3. A1时间方向、dt、漂移和扩散项核验通过；
4. score参数化、训练目标和推理单位一致；
5. 残差归一化可逆，未使用Validation GT估计尺度；
6. smoke路径不再出现数十量级且无法解释的残差爆炸；
7. OOF与Validation基础条件策略已冻结，并明确B只是当前候选，不是统计等价结论；
8. 形成独立配置、方法说明和停止标准。

通过后，P25只允许先做**单seed、小规模pilot**，不直接启动五折ResidualPrior全量训练。pilot预算、checkpoint节点和主指标需在P24报告中预先提出，等待用户确认。

### 必须保持P24_BLOCKED

- 解析score无法通过逆向恢复；
- 真实score与目标参数化单位不一致；
- 输出尺度仍需靠clamp或任意alpha修饰；
- OOF与Validation条件分布无法解释；
- 需要访问未授权外层held-out数据或修改正式OOF权重；
- GPU资源不安全或必须干预GPU1–3其他作业。

## 9. 本阶段禁止事项

- 不重训NAFNet-B0，不重跑P23五折。
- 不增加ResidualPrior optimizer update。
- 不把20-update smoke checkpoint当作正式模型。
- 不启动正式IR-SDE残差训练。
- 不访问外层Fold 2–5、F1或其他未授权held-out GT。
- 不使用Validation GT计算归一化参数、阈值或训练标签。
- 不用clamp、min-max、逐图归一化、锐化掩盖幅度问题。
- 不通过任意调小alpha使输出看起来正常。
- 不加入Terminal HP Loss或新的感知/分割损失。
- 不修改系统CUDA、NVIDIA驱动或终止其他用户进程。
- 不占用GPU1–3。运行前重新检查GPU0；若GPU0已被占用则停止或等待，不抢占资源。

## 10. 输出目录与交付物

新建独立目录：

```text
/data1/tw/xishu/PAM_Training/experiments/P24_ResidualPrior_numerical_stability_20261118/
```

建议结构：

```text
00_preflight/
01_formula_audit/
02_gaussian_unit_tests/
03_pam_smoke_diagnostics/
04_minimal_fixes/
05_decision/
logs/
manifests/
```

必须交付：
1. `p24_asset_inventory.csv`
2. `p24_code_hash_manifest.json`
3. `residual_scale_formula_audit.md`
4. `sde_score_parameterization_table.csv`
5. `a1_reverse_sampler_step_trace.csv`
6. `gaussian_forward_test.json`
7. `gaussian_reverse_test.json`
8. `zero_score_control.json`
9. `analytic_score_control.json`
10. `learned_score_smoke_trace.csv`
11. `rank_and_group_residual_scale.csv`
12. `validation_strategy_B_diagnostic_summary.csv`
13. `minimal_fix_ablation_report.md`
14. `p24_decision_report.md`
15. `p24_status.json`
16. `deliverables_manifest.json`（全部产物记录路径、大小、SHA-256和状态）

## 11. Codex最终执行顺序

1. 读取本执行书和`P23_GPU0_结果核查_20261118.md`。
2. 只读核验P23有效目录、smoke checkpoint、SDE、score和A1采样器代码。
3. 输出残差尺度、score参数化、OU过程和逆向采样器公式追踪表。
4. 在合成Gaussian数据上运行真实代码的前向/逆向解析score测试。
5. 解析测试通过后，再用已有20-update checkpoint执行learned/zero/oracle三路径逐步诊断。
6. 对12k主诊断节点完成分析，必要时对25k/50k做尺度敏感性复核。
7. 仅对已定位问题提出单变量最小修正，并先通过合成测试。
8. 汇总P24报告、状态和SHA-256 manifest。
9. **停止等待用户确认；不启动P25正式残差模型训练。**

---

**本阶段成功标准不是把残差std从42调到0.02，而是证明：当前扩散方程、score单位、终端分布和逆向采样器在已知条件下数学一致，并能解释真实PAM残差为何发生幅度增长。只有先证明这一点，生成先验才有资格进入下一轮正式训练。**
