# P25.1-R4：Synthetic OU先验向真实PAM稀疏采样恢复迁移的可行性审计与对照实验方案

**Codex服务器端工作文档｜V1.0｜2026-11-19**

> **核心问题：** P25.1-R3A已证明ResidualPrior能够在固定Synthetic OU任务上拟合正确的epsilon幅度映射。下一步不能直接把合成Checkpoint投入真实PAM训练，而应先核验网络接口、输入条件、数据尺度、时间参数化和目标定义是否兼容，再通过受控对照判断Synthetic OU预训练是否对真实PAM条件Score学习有帮助。
>
> **研究目标：** 在原始采样信息不足时，利用合理先验恢复有观测依据支持的微血管结构，同时尽量抑制无证据的血管生成。视觉细节增加不能自动视为真实结构恢复。
>
> **授权边界：** 本文档首先允许CPU只读审计。任何GPU模型Forward、真实PAM训练、逆向采样或图像恢复均须在对应阶段预检完成后由用户另行明确批准。编写方案不等于GPU执行授权。

---

## 0. 当前研究状态与R4定位

| 阶段 | 当前状态 | 可成立的结论 |
|---|---|---|
| P25.1 | NO-GO | 原始真实PAM先验Pilot的Learned逆向采样尺度失控；原NO-GO保持 |
| P25.1-R / Stage2 | 审计完成 | 已进行冻结Checkpoint条件前向诊断，发现epsilon幅度问题 |
| P25.1-R2 | CPU审计完成 | 39/39来源组存在幅度压缩；未发现末端固定缩放或零初始化输出头证据 |
| P25.1-R3 | PARTIAL | R=0 Synthetic OU任务100次更新后有学习信号，但未达到预注册PASS |
| P25.1-R3A | **PASS** | 从Synthetic Update100继续至累计500次更新后，两个固定tau节点均达到原预注册标准 |
| **P25.1-R4** | **待CPU只读审计** | 核验Synthetic OU先验迁移至真实PAM任务的兼容性，并设计受控对照 |

R3A的PASS只适用于固定Synthetic OU任务。它不证明真实PAM条件Score有效，不证明真实微血管结构能够被恢复，也不证明模型不会生成不存在的血管。R4必须把“合成任务拟合成功”和“真实PAM迁移有效”作为两个不同命题。

## 1. R3A已确认事实：R4的出发点

根据用户提供的《P25_1R3A_decision_report.md》和Checkpoint哈希清单：

### 1.1 R3A最终运行结果

- GPU0单卡、FP32、Batch=4；
- 从R3 Synthetic Update100恢复模型、AdamW、Scheduler及可用RNG状态；
- 新增成功更新400次，累计500次；
- GPU进程总耗时312.106144秒，包含启动、恢复、数据、训练、评估、Checkpoint保存及退出；
- 新增GPU batch forward 424次、backward 400次、optimizer.step 400次；
- 未自动重启、未调整超参数、未更换数据或时间节点；
- 源Checkpoint及历史受保护资产哈希复核通过；
- 真实PAM数据未使用，K16未启动。

### 1.2 Update500独立验证集结果

| 指标 | tau节点39 | tau节点95 |
|---|---:|---:|
| Validation epsilon MSE | 0.002853842 | 0.002657518 |
| Pearson | 0.998627 | 0.998703 |
| beta1 | 0.986645 | 0.989166 |
| std ratio | 0.988001 | 0.990451 |
| 节点PASS | 是 | 是 |

R3A在累计Update300时两个tau节点已首次达到PASS；Update500进一步改善。PASS阈值沿用原预注册标准，未因结果调整。

### 1.3 主迁移Checkpoint

主候选为R3A累计Update500模型权重：

```text
/data1/tw/xishu/PAM_Training/experiments/P25_1R3A_synthetic_OU_continuation_20261119/checkpoints/synthetic_cumulative_update500.pt
```

SHA-256：

```text
736dad67c48c5e3a23a596dd0e00358c91e21d1c4c8c25c8e0732340eafcc909
```

文件大小：920,114,392 bytes。

Update300可保留为“首次达到Synthetic PASS”的辅助权重，但R4主实验只将Update500作为主要预训练候选，避免同时引入多个预训练版本。是否增加Update300敏感性分析，须在R4-A审计后单独决定。不得修改或覆盖R3A任何Checkpoint。

## 2. R4要回答的四个问题

### Q1：模型接口是否兼容？

R3A模型输入沿用四通道接口：

\[
[x_\tau,\ LQ4,\ M4,\ B0]
\]

但R3A使用合成条件张量。真实PAM任务中的LQ4、M4、B0可能具有不同的数据来源、取值范围、空间语义和统计分布，必须核实其定义是否一致。

### Q2：Synthetic OU预训练是否有真实PAM迁移价值？

R3A只学习了 \(R=0\) 条件下的OU噪声映射。真实PAM任务包含非零残差：

\[
x_\tau=a(\tau)R+b(\tau)\epsilon
\]

因此必须验证合成预训练权重是否帮助网络学习真实PAM条件下的epsilon，而不是只记住合成任务中的输入尺度映射。

### Q3：迁移收益是否超过随机初始化？

必须在同一真实PAM数据、相同训练/验证划分、相同噪声、相同时间节点和相同优化配置下比较：
- A组：ResidualPrior随机初始化；
- B组：加载R3A Update500模型权重。

两组除初始化来源外，其余条件保持一致。

### Q4：新增微血管细节是否有观测依据？

模型生成的细小分支、断点连接或血管延伸，必须与参考数据、采样观测和结构证据对照。单纯提高SSIM、视觉锐度或血管像素数量，不足以证明恢复了真实血管。

## 3. Stage A：CPU只读兼容性审计

**本阶段允许执行；禁止GPU模型Forward、Backward、optimizer.step和训练。**

### 3.1 Checkpoint与代码完整性

核验：
1. R3A Update500 Checkpoint路径和SHA-256；
2. Checkpoint内部模型参数键名、shape、dtype及参数量；
3. R3A训练代码版本、配置和模型定义SHA；
4. 真实PAM训练代码版本、模型定义和配置SHA；
5. Checkpoint内模型、Optimizer、Scheduler、RNG等状态是否完整；
6. 本阶段只计划迁移模型权重，不迁移Synthetic AdamW moments或Scheduler状态；
7. R3A、P25.1及其他历史资产保持只读。

若Checkpoint哈希不匹配、模型定义无法定位或参数键无法核验，标记`BLOCKED`。

### 3.2 网络结构兼容性

静态对照：
- 输入通道数量及顺序；
- 输入shape、空间尺寸和padding规则；
- 输出通道数及epsilon语义；
- Encoder、Middle、Decoder各层参数shape；
- NAFBlock、LayerNorm、beta/gamma门控；
- 时间嵌入维度及注入位置；
- 输出头参数名称、shape和dtype；
- strict load是否存在missing keys或unexpected keys。

必须输出逐参数映射表。不能仅凭模型名称相同认定兼容。

若关键层shape不一致：
- 不允许静默跳过；
- 不允许自动改写Checkpoint；
- 不允许使用`strict=False`后把部分加载称为完整迁移；
- 列出不兼容参数及影响，等待用户决定。

### 3.3 四通道条件契约审计

| 通道 | 必须核对的内容 |
|---|---|
| \(x_\tau\) | OU构造、单位、范围、dtype、归一化、padding |
| LQ4 | 真实来源、降采样/稀疏采样定义、单位和取值范围 |
| M4 | mask语义、观测位置定义、0/1约定、空间对齐 |
| B0 | 基线图像来源、单位、取值范围、是否与GT同尺度 |

重点确认：
- R3A中LQ4=0、B0=0的合成条件是否仅用于合成任务；
- R3A使用的phase00 stride4 mask与真实PAM mask是否具有相同语义；
- 真实PAM mask表示“已观测位置”还是“缺失位置”；
- 训练和验证阶段通道顺序是否一致；
- 是否存在隐式clamp、归一化、单位换算或广播行为。

不允许为了让Checkpoint加载成功而把真实通道强行置零，也不允许把真实PAM条件替换成R3A合成条件。

### 3.4 OU时间与目标尺度审计

从冻结P24.1/P25.1定义读取，不得重新推导或猜测：
- \(a(\tau)\)、\(b(\tau)\)；
- tau到model_time的映射；
- 时间节点列表及索引规则；
- 残差目标定义；
- epsilon target单位和生成方式；
- 训练与诊断时间采样策略。

核验R3A与真实PAM任务是否使用相同OU参数化和时间嵌入语义。若存在差异，列出差异，不得直接用R3A权重执行真实PAMForward。

### 3.5 真实PAM数据可用性审计

先盘点数据，不预设存在936张完整Validation或足够多的独立体数据。逐项记录：
- 数据来源及使用范围；
- 原始数据维度、spacing、采样方向；
- 数据是原始采集、重建图像还是二次处理图像；
- 是否存在完整采样参考图；
- 是否存在配对GT、人工标注或仅有无标签PAM图像；
- 每个样本对应的稀疏采样mask；
- 样本/动物/体数据之间的独立关系；
- 训练、验证、测试划分及patch来源；
- 是否存在同一体数据切块后跨集合泄漏。

优先按动物/体数据/独立采集对象划分。若只有一个体数据，必须采用空间块划分并设置隔离带；报告只能声称“单体数据内部空间泛化”，不能声称跨对象泛化。

### 3.6 Stage A交付

1. `P25_1R4A_preflight_report.md`
2. `P25_1R4A_checkpoint_integrity.json`
3. `P25_1R4A_model_parameter_mapping.csv`
4. `P25_1R4A_four_channel_contract.md`
5. `P25_1R4A_ou_scale_time_contract.md`
6. `P25_1R4A_real_pam_data_inventory.csv`
7. `P25_1R4A_split_leakage_audit.md`
8. `P25_1R4A_stageA_status.json`
9. `deliverables_manifest.json`

Stage A完成后停止，等待用户审阅。若任一关键契约未通过，R4-B不得启动。

## 4. Stage B：真实PAM条件下的前向迁移诊断

**本阶段需要真实PAM配对参考数据，并且必须单独获得GPU Forward授权。**

### 4.1 诊断目的

比较随机初始化模型与R3A合成预训练模型在相同真实PAM条件下的epsilon预测表现，回答Synthetic OU预训练是否提供可迁移的初始化优势。

本阶段只做GT-conditioned forward diagnostic：
- 使用固定真实PAM参考数据构造残差和OU扰动；
- 对两组模型输入完全相同的条件、噪声和tau；
- 比较epsilon预测；
- 不执行反向SDE；
- 不生成恢复图像；
- 不执行K16。

如果没有可靠配对参考数据，只能做无GT输入统计或接口检查，不能计算监督epsilon误差，也不能把无GT结果称为迁移有效性证明。

### 4.2 对照组

| 组别 | 初始化 | 目的 |
|---|---|---|
| A：Scratch | 与R3A相同架构的随机初始化模型 | 真实PAM任务基线 |
| B：Synthetic Pretrained | R3A Update500模型权重 | 检验Synthetic OU预训练迁移收益 |

初始化公平性要求：
- A组随机初始化规则、代码版本和seed必须冻结；
- 若R3初始权重没有保存，必须通过已冻结代码和初始化规则生成新的匹配随机初始化，并记录SHA；不得声称与R3最初初始化逐位相同；
- B组只加载模型权重；
- A/B两组均使用全新且独立初始化的真实PAMOptimizer；
- 不加载R3A AdamW moments或Scheduler状态；
- A/B使用完全相同的真实PAM样本、噪声、mask、tau和batch顺序。

### 4.3 样本与噪声控制

- 样本ID在CPU预检阶段冻结；
- 每个样本使用固定noise seed；
- A/B组逐元素共享相同epsilon、\(x_\tau\)、LQ4、M4、B0；
- 先在来源样本内汇总，再跨独立来源对象汇总；
- 不把多个patch或多次噪声重复误当成独立动物/体数据；
- 同时报告full patch和unobserved region；
- 观测区域与未观测区域使用冻结mask定义。

### 4.4 时间节点

使用P24.1/P25.1已冻结的时间网格和映射。选择覆盖早期、中期、后期及小tau敏感区域的代表节点；具体索引、tau、model_time、a(tau)、b(tau)必须由Stage A从冻结配置读取并写入清单。

不得自行编造节点编号或只挑选对Synthetic Pretrained有利的节点。A/B两组使用完全相同节点。

### 4.5 主要指标

每个模型、每个样本、每个tau、每个区域报告：
- epsilon MSE、MAE；
- Pearson、Cosine；
- beta0、beta1；
- std ratio；
- RMS ratio；
- 预测均值与目标均值差；
- Zero epsilon预测基线；
- finite状态；
- 样本级结果及来源对象级汇总。

可补充代数残差评分：

\[
\hat R_{\mathrm{alg}}=
\frac{x_\tau-b(\tau)\hat\epsilon}{a(\tau)}
\]

但必须标注为前向诊断的代数评分，不是逆向采样结果。小\(a(\tau)\)会放大epsilon误差，应按tau分别解释，不能只看总体均值。

### 4.6 Stage B判定

只有同时满足以下条件，才认为存在“初步迁移收益”：
1. B组在预先冻结的主要验证指标上优于A组；
2. 改善不只来自少数patch或单一来源对象；
3. 未观测区域表现没有明显恶化；
4. 输出幅度和标定没有新的系统性异常；
5. 所有预注册tau节点均有完整记录；
6. 没有输入、mask、尺度或Checkpoint加载异常。

若B组仅Pearson更高、但beta1或std ratio更差，不得宣称迁移成功。若两组差异落在来源对象间波动范围内，标记`INCONCLUSIVE`，而不是强行选出胜者。

Stage B只支持或不支持迁移初始化假设，不等于图像恢复效果验证。

### 4.7 Stage B交付

1. `P25_1R4B_frozen_diagnostic_config.json`
2. `P25_1R4B_sample_noise_manifest.csv`
3. `P25_1R4B_forward_call_ledger.csv`
4. `P25_1R4B_epsilon_metrics_by_sample_tau.csv`
5. `P25_1R4B_group_summary.csv`
6. `P25_1R4B_checkpoint_load_audit.json`
7. `P25_1R4B_decision_report.md`
8. `P25_1R4B_status.json`

## 5. Stage C：小规模真实PAM受控训练

**只有Stage A兼容性通过、Stage B诊断完成并经用户单独批准后，才可考虑启动。**

### 5.1 对照设计

| 组别 | 初始化 | 训练目标 |
|---|---|---|
| A：Scratch | 随机初始化ResidualPrior | 学习真实PAM条件Score |
| B：Synthetic Pretrained | R3A Update500模型权重 | 在相同真实PAM任务上微调 |

两组必须使用同一模型结构、训练/验证划分、训练样本顺序、噪声和tau采样规则、loss、优化器类型、学习率、scheduler、batch、更新次数和停止条件。

若做多随机种子实验，A/B必须成对使用相同seed编号和数据顺序。若算力只允许一个seed，应明确标记为pilot，不能声称结论具有稳定统计显著性。

### 5.2 Optimizer处理

B组只迁移R3A模型权重，不迁移Synthetic OU任务的AdamW moments或Scheduler状态。A/B两组均从全新的、相同配置的真实PAMOptimizer状态开始。

原因：Synthetic OU与真实PAM任务的数据分布和训练目标条件不同，直接迁移Synthetic optimizer moments会把优化器历史也变成额外变量，破坏“只比较初始化来源”的设计。

### 5.3 训练数据与监督边界

- 使用经Stage A确认的真实PAM数据；
- 若通过完整采样参考图生成稀疏输入，必须说明稀疏化发生在哪个数据域；
- 若仅对重建图像做mask/降采样，应称为“图像域模拟稀疏采样”，不能未经验证就称为真实采集过程的等价模拟；
- GT、B0、LQ4、M4和残差target遵守冻结P25.1定义；
- 训练和验证数据不得共享相邻patch或重叠区域造成泄漏；
- 无配对GT时，不得使用监督epsilon MSE声称真实PAM Score得到验证。

### 5.4 小规模Pilot停止原则

Stage C具体更新数、GPU预算和PASS标准必须在Stage B结束后依据真实PAM数据规模、R3A迁移结果和GPU预检另行制定。不得直接套用Synthetic R3A的500步或900秒预算。

本阶段重点回答：
- Synthetic Pretrained是否比Scratch更快学到真实PAM条件Score；
- 是否降低验证epsilon误差；
- 是否改善细小血管相关区域的预测；
- 是否在未观测区域产生更大的不确定性或虚假结构倾向。

## 6. Stage D：图像恢复与“避免虚假血管”验证

**Stage D不包含在本次CPU审计或Stage B授权内，需独立设计并另行批准。**

### 6.1 不把视觉锐化等同于结构恢复

最终评价不能只看SSIM、PSNR、图像锐度、血管像素数量或主观视觉“更清晰”。这些指标可能奖励过度平滑，也可能无法惩罚模型生成不存在的细小分支。

### 6.2 有配对参考数据时

在独立测试样本上，至少报告：
- PSNR、SSIM、MAE；
- 观测位置数据一致性误差；
- 未观测区域误差；
- 细小血管区域单独指标；
- 参考结构中的中心线/分支保留情况；
- 预测中无参考支持的额外血管长度或面积；
- 血管连通性、断裂和错误连接统计。

若有可信人工血管标注，可补充Precision、Recall、F1、clDice及拓扑指标。若没有人工标注，基于图像阈值或自动分割得到的结构只能作为代理指标，不能当作真实血管标签。

### 6.3 无配对GT时

只能报告观测数据一致性、不同合理先验/随机种子下的结构稳定性、不确定性或模型分歧、对采样mask变化的敏感性，以及与原始观测支持结构的一致程度。

必须明确：无GT条件下无法严格证明新增细节是真实微血管，也无法严格证明不存在幻觉。不能把“看起来合理”写成“恢复了真实结构”。

### 6.4 防止虚假血管的实验原则

- 将观测位置的数据一致性与未观测位置的先验推断分开报告；
- 对无观测支持的细分支单独统计，不因视觉连续就认定真实；
- 输出不确定性/置信度图，区分数据支持强和先验推断强的区域；
- 使用独立测试集和固定评估流程，避免根据结果调阈值；
- 不允许通过后处理锐化或人工挑选案例掩盖假阳性；
- 重要结论必须有配对参考或独立结构证据支持。

## 7. 关键风险与应对

| 风险 | 可能后果 | 应对 |
|---|---|---|
| 合成条件与真实条件语义不同 | 预训练权重无法直接迁移 | Stage A逐通道契约核验 |
| 仅部分参数成功加载 | 结果不再代表完整Synthetic预训练 | 禁止静默partial load |
| Synthetic AdamW状态迁移 | 引入额外优化器变量 | 只迁移模型权重，optimizer重新初始化 |
| 真实PAM无配对GT | 无法监督评估epsilon迁移 | 限定为接口/无GT诊断，不宣称迁移有效 |
| 单一体数据patch泄漏 | 验证指标虚高 | 按体数据划分；仅一体时做空间隔离带 |
| 图像域稀疏模拟不等价于真实采集 | 结论外推过度 | 明确稀疏化所在数据域和物理限制 |
| 高Pearson但幅度错误 | Score仍可能导致恢复失控 | 同时检查MSE、beta1、std ratio |
| 视觉细节增加但无参考支持 | 生成虚假血管 | 结构假阳性、数据一致性和不确定性联合评估 |

## 8. 阶段授权与禁止事项

### 当前允许：Stage A CPU只读审计

可以读取Checkpoint、代码、配置、数据manifest；核验哈希、参数键、shape和dtype；静态追踪数据通道、OU定义和时间映射；盘点真实PAM数据和GT可用性；审查数据划分和patch泄漏；输出审计报告及后续实验配置草案。

### 当前禁止：未经授权的计算和修改

- 不执行GPU或CPU模型Forward；
- 不执行Backward或optimizer.step；
- 不启动真实PAM训练；
- 不执行K16或任何逆向SDE采样；
- 不生成或保存新的模型Checkpoint；
- 不修改R3A Update500及历史Checkpoint；
- 不改OU系数、时间网格、loss、输入通道或数据归一化；
- 不使用`strict=False`掩盖权重不兼容；
- 不把合成任务PASS改写为真实PAM PASS；
- 不删除、移动或覆盖P22/P23/P24/P25历史实验资产。

Stage A完成后，Codex必须停止并提交报告。Stage B、C、D均需各自单独授权。

## 9. 必须交付的文件

建议独立目录：

```text
P25_1R4_transfer_audit_<date>/
```

### Stage A

1. `P25_1R4A_preflight_report.md`
2. `P25_1R4A_checkpoint_integrity.json`
3. `P25_1R4A_model_parameter_mapping.csv`
4. `P25_1R4A_four_channel_contract.md`
5. `P25_1R4A_ou_scale_time_contract.md`
6. `P25_1R4A_real_pam_data_inventory.csv`
7. `P25_1R4A_split_leakage_audit.md`
8. `P25_1R4A_stageA_status.json`
9. `deliverables_manifest.json`

### Stage B（另行授权后）

10. `P25_1R4B_frozen_diagnostic_config.json`
11. `P25_1R4B_sample_noise_manifest.csv`
12. `P25_1R4B_forward_call_ledger.csv`
13. `P25_1R4B_epsilon_metrics_by_sample_tau.csv`
14. `P25_1R4B_group_summary.csv`
15. `P25_1R4B_checkpoint_load_audit.json`
16. `P25_1R4B_decision_report.md`
17. `P25_1R4B_status.json`

### Stage C（另行授权后）

18. `P25_1R4C_frozen_training_config.json`
19. `P25_1R4C_train_log.csv`
20. `P25_1R4C_validation_metrics.csv`
21. `P25_1R4C_checkpoint_manifest.json`
22. `P25_1R4C_decision_report.md`

### Stage D（另行授权后）

23. `P25_1R4D_reconstruction_metrics.csv`
24. `P25_1R4D_structure_fidelity_report.md`
25. `P25_1R4D_false_vessel_audit.csv`
26. `P25_1R4D_uncertainty_report.md`

`P25_1R4A_stageA_status.json`至少包含：

```json
{
  "status": "PREFLIGHT_PENDING | CPU_AUDIT_RUNNING | CPU_AUDIT_COMPLETE | BLOCKED | WAITING_FOR_USER_REVIEW",
  "source_r3a_status": "PASS",
  "r3a_update500_checkpoint_sha256": "736dad67c48c5e3a23a596dd0e00358c91e21d1c4c8c25c8e0732340eafcc909",
  "checkpoint_hash_verified": false,
  "model_parameter_mapping_verified": false,
  "four_channel_contract_verified": false,
  "ou_time_scale_contract_verified": false,
  "real_pam_data_inventory_complete": false,
  "paired_reference_available": "UNKNOWN",
  "split_leakage_audit_complete": false,
  "model_forward_calls": 0,
  "gpu_forward_calls": 0,
  "backward_calls": 0,
  "optimizer_updates": 0,
  "new_checkpoint_created": false,
  "r3a_source_assets_modified": false,
  "stage_b_started": false,
  "stage_c_started": false,
  "stage_d_started": false,
  "waiting_for_user_review": true
}
```

状态必须按真实执行填写。未检查字段不能预先填true或PASS。

## 10. 最终决策规则

- **Stage A通过：** 说明Checkpoint、模型结构、输入条件、OU定义和数据条件具备开展迁移诊断的基础，不代表迁移已成功。下一步提交Stage B申请。
- **Stage A阻塞：** 若模型参数不兼容、四通道语义不一致、OU定义不同或配对参考数据缺失，明确列出差异，不进行静默适配，不启动GPU Forward。
- **Stage B迁移诊断通过：** 只说明Synthetic预训练在所选真实PAM配对样本和冻结条件下表现出初步迁移收益，仍需Stage C受控训练和Stage D恢复验证。
- **Stage B无明显收益或不确定：** 不自动删除Synthetic Checkpoint，也不自动修改模型；分析收益是否受数据量、条件分布或时间节点影响，再设计单变量实验。
- **Stage C/D：** 必须按真实PAM数据和结构保真目标制定预注册指标，不得沿用Synthetic OU的PASS阈值替代真实PAM评价。

## 11. Codex最终执行指令

1. 读取用户提供的R3A最终决策报告和Checkpoint哈希清单。
2. 核验R3A Update500 Checkpoint SHA-256。
3. 对照R3A模型代码与真实PAM训练代码，静态检查所有参数键、shape、输入/输出接口。
4. 逐通道审计 \(x_\tau\)、LQ4、M4、B0的语义、尺度、dtype和空间对齐。
5. 核验P24.1/P25.1 OU参数、残差定义、epsilon目标和时间映射。
6. 盘点真实PAM数据、配对参考、独立体数据及patch划分泄漏风险。
7. 输出Stage A全部审计文件和manifest。
8. **停止等待用户审阅。**
9. 未获授权前，模型Forward、Backward、optimizer.step、K16和真实PAM训练均必须为0。

---

**本阶段核心原则：R3A证明模型能学会Synthetic OU映射；R4要检验这种能力能否迁移到真实PAM条件分布。只有当输入契约、数据尺度、时间参数化和独立验证均得到核验后，才能讨论迁移收益。最终评价必须回到真实微血管结构保真：保留有观测依据的血管，谨慎处理无观测支持的细节，并明确报告无法由现有数据验证的部分。**
