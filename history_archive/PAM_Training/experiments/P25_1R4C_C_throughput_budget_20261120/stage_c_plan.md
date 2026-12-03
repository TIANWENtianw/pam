# P25.1-R4C-C：真实 PAM 训练流水线四卡吞吐测量与正式训练预算冻结方案

**Codex 服务器端工作文档｜V1.0｜2026-11-20**

> **当前进度：** R4C-B 四卡 DDP 工程 Smoke Test 已 PASS。NCCL、4/4 Rank 设备映射、故障退出、梯度同步、单卡与四卡数值一致性、临时 Checkpoint 保存恢复均通过。
>
> **下一阶段：** R4C-C 不再重复做 DDP 工程测试，而是用冻结的 P25.1 Route A 正式模型结构、真实 Train DataLoader、真实 Validation 流程和真实 Checkpoint I/O，测量端到端训练成本，形成 Scratch 与 Synthetic Pretrained 两组正式训练的预算依据。
>
> **授权边界：** 之前的明确授权仅覆盖 R4C-B Smoke Test，不自动延伸到本文件中的真实数据 GPU 吞吐测试。Codex 可以先完成 Stage C-A 的 CPU/只读预检；Stage C-B 涉及真实训练数据上的 Forward、Backward 和临时 optimizer.step，必须提交精确配置与预计资源后，等待用户单独批准。正式训练仍需再次单独批准。

---

## 0. R4C-B 结果与本阶段起点

### 0.1 已确认的工程结果

| 项目 | R4C-B 结果 |
|---|---|
| CPU 与设备预检 | PASS |
| NCCL All-Reduce / Barrier | PASS |
| 四卡 UUID 与 Rank 映射 | 4/4 PASS |
| 故障退出路径 | PASS |
| 梯度同步 | 2 个 DDP global step 核验通过 |
| 单卡参考与四卡数值一致性 | PASS |
| 临时 Checkpoint 保存与恢复 | 4/4 Rank PASS |
| 单卡参考更新 | 1 次 |
| DDP 临时更新 | 2 次 |
| 正式训练更新 | 0 |
| 正式 Checkpoint 哈希 | 前后保持一致 |

### 0.2 已测吞吐和显存

| 指标 | R4C-B 记录 |
|---|---:|
| GPU 阶段总耗时 | 62.14 秒 |
| 四卡 GPU-hours | 0.0690 |
| 第 1 个 DDP step | 0.959541 秒 |
| 第 2 个 DDP step | 0.274170 秒 |
| Rank 0 峰值 allocated | 4333.44 MiB |
| Rank 1–3 峰值 allocated | 3748.11 MiB |
| 预热后计时样本数 | 1 |

**解释限制：** 预热后只有 1 个计时样本，不能据此确定稳定的 Median、P90、P95，也没有包含真实训练 DataLoader、完整 Validation 和正式训练 Checkpoint I/O。因此本轮数据只能证明 DDP 工程链路可用，不能直接用来推算正式训练时间。

### 0.3 交付资产处理

- 本地 SHA-256 核验通过 57 个文件。
- 服务器端有一个未同步到本地的 disposable 文件：`disposable_step001.pt`，大小 920,149,202 bytes。
- 该文件属于 R4C-B 临时 Smoke 资产，不是正式模型权重，不得混入 Scratch / Pretrained 训练目录。
- 暂时保留该临时资产及其哈希记录；不得在本阶段自动清理历史或 Smoke 目录。

依据：`R4C_smoke_final_report.md`、`local_delivery_check.json`。

---

## 1. 本阶段目标与边界

R4C-C 只解决正式训练预算问题，不评估模型是否已经恢复真实微血管，也不改变任何算法设计。

必须测得：

1. 真实 Train DataLoader 的稳定供数速度与等待时间；
2. 正式 Route A 模型在 FP32、四卡 DDP、Global Batch=4 下的完整训练 step 耗时；
3. Scratch 与 Synthetic Pretrained 两种初始化下的吞吐差异；
4. 冻结 Validation 流程的完整耗时；
5. 训练 Checkpoint 的保存、恢复与 I/O 耗时；
6. 两组依次训练的总 wall-clock 与 GPU-hours；
7. 不同候选 Update 数下的预算敏感性。

**本阶段不做：**
- 不启动 Scratch 正式训练；
- 不启动 Synthetic Pretrained 正式训练；
- 不运行 K16 或逆向 SDE；
- 不生成恢复图像；
- 不改变 OU schedule、epsilon MSE、模型结构、归一化、数据划分或采样策略；
- 不将临时 benchmark 更新保存成正式训练权重。

---

## 2. 必须沿用的冻结实验配置

以下配置来自 `R4B2_R4C_DDP_candidate.json`。本阶段只能核验和复用，不得静默修改。

| 项目 | 冻结候选值 |
|---|---|
| 模型/数据路线 | Frozen P25.1 Route A |
| 训练框架 | PyTorch DDP |
| World Size | 4 |
| Global Batch | 4 |
| Local Batch | 1 |
| Gradient Accumulation | 1 |
| 精度 | FP32 |
| TF32 | Off |
| 训练目标 | unchanged continuous OU epsilon MSE |
| 训练顺序 | Scratch → Synthetic Pretrained |
| 优化器 | 每组重新初始化相同配置的 AdamW |
| Scheduler | 每组重新初始化相同配置 |
| Pretrained 加载方式 | 只加载模型权重，不加载 Synthetic AdamW moments |

### 2.1 数据冻结信息

| 项目 | 值 |
|---|---|
| Train manifest | `/data1/tw/xishu/PAM_Training/experiments/P25_0_full_model_interface_data_freeze_audit_20261118/train_oof12k_manifest_frozen.csv` |
| Train SHA-256 | `21fdd04c9f5d11d41d5a6b3d1b4443100db9330a84472b490b705ec5a8cf10b6` |
| Train 样本数 | 4296 |
| Validation manifest | `/data1/tw/xishu/PAM_Training/experiments/P25_1R4B_forward_diagnostic_20261119/R4B_validation_sample_noise_manifest.csv` |
| Validation 样本数 | 936 |
| 主验证报告 | 排除 Monitor |
| Monitor | 单独报告，不并入主验证汇总 |

Train 样本数 4296，Global Batch=4 且不丢弃样本时，每个完整 epoch 对应 1074 个 global optimizer update。该换算仅用于预算解释；实际 epoch 长度仍须由 DataLoader 和 sampler 审计确认。

### 2.2 A/B 公平性约束

- A：`Scratch_R3_Update000`。
- B：`Synthetic_Pretrained_R3A_Update500`。
- 两组依次运行，每组使用相同四张 GPU，不拆分成两个双卡任务。
- 每组分别创建全新的、相同配置的 AdamW 与 Scheduler。
- B 组只加载 R3A Update500 模型权重，不加载 Synthetic AdamW 状态。
- 两组必须使用同一 Train manifest、相同 sampler seed、相同样本顺序规则。
- 噪声与 tau 按 global sample ID 和 successful update 预先确定；A/B 读取同一份 noise/tau manifest。
- 每组的临时 benchmark 模型、优化器、RNG 和输出目录相互隔离。

### 2.3 数据独立性限制必须保留

候选配置指出有 8 个候选 acquisition filename prefixes 跨越 Train / Validation split。当前 4296 / 936 划分可用于冻结图像域基准的描述性比较，但 content-group 不等于独立动物或独立体数据。R4C-C 不得修改或弱化这一限制，也不得将本轮吞吐结果解释为泛化证据。

---

## 3. Stage C-A：CPU 与只读预检

**本阶段可先执行，无需 GPU 训练授权。** 不执行模型 GPU Forward、Backward 或 optimizer.step。

### 3.1 资产与哈希核验

1. 核验 Train manifest 存在，重新计算 SHA-256，必须与冻结值完全一致。
2. 核验 Validation manifest 存在，计算 SHA-256 并写入新配置。
3. 核验 R3 Update000 和 R3A Update500 的正式权重路径、文件大小与 SHA-256。
4. 核验模型代码、loss、OU schedule、预处理、数据读取和验证入口的版本/哈希。
5. 核验四卡设备 inventory；刷新物理 index、UUID、型号、显存、Driver、CUDA、PyTorch、NCCL。
6. 记录 GPU UUID 到 DDP Rank 的映射；不得直接沿用旧物理编号作为本次设备依据。
7. 检查输出盘剩余空间，至少覆盖两个临时 benchmark 目录及一个临时全状态 Checkpoint 的预计大小，并留有安全余量。

### 3.2 训练 DataLoader 静态审计

必须从真实训练入口提取并记录：
- Dataset / DataLoader 实际类与配置；
- `num_workers`、`pin_memory`、`persistent_workers`、`prefetch_factor`；
- 解码、裁剪、归一化和增强步骤；
- 噪声和 tau 的生成/读取位置；
- CPU 到 GPU 的数据传输方式；
- DistributedSampler 的 `num_replicas=4`、rank、seed=777、`shuffle=True`；
- 每个 epoch 的 `set_epoch(epoch)`；
- `drop_last` 设置及样本覆盖规则。

对 4296 个 Train sample ID 做实际 sampler 分片审计：
- 每个 rank 预期 1074 个样本；
- 四个 rank 的样本集合两两互斥；
- 合并后恰好覆盖 4296 个样本；
- 不允许未记录的重复、漏样本或静默丢弃。

如果实际 DataLoader 的行为与候选配置不一致，先报告差异并 BLOCK，不得自行更改 sampler 或训练数据。

### 3.3 Validation 工作量冻结

Validation manifest 有 936 个样本，但完整 Validation 的 draw 数、tau 节点和具体评估调用必须从实际验证代码及配置中读取。

必须写入：
- 实际验证样本数；
- 每个样本的 draw 数；
- tau 节点数量及具体列表；
- 主验证排除 Monitor 的规则；
- Monitor 独立统计规则；
- Validation 是否包含模型前向以外的指标计算、数组保存或 CPU 后处理。

**不得为了预算方便而把原有验证流程缩短，也不得自行假设每个样本只评估一次。** 如果完整验证工作量尚未定义，Stage C-A 标记 BLOCKED，先补齐验证协议。

### 3.4 Stage C-A 交付

建议目录：

```text
P25_1R4C_C_throughput_budget_<date>/
```

交付：
1. `R4C_C_train_manifest_hash.json`
2. `R4C_C_validation_manifest_hash.json`
3. `R4C_C_checkpoint_hash_audit.json`
4. `R4C_C_gpu_inventory.json`
5. `R4C_C_rank_device_map.csv`
6. `R4C_C_dataloader_config_audit.md`
7. `R4C_C_sampler_coverage_audit.csv`
8. `R4C_C_validation_workload_freeze.json`
9. `R4C_C_code_config_hash_manifest.json`
10. `R4C_C_stageA_decision.md`

Stage C-A 完成后停止。只有所有关键项 PASS，才提交 Stage C-B GPU benchmark 的独立授权申请。

---

## 4. Stage C-B：真实训练流水线吞吐 Benchmark

**本阶段需要用户单独授权。** 之前的 R4C-B Smoke Test 授权不覆盖真实 PAM 数据上的训练 step benchmark。

### 4.1 Benchmark 设备与执行方式

- 使用刷新 inventory 后确认的同一组四张 GPU；
- 每张 GPU 一个 DDP rank，World Size=4；
- FP32、TF32 Off；
- Global Batch=4，Local Batch=1，Accumulation=1；
- 一次只运行一个 arm；
- Scratch 与 Pretrained 两个 benchmark 顺序执行；
- 不运行两个双卡任务并行；
- 不改变模型结构、loss、sampler、数据增强、OU schedule 或训练精度。

### 4.2 临时权重保护

- 从正式 R3 Update000 / R3A Update500 只读加载到独立内存模型副本；
- 每组使用独立临时模型和新建 optimizer / scheduler；
- 允许临时副本执行 Forward、Backward 和 optimizer.step；
- 每组最多执行 10 个 warm-up global step + 50 个 timed global step；
- 两组最多共 120 个临时 global optimizer update；
- 所有临时权重和 optimizer state 只写入独立 benchmark 目录；
- 训练前后重新核验正式 Checkpoint SHA-256，必须完全一致。

若无法确认正式 Checkpoint 只读隔离，立即停止，不得以正式权重文件作为可写训练目标。

### 4.3 计时方法

每个 arm 分别执行：

| 阶段 | 次数 | 计入稳定 step 统计 |
|---|---:|---|
| DataLoader / CUDA warm-up | 10 global step | 否 |
| 正式计时窗口 | 50 global step | 是 |
| 完整 Validation | 按冻结协议执行一次 | 单独计时 |
| Checkpoint save | 一次临时全状态保存 | 单独计时 |
| Checkpoint resume | 一次临时恢复 | 单独计时 |

计时必须：
- 使用 CUDA Event 或等价的正确 GPU 同步计时；
- 分别记录 DataLoader wait、host-to-device、Forward、Backward、optimizer step、DDP communication 可测部分及完整 global step wall time；
- 报告每个 rank 的 step time；
- 报告 global step 的 Median、P90、P95、Min、Max；
- 不把 warm-up 样本混入稳定吞吐统计；
- 不以单个 step 或最短 step 作为预算依据；
- 两组使用相同 50 个 timed global batch 的 sample ID / noise / tau 规则。

如需要使用 profiler，先完成基础计时；profiler 单独运行、单独标记，不混入正式 step time。

### 4.4 DataLoader 独立测量

对真实 Train DataLoader 记录：
- 每 rank batch fetch latency；
- global batch 数据等待时间；
- CPU 解码/预处理时间；
- host-to-device 传输时间；
- GPU 计算时间；
- DataLoader 等待占完整 step 的比例；
- 是否存在某个 rank 持续成为慢 rank。

如果 GPU 利用率低且 DataLoader wait 明显偏高，先将其记录为瓶颈；本阶段不允许擅自改变 `num_workers`、prefetch、缓存或数据预处理。优化 DataLoader 必须另开配置版本，并对 A/B 两组同时应用。

### 4.5 Validation 计时

按 Stage C-A 冻结的真实验证流程：
- 使用 936 个样本的冻结 Validation manifest；
- 主验证报告排除 Monitor；
- Monitor 单独报告；
- 使用固定的 draw、tau、noise 和 mask；
- 不保存或覆盖正式预测结果；
- 输出完整 Validation wall time、每个样本平均耗时和后处理耗时。

若原验证流程会生成数组，写入本阶段独立目录；先估算空间并确认可用容量。

### 4.6 Checkpoint I/O 计时

使用一个临时 arm 的完整状态执行一次保存和恢复：
- 模型权重；
- optimizer；
- scheduler；
- global_step；
- epoch / sampler epoch；
- 每 rank RNG；
- 配置与 manifest 哈希。

记录：
- checkpoint 文件大小；
- 保存 wall time；
- 读取/恢复 wall time；
- 恢复后模型参数哈希；
- optimizer / scheduler / RNG 状态检查；
- 四个 rank 的状态一致性。

临时 Checkpoint 保留至本轮结果审阅完成，不自动清理。

### 4.7 Stage C-B 硬预算与停止条件

建议本次 GPU benchmark 总 wall-clock 上限仍设为 1800 秒（30 分钟），四卡预留上限为 2 GPU-hours。

达到以下任一条件即停止：
- 总 wall-clock 达到 1800 秒；
- 任一 rank NaN / Inf；
- NCCL error、hang 或 rank 不一致；
- OOM；
- 数据样本 ID、noise 或 tau 不一致；
- 正式 Checkpoint SHA-256 发生变化；
- 写入正式训练目录；
- 发现 Validation 协议与冻结配置不一致。

不自动延长预算，不自动降低 Batch，不自动切换设备。停止后保留日志和临时现场，提交部分完成报告并标注 BLOCKED / PARTIAL。

---

## 5. Stage C-C：正式训练时间与 GPU-hours 估算

### 5.1 估算公式

对每个 arm 单独估算：

\[
T_{\mathrm{arm}} =
T_{\mathrm{startup}} +
U \cdot t_{\mathrm{step}} +
N_{\mathrm{val}}\cdot T_{\mathrm{val}} +
N_{\mathrm{ckpt}}\cdot T_{\mathrm{save}} +
T_{\mathrm{resume}} +
T_{\mathrm{shutdown}}
\]

其中：
- \(U\)：该 arm 计划的 successful optimizer updates；
- \(t_{\mathrm{step}}\)：以 50 个 timed global step 的稳定统计为依据；
- \(N_{\mathrm{val}}\)：正式训练期间验证次数；
- \(T_{\mathrm{val}}\)：一次完整 Validation wall time；
- \(N_{\mathrm{ckpt}}\)：计划保存的 Checkpoint 次数；
- \(T_{\mathrm{save}}\)：单次完整 Checkpoint 保存时间。

两组顺序运行：

\[
T_{\mathrm{total}} = T_{\mathrm{Scratch}} + T_{\mathrm{Pretrained}} + T_{\mathrm{shared\ overhead}}
\]

四卡 GPU-hours：

\[
GPU\text{-}hours = 4 \times \frac{T_{\mathrm{total,seconds}}}{3600}
\]

最终预算建议在实测总时间上增加 20% 资源余量；该余量必须明确列出，不得隐藏在 step time 中。

### 5.2 Update 数与 Epoch 换算

Train=4296、Global Batch=4 时，若每 epoch 完整遍历一次且无样本丢弃，则约 1074 个 global update / epoch。

预算报告至少列出 500、1000、2000、5000 updates / arm 的敏感性情景。这些仅用于展示耗时随 Update 数变化的关系，**不是预先批准的训练终点，也不是模型收敛结论**。

| 每组 Updates | 约合 Epoch | 预算用途 |
|---:|---:|---|
| 500 | 0.47 | 短预算情景 |
| 1000 | 0.93 | 约一个 epoch 情景 |
| 2000 | 1.86 | 约两个 epoch 情景 |
| 5000 | 4.66 | 中等训练长度情景 |

正式 Update 数必须结合训练曲线、Validation 频率、模型收敛和过拟合风险另行确定，不能只根据 GPU 能跑多久来选择。

### 5.3 预算输出表

必须分别列出 Scratch、Pretrained 和两组总计：

| 字段 | Scratch | Pretrained | 合计 |
|---|---:|---:|---:|
| Updates | 待冻结 | 待冻结 | 两组之和 |
| Median step time | 实测 | 实测 | — |
| P90 step time | 实测 | 实测 | — |
| Validation 次数 | 待冻结 | 待冻结 | 两组之和 |
| Validation 总时间 | 估算 | 估算 | 合计 |
| Checkpoint I/O | 估算 | 估算 | 合计 |
| Wall-clock | 估算 | 估算 | 合计 |
| GPU-hours | 4 × wall-clock | 4 × wall-clock | 总计 |
| 20% 余量 | 单列 | 单列 | 单列 |

### 5.4 训练 Update 数不能由吞吐测试单独决定

吞吐测试只能回答资源成本，不能回答模型需要训练多少步才能学会恢复细小微血管。

正式训练终点还必须结合：
- epsilon MSE 随 Update 的变化；
- 不同 tau 的误差与幅度校准；
- 未观测区域的 mean bias、std ratio / RMS ratio；
- 强梯度未观测代理区域的误差；
- patch 与 source_group 两级统计；
- Monitor 独立结果；
- 预注册的停止和发散标准。

强梯度代理仍不是人工血管标签。任何“恢复了真实细小血管”的结论，仍需独立结构证据支持。

---

## 6. Stage C-D：预算决策与正式训练授权申请

Stage C-A 与 Stage C-B 全部通过后，生成一份预算决策报告，至少包含：

1. 当前四卡设备与 UUID 映射；
2. 真实 Train DataLoader 的耗时分解；
3. Scratch / Pretrained 两组各自的 step time 分布；
4. 完整 Validation 耗时；
5. Checkpoint 保存/恢复耗时与文件大小；
6. 500 / 1000 / 2000 / 5000 updates 情景预算；
7. 20% 余量后的两组总 wall-clock 和 GPU-hours；
8. 当前建议的候选训练 Update 数及其依据；
9. 尚未解决的性能瓶颈；
10. 正式训练停止条件；
11. 正式 Checkpoint 哈希前后核验；
12. 本阶段所有临时资产及其保留位置。

报告提交后必须停止，等待用户审阅。只有用户另外批准正式训练，才可进入：
- R4C-D：Scratch 四卡 DDP 正式训练；
- R4C-E：Synthetic Pretrained 四卡 DDP 正式训练。

正式训练启动前，仍需冻结两组完全匹配的 Update 数、Validation schedule、Checkpoint schedule、Stop criteria、wall-clock 和 GPU-hour caps。

---

## 7. Codex 当前执行清单

### 现在可以执行
1. 创建全新的 R4C-C 工作目录。
2. 只读读取 `R4C_smoke_final_report.md`、`local_delivery_check.json` 和 `R4B2_R4C_DDP_candidate.json`。
3. 核验 Train / Validation manifest 和正式 Checkpoint 哈希。
4. 只读刷新四卡 inventory。
5. 审计真实 Train DataLoader、DistributedSampler 与 Validation 工作量。
6. 生成 Stage C-A 报告和 GPU benchmark 授权申请。

### 当前不得执行
1. 不启动真实数据 GPU Forward / Backward。
2. 不执行任何真实数据 optimizer.step。
3. 不执行正式 Scratch / Pretrained 训练。
4. 不修改模型、loss、OU schedule、数据划分或 sampler。
5. 不生成恢复图像或 K16 逆向采样。
6. 不删除、移动或覆盖 R3、R3A、R4B、R4B2、R4C-B 历史资产。
7. 不自动清理 `disposable_step001.pt`。

### 建议交付文件

```text
R4C_C_train_manifest_hash.json
R4C_C_validation_manifest_hash.json
R4C_C_checkpoint_hash_audit.json
R4C_C_gpu_inventory.json
R4C_C_rank_device_map.csv
R4C_C_dataloader_config_audit.md
R4C_C_sampler_coverage_audit.csv
R4C_C_validation_workload_freeze.json
R4C_C_code_config_hash_manifest.json
R4C_C_stageA_decision.md
R4C_C_gpu_benchmark_authorization_request.md
```

若后续 GPU benchmark 获得单独授权，再追加：

```text
R4C_C_train_dataloader_timing.csv
R4C_C_AB_step_timing.csv
R4C_C_validation_timing.csv
R4C_C_checkpoint_io_timing.csv
R4C_C_gpu_memory.csv
R4C_C_budget_scenarios.csv
R4C_C_final_budget_recommendation.md
deliverables_manifest.json
```

**不要生成图片、PDF 图集或绘图脚本。本阶段以可复核的 CSV、JSON 和 Markdown 证据为主。**

---

**最终原则：R4C-B 证明四卡 DDP 工程链路可用；R4C-C 必须证明真实 PAM 训练数据、正式模型、验证和 Checkpoint I/O 的端到端成本。只有测得可靠吞吐并冻结两组匹配预算，才值得启动正式训练。**
