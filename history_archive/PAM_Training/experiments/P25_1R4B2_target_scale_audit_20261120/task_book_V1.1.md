# P25.1-R4B2：真实PAM条件 Score 预测目标、OU尺度与解析基线一致性审计及四卡 DDP 后续训练计划

**Codex服务器端工作文档｜V1.1｜2026-11-20**

> **资源更新：** 目前四张 GPU 已重新可用。本版将 R4B2 的必要前向复核调整为四卡独立推理并行，将后续 R4C 完整受控训练调整为四卡 PyTorch DDP。实际物理 GPU 编号、型号、UUID、显存与空闲状态必须在启动前重新核验，不预设设备编号一定连续。
>
> **当前决策：** R4B2 仍先完成 CPU 只读审计；若保存数组不足以回答问题，再申请四卡前向复核。审计通过后，R4C 使用四卡 DDP，Scratch 与 Synthetic Pretrained 两组分别使用全部四张卡、按相同配置顺序运行。
>
> **授权边界：** 本版只更新资源与执行方案，不构成新的 GPU 作业或正式训练授权。当前不自动启动 GPU 前向、训练或逆向采样，不修改历史 Checkpoint。

---

## 0. 本阶段目的

P25.1-R4B 已完成冻结权重的真实 PAM 条件前向迁移诊断。结果显示，R3A Update500 Synthetic Pretrained 在现有图像域验证划分上明显优于 R3 Update000 Scratch，但仍未优于解析输入对照 \(x_\tau/b(\tau)\)。同时，Pretrained 在不同时间节点的幅度统计存在需要进一步解释的变化，强梯度未观测区域也出现一致的负偏差。

因此，下一步不是立即换网络，也不是直接扩大训练，而是先回答：

1. 当前 epsilon target、OU 前向构造和 \(a(\tau), b(\tau)\) 是否严格一致？
2. \(x_\tau/b(\tau)\) 对照究竟在什么假设下成立，它的误差为何随时间节点变化？
3. R4B 的 beta1、std ratio、MSE 和细结构代理结果是否使用了可比较的统计定义？
4. 如果目标与尺度均正确，如何利用四卡并行完成迁移复核与受控训练？

本阶段研究边界仍是**图像域模拟稀疏采样恢复**。当前数据没有可核验的独立动物/体数据 ID，也没有血管口径人工标签，不能把结果外推为跨动物泛化或真实微血管结构已被证实恢复。

## 1. 当前实验状态与 R4B 事实

### 1.1 R4B 执行记录

| 项目 | 已完成结果 |
|---|---|
| Scratch 权重 | R3 Update000 |
| Synthetic Pretrained 权重 | R3A Update500 |
| 运行设备 | 物理 GPU3 |
| 精度 | FP32 |
| Validation | 936 个 patch，包含 Monitor |
| 时间节点 | 39、59、73、84、95 |
| 批次级 Forward | 2,350 次 |
| 样本级评估 | 9,360 次 |
| Backward / optimizer 更新 | 0 / 0 |
| 新 Checkpoint / 逆向采样 | 0 / 0 |
| A/B 输入一致性 | 样本、噪声、\(x_\tau\) 哈希逐次复核一致 |
| 运行后模型张量哈希 | 与运行前一致 |

Phase 2 复用了 Monitor 已完成结果，只计算其余样本。每个 source_group 内先平均 patch，再对 source_group 等权平均。

### 1.2 未观测区域主要结果

| Tau 节点 | Scratch MSE | Pretrained MSE | Pretrained - Scratch | \(x_\tau/b\) 对照 MSE |
|---:|---:|---:|---:|---:|
| 39 | 1.002599 | 0.247567 | -0.755032 | 0.022856 |
| 59 | 0.999937 | 0.201182 | -0.798755 | 0.001953 |
| 73 | 0.999634 | 0.203207 | -0.796427 | 0.000214 |
| 84 | 0.999600 | 0.188393 | -0.811207 | 0.000028 |
| 95 | 0.999596 | 0.163327 | -0.836269 | 0.000003 |

Pretrained 在五个节点均优于 Scratch；报告记录的逐样本胜出数为 934/936、936/936、936/936、936/936、936/936，39/39 个内容组均表现为 Pretrained 优于 Scratch。

但 Pretrained 五个节点均未优于 \(x_\tau/b\) 对照。该对照在报告中被定义为 \(R=0\) 假设下的解析输入对照，不能直接称为真实条件下的最优预测器或理论下界。

### 1.3 幅度与细结构代理结果

未观测区域 Pretrained 汇总值：

| Tau | beta1 | std ratio |
|---:|---:|---:|
| 39 | 0.993508 | 1.075670 |
| 59 | 0.695122 | 0.742886 |
| 73 | 0.680976 | 0.725938 |
| 84 | 0.719963 | 0.766620 |
| 95 | 0.986807 | 1.036111 |

强梯度未观测区域的 Pretrained - Scratch MSE 差值依次为 -0.534870、-0.721386、-0.727301、-0.734994、-0.725070；Pretrained 平均偏差依次为 -0.426319、-0.288371、-0.283558、-0.295436、-0.386716，报告中五个节点均为 39/39 内容组负偏差。

强梯度区域由 P21 GT Sobel 梯度模长阈值定义：大于 \(\max(GT\_Q90, 1/255)\)，并与未观测区域求交。没有人工血管口径标签，因此它只是图像局部结构代理，不能直接解释为血管变细、血管丢失或真实结构幻觉。

### 1.4 数据独立性边界

R4A 发现 8 个采集文件名前缀跨越 Train / Validation，且缺少可核验的动物编号或独立体数据 ID。39 个 source_group 只能用于当前内容组层面的等权汇总，不能视为 39 个独立动物或 39 个独立体数据。Validation 包含 Monitor；报告已另列排除 Monitor 的结果。

R4B 的结论限定为现有冻结图像域基准上的描述性比较。

## 2. 必须澄清的数学关系：解析基线不是无条件真值

按报告所用 OU 形式，待核验的关系为：

\[
x_\tau = a(\tau)R + b(\tau)\epsilon
\]

若该定义、尺度和 target 完全一致，则：

\[
\frac{x_\tau}{b(\tau)}
= \epsilon + \frac{a(\tau)}{b(\tau)}R
\]

因此：

\[
\frac{x_\tau}{b(\tau)}-\epsilon
= \frac{a(\tau)}{b(\tau)}R
\]

这说明 \(x_\tau/b(\tau)\) 只有在 \(R=0\) 或相应残差项可忽略时才等于 epsilon。它是一个有明确假设的解析对照，而不是对所有真实 PAM 条件都成立的“真值”。

R4B 中该对照误差随 tau 增大而快速下降，可能与 \(a(\tau)/b(\tau)\) 的变化及残差项贡献有关，但在核对实际代码、实际归一化和 target 定义前，不得把这种趋势直接归因于某一个原因。

**R4B2 的首要任务是从代码和保存数组中复核等式，而不是修改模型来追逐解析对照。**

## 3. Stage A：CPU 只读数学、代码与数组审计

**当前第一执行阶段。无需 GPU。只允许读取和分析，不修改代码、配置、数据或 Checkpoint。**

### 3.1 OU 定义与 target 生成核验

从真实运行代码、配置和数据生成脚本中逐项提取：
- \(R\) 的精确定义：是原图、残差图、相对 \(B0\) 的残差，还是其他变量；
- \(x_\tau\) 的实际构造公式；
- \(a(\tau)\)、\(b(\tau)\) 的计算公式、dtype、数值范围；
- epsilon 的采样分布、seed 和张量形状；
- epsilon target 的实际生成代码；
- 是否存在 clamp、归一化、标准化、缩放、padding 或广播；
- 这些操作发生在 OU 构造之前还是之后；
- 训练、R4B 诊断和解析对照是否使用同一套变换。

不得根据论文或变量名称推测代码行为；必须引用具体代码文件、函数和行号。

### 3.2 逐样本代数一致性检查

对 R4B 已保存的样本、噪声和中间数组，逐样本检查：

1. 前向重构残差：

\[
e_{\mathrm{forward}} =
x_\tau - \left(a(\tau)R+b(\tau)\epsilon\right)
\]

2. 由 OU 关系反算 epsilon：

\[
\epsilon_{\mathrm{recalc}} =
\frac{x_\tau-a(\tau)R}{b(\tau)}
\]

3. 解析输入对照：

\[
\epsilon_{\mathrm{analytic}} =
\frac{x_\tau}{b(\tau)}
\]

4. 解析对照偏差：

\[
e_{\mathrm{analytic}} =
\epsilon_{\mathrm{analytic}}-\epsilon
\]

若实际代码中的 OU 定义与上述符号或变量含义不同，必须以实际定义为准，并在报告中给出等价关系，不得强行套用本节公式。

至少输出每个 tau 的：
- 最大绝对重构误差；
- MAE / RMSE；
- 误差分位数；
- NaN / Inf 数；
- \(a/b\) 范围；
- \(R\)、epsilon、\(x_\tau\) 的均值、标准差、分位数；
- 原始 target 与反算 target 的一致性。

如果中间数组没有保存，不得伪造 CPU 重算结果；应明确列出缺失数组，并决定是否需要 Stage B 的 四卡定点复核。

### 3.3 时间索引与尺度映射核验

对节点 39、59、73、84、95 建立唯一映射表：

| 字段 | 内容 |
|---|---|
| node_index | 原始索引 |
| tau | 实际连续时间值 |
| model_time | 传入网络的时间条件 |
| a(tau) | OU 系数 |
| b(tau) | OU 系数 |
| a/b | 解析偏差系数 |
| schedule/config 来源 | 文件、字段、版本 |
| 训练/诊断一致性 | PASS / FAIL |

重点检查：
- index 是否存在 0-based / 1-based 偏移；
- 训练代码与诊断代码是否使用同一时间映射；
- 网络接收的 model_time 是否与生成 \(x_\tau\) 的 tau 对应；
- b 是否在所有节点均非零且数值稳定；
- 解析对照是否使用了正确的 b，而不是归一化前或其他 schedule 的 b。

### 3.4 R4B 统计口径复核

核对以下指标的实际计算公式和聚合层级：
- epsilon MSE / MAE；
- Pearson / Cosine；
- beta0 / beta1；
- std ratio / RMS ratio；
- mean bias；
- sample wins；
- source_group wins；
- source_group 等权汇总。

特别检查一个需要解释的统计现象：R4B 未观测区域汇总表中 tau 59、73、84 的 beta1 均值分别约为 0.695、0.681、0.720；同时决策报告又称按“每样本偏离理想值的绝对量”汇总时，五个节点的 beta1 均更接近 1。两者可能使用不同聚合口径，但必须把定义、分布和汇总方式写清楚，不能混为同一个统计量。

建议同时输出：
- 每样本 beta1 / std ratio 分布；
- 每 source_group 的均值和中位数；
- \(|\beta1-1|\) 的均值、中位数和分位数；
- 先按 patch 汇总与先按 source_group 汇总的差异；
- Monitor 与排除 Monitor 的结果。

### 3.5 细结构代理分析复核

- 复核 P21 GT Sobel mask 的实际文件、生成代码和阈值；
- 确认强梯度 mask 在 A/B、所有 tau 和所有样本间完全冻结；
- 核对强梯度未观测区域的像素数、样本覆盖和 source_group 覆盖；
- 分解负偏差是整体均值偏移、局部幅度压缩，还是方向/相关性变化；
- 对比强梯度区域与普通区域的误差分布；
- 不得把强梯度代理称为血管标签或血管口径真值。

### 3.6 Stage A 交付文件

建议目录：

```text
P25_1R4B2_target_scale_audit_<date>/
```

必须交付：
1. `R4B2_ou_definition_and_code_trace.md`
2. `R4B2_tau_schedule_mapping.csv`
3. `R4B2_forward_equation_reconstruction.csv`
4. `R4B2_epsilon_target_recalculation.csv`
5. `R4B2_analytic_baseline_decomposition.csv`
6. `R4B2_metric_definition_audit.md`
7. `R4B2_beta_std_distribution.csv`
8. `R4B2_fine_structure_proxy_audit.md`
9. `R4B2_missing_assets_and_blockers.md`
10. `R4B2_stageA_status.json`
11. `deliverables_manifest.json`

Stage A 完成后停止并提交报告。未检查字段不得预先填 PASS。

## 4. Stage B：必要时使用四张 GPU 做定点前向复核

**Stage B 不是默认必做。只有 Stage A 发现关键中间数组缺失、CPU 重算无法验证，或需要复现少量模型输出时才申请。四卡只用于按样本分片的独立推理，不做梯度同步。**

### 4.1 四卡设备与并行约束

- 使用经预检确认可用的四张物理 GPU；记录每张卡的物理编号、UUID、型号、显存、PCI Bus ID、驱动版本及启动前占用；
- 不根据历史 GPU3 记录推断本次设备映射。优先按 GPU UUID 固定 `CUDA_VISIBLE_DEVICES` 顺序，并记录进程内 `cuda:0` 至 `cuda:3` 与物理设备的对应关系；
- 启动四个独立推理 worker，每张卡一个 worker；按冻结 `sample_id` 确定性分片，四个 worker 的样本集合必须互斥且并集等于目标样本集合；
- 每个 worker 均加载相同哈希的 Scratch 与 Pretrained 权重，使用 `model.eval()` 和 `torch.inference_mode()`；A/B 两组对同一 `sample_id` 使用完全相同的噪声、mask、tau 与输入；
- 该阶段是独立推理并行，不使用 DDP 梯度同步，也不使用 DataParallel；每个 worker 单独写分片结果，由主进程按 `sample_id/tau/model` 合并；
- FP32；不训练、不更新参数、不创建新模型 Checkpoint；
- 启动前必须完成四卡可见性、空闲显存、CUDA/PyTorch 版本及基本通信/进程启动预检；任一 GPU 不可用则整体停止，不自动退回单卡或改用其他设备。

### 4.2 复核范围

优先复用 R4B 已保存的预测数组。若数组完整，不重复做 GPU Forward。

若必须重跑：
- 只使用冻结的 39 张 Monitor 审计样本；
- 使用原 R4B 样本 ID、噪声 seed、mask、tau 和归一化；
- A/B 两组逐元素使用相同输入；
- 只复核节点 39、59、73、84、95；
- 按固定样本清单将任务分配给四个 worker；每个样本、tau、模型组合只计算一次；
- 运行前后核验每个 worker 的模型张量哈希；
- 记录每次 forward 的物理 GPU UUID、worker rank、样本、tau、输入哈希、输出哈希和耗时；
- 汇总时按冻结的原有统计口径复算，不允许因并行分片改变 patch/source_group 聚合顺序。

不沿用原先 GPU3 单卡 600 秒硬预算作为四卡作业的默认预算。应先通过小批量 dry-run 测量四卡吞吐与显存，再在 GPU 作业授权申请中明确总 wall-clock 上限；预算按整个作业计，不按每张 GPU 分别累加。若触及预先批准的上限，停止并保存现场，不自动延长。

### 4.3 硬性禁止

- Backward = 0；
- optimizer.step = 0；
- 模型参数更新 = 0；
- K16 / 逆向 SDE = 0；
- 图像恢复 = 0；
- 新 Checkpoint = 0；
- 不修改 R3 / R3A / R4B 历史资产。

Stage B 建议额外交付：
- `R4B2B_gpu_inventory.json`（四卡型号、UUID、显存、驱动与空闲状态）
- `R4B2B_worker_device_map.csv`（worker/rank 与物理 GPU UUID 映射）
- `R4B2B_sample_shard_manifest.csv`（四卡样本分片、覆盖与重复检查）
- `R4B2B_per_gpu_runtime.csv`（每卡耗时、显存峰值与 forward 数）

Stage B 完成后停止，等待用户审阅。

## 5. R4B2 的判定标准

### PASS：目标与尺度一致

需要同时满足：
1. 真实代码定义与配置能够完整追溯；
2. OU 前向构造与 epsilon target 的代数关系通过数值复核；
3. tau / model_time / a / b 映射一致；
4. \(x_\tau/b\) 对照公式和适用假设明确；
5. 指标公式与聚合口径可复现；
6. 细结构代理区域定义及统计范围可追溯。

PASS 仅表示诊断目标与尺度定义可信，不表示模型迁移成功，也不表示真实血管结构恢复成功。

### BLOCKED：关键数据或定义缺失

例如：
- R、epsilon 或 \(x_\tau\) 中间数组缺失；
- target 生成过程无法追溯；
- tau / model_time 映射不一致；
- OU 系数来自不同版本；
- 统计表无法由原始逐样本结果复算。

此时不启动训练，先补齐证据。

### FAIL：发现真实不一致

例如：
- target 与前向 OU 构造不匹配；
- b 或归一化尺度使用错误；
- tau 索引偏移；
- A/B 输入虽然哈希相同，但 target 或区域定义不一致。

若 FAIL，只能提出最小修正建议；不得覆盖历史 R4B 结果。修正后的诊断应建立新版本目录，保留原始证据。

## 6. R4B2 通过后的训练路线：四卡 DDP 受控训练

四张 GPU 已恢复可用，后续训练方案调整为 **R4C-DDP（4-GPU DistributedDataParallel）**。R4B2 的目标与尺度审计通过之前，不启动 R4C。

### 6.1 对照组

| 组别 | 初始化 | 目的 |
|---|---|---|
| A：Scratch | R3 Update000 | 真实 PAM 图像域模拟稀疏任务基线 |
| B：Synthetic Pretrained | R3A Update500 | 检验合成 OU 初始化对真实 PAM 训练的帮助 |

两组必须使用：
- 同一冻结训练集；
- 同一验证集及排除 Monitor 的补充报告；
- 同一模型结构；
- 同一 loss 定义；
- 同一训练样本顺序；
- 同一 noise / tau 采样规则；
- 同一优化器类型、学习率和 scheduler；
- 同一全局 batch 和成功更新次数；
- 同一评估频率和停止条件。

A/B 两组均重新初始化真实 PAM 训练的 Optimizer 与 Scheduler。B 组只加载 R3A Update500 模型权重，不加载 Synthetic AdamW moments。

### 6.2 四卡 DDP 资源配置建议

| 项目 | 当前建议 |
|---|---|
| 设备 | 4 张经预检确认可用的 GPU，按 UUID 固定映射 |
| 训练方式 | PyTorch DistributedDataParallel，`torchrun --nproc_per_node=4` |
| 进程 | 每张 GPU 一个训练进程，每个进程持有完整模型副本 |
| 精度 | 首轮 FP32；AMP 只能作为后续独立变量评估 |
| 初始全局 Batch | 先保持 Global Batch=4，即每卡 Local Batch=1，优先保持与既有实验优化条件可比 |
| Batch 扩大 | 不在首轮同时扩大 Batch；若后续测试 Global Batch=16，必须作为独立配置/消融，不与首轮结果混写 |
| 数据加载 | 固定 seed；使用 DistributedSampler；记录 `set_epoch`、rank、worker、样本 ID 与 sampler 配置 |
| 梯度同步 | 每次 optimizer update 前完成四卡梯度同步；记录 world_size、global_step 与各 rank 状态 |
| Checkpoint | rank 0 统一写模型/优化器/调度器状态，并保存每 rank RNG、sampler epoch、更新计数及配置；完成保存/恢复测试 |
| GPU预算 | 先完成四卡通信、显存和吞吐 dry-run，再按计划更新数与实测 step time 冻结总 wall-clock / GPU-hour 预算；不默认沿用 600 秒 |
| 训练更新数 | R4B2 通过后，依据目标尺度审计、四卡 smoke test 和预注册指标单独确定 |

**两组运行方式：** Scratch 与 Synthetic Pretrained 分别使用全部四张 GPU，按相同配置顺序运行，不建议首轮把四张卡拆成两个 2-GPU 任务并行，以免引入不同 world_size、有效 Batch 或吞吐条件。两组除初始化权重外，训练数据、噪声、tau、优化器配置、更新数和验证频率必须一致。

**Global Batch 说明：** Global Batch=4 是为了尽量对齐此前 Batch=4 的实验条件，不代表四卡吞吐已经最优。若模型含 BatchNorm 或其他依赖 batch 统计的算子，必须先审计其在 Local Batch=1 下的行为；不得未经验证直接改成 SyncBatchNorm。若 Local Batch=1 不适用，则先提出 A/B 两组共同采用的替代 global batch 方案并重新冻结配置。

### 6.2.1 四卡训练执行拓扑与公平性约束

每次训练只运行一个实验组，四张 GPU 共同训练同一个模型：

```text
Scratch run:
  rank 0 -> GPU A
  rank 1 -> GPU B
  rank 2 -> GPU C
  rank 3 -> GPU D
  DDP gradient all-reduce -> 同步更新同一模型

Pretrained run:
  rank 0 -> GPU A
  rank 1 -> GPU B
  rank 2 -> GPU C
  rank 3 -> GPU D
  DDP gradient all-reduce -> 同步更新同一模型
```

- Scratch 与 Pretrained 首轮依次运行，每次均独占并使用全部四张卡；不将四卡拆成两个双卡任务并行。
- 两组必须使用同一 world size=4、同一 global batch、同一 optimizer/scheduler、同一更新次数、同一数据顺序与 noise/tau 清单。
- DDP 每个 rank 使用不同的数据子批次；一次 global step 汇总四个 rank 的梯度后，所有 rank 得到一致模型参数。
- `DistributedSampler` 必须按固定 seed 初始化，并在每个 epoch 调用 `set_epoch(epoch)`。每轮输出样本覆盖审计，明确是否发生 padding、重复或丢弃。
- 只允许 rank 0 写主 Checkpoint；保存前执行必要同步，恢复时四个 rank 加载同一模型状态。每个 rank 的 RNG 与 sampler 状态需单独保存或写入同一可追溯状态包。
- 训练日志同时记录 `global_step`、rank-local step、global batch、local batch、world size、learning rate、loss、梯度范数、显存峰值和每步耗时。
- 若一个 rank 异常退出、NCCL 超时或参数同步校验失败，整个作业停止；不得由剩余三卡静默继续训练。


### 6.3 四卡 DDP 训练前必须做的最小检查

1. `nvidia-smi -L`、PyTorch `device_count` 与 GPU UUID 清单确认四张卡均可见；
2. 检查四卡型号、显存、空闲状态、驱动/CUDA/PyTorch/NCCL 版本及其他进程占用；
3. 完成四卡 NCCL all-reduce / barrier 通信测试；
4. 完成 `torchrun` 四进程启动、rank-local device 映射与异常退出测试；
5. A/B Checkpoint 哈希及严格加载通过；四个 rank 加载的参数哈希一致；
6. 审计 BatchNorm、Dropout、随机数、未使用参数及其他 batch/rank 敏感算子；
7. 验证 DistributedSampler 的样本覆盖、重复/补齐行为、`set_epoch` 和 A/B 顺序一致性；
8. 以 Global Batch=4 完成短 smoke test，核对 loss、梯度同步、参数更新、finite 状态和单卡/多卡预期数值差异；
9. 完成 rank 0 保存、所有 rank 安全恢复的 Checkpoint 测试；
10. 冻结 A/B 配置、训练更新数、验证频率、总预算与停止条件。

正式训练仍需用户另行明确批准。

## 7. 可选研究分支：解析输入加学习残差

只有在 R4B2 证明 OU 关系和尺度完全一致后，才考虑以下候选，不在本阶段直接实现：

若：

\[
x_\tau=a(\tau)R+b(\tau)\epsilon
\]

则：

\[
\epsilon =
\frac{x_\tau}{b(\tau)} -
\frac{a(\tau)}{b(\tau)}R
\]

因此可研究：

\[
\hat\epsilon =
\frac{x_\tau}{b(\tau)}+\delta_\theta
\]

其中理想修正目标为：

\[
\delta^* =
-\frac{a(\tau)}{b(\tau)}R
\]

这是一种“解析输入 + 网络学习残差修正”的候选结构。它可能让网络集中学习解析基线未解释的条件残差，而不是从头拟合完整 epsilon。

但它是否适用于当前任务，取决于 R 的真实定义、B0 条件、数据尺度和 OU 构造。必须先完成 R4B2；不能把 \(R=0\) 对照直接当成真实数据中的无误差输出，也不能在未经对照实验时宣称该结构一定更好。

如进入后续实验，至少比较：
- 当前直接 epsilon 预测；
- 解析输入 \(x_\tau/b\)；
- 解析输入加学习残差修正；
- 相同初始化、训练数据和更新预算下的 Scratch / Pretrained。

## 8. 当前禁止事项与授权边界

### 当前允许的计划工作
- 编写并审阅 R4B2 方案；
- 读取 R4B 的日志、配置、CSV、保存预测和历史代码；
- CPU 只读重算；
- 哈希核验和统计公式复核；
- 输出报告及后续四卡配置草案。

### 当前未获授权的操作
- 不启动四卡 GPU Forward 复核；
- 不启动任何 GPU 训练；
- 不执行 Backward / optimizer.step；
- 不启动四卡 DDP；
- 不执行 K16 或逆向 SDE；
- 不生成恢复图像；
- 不修改 OU 定义、loss、网络结构、数据划分或归一化；
- 不覆盖、移动或删除 R3、R3A、R4B 历史资产。

用户已更新资源条件为“四张 GPU 可用”，但这只是资源状态更新，不等于批准启动 GPU 作业或正式训练。Codex 应先完成 CPU 只读审计；如确需 GPU 前向复核，或 R4C 进入正式训练，必须分别提交执行配置并等待用户授权。

## 9. Codex 执行清单

1. 建立独立 R4B2 目录，不复用或覆盖 R4B 目录。
2. 读取 R4B 决策报告、comparison summary、fine structure proxy CSV。
3. 读取实际生成 \(R\)、\(x_\tau\)、epsilon target、a、b 的代码和配置。
4. 逐节点复核 OU 代数关系和 \(x_\tau/b\) 对照。
5. 复核 beta1、std ratio、MSE、bias 的定义及聚合层级。
6. 复核细结构代理 mask 和负偏差统计。
7. 尽可能用已保存数组在 CPU 上复算，不重复 GPU Forward。
8. 若关键数组缺失，明确列出；不得自行补造。
9. 输出 Stage A 全部交付文件。
10. **停止并等待用户审阅。**
11. 只有 Stage A 明确指出需要 GPU 复核时，才提交四卡前向复核配置与授权申请；未获新授权不得运行。
12. R4B2 通过后，另行提交 R4C-DDP 四卡训练配置、资源预算与授权申请。
13. 四卡执行时必须保存设备 UUID/rank 映射、每 rank 日志、通信测试、样本分片清单和统一汇总 manifest。

---

**本阶段最终原则：先证明模型预测目标、OU 时间尺度和解析基线属于同一套数学定义，再决定如何训练。四张 GPU 已恢复可用：R4B2-A 仍以 CPU 只读审计为主；必要时 R4B2-B 使用四卡独立推理并行；R4C 则使用四卡 DDP，Scratch 与 Synthetic Pretrained 分别使用全部四卡、按相同配置运行。资源可用不等于作业已获授权，所有 GPU 阶段仍须按本计划单独批准。**
