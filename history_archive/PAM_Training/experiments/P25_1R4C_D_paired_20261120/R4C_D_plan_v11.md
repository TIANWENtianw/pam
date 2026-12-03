# P25.1-R4C-D：Scratch / Synthetic Pretrained 四卡配对训练计划与预算修订版

**Codex 执行计划版｜V1.1｜2026-11-20**

> **修订说明：** 本版本替代 V1.0 中“每组首轮最多 2000 Updates”的预算建议。根据 R4C-C-B 实测吞吐，建议将首轮目标提高至 **每组 10000 successful updates**，并预留有条件扩展至 **每组累计 20000 updates** 的资源空间。
>
> **当前状态：仅修订训练计划与资源预算，不构成正式训练授权。** Codex 仍须先完成 D0 启动前审计并提交最终配置。只有用户明确批准后，才能在真实 PAM 数据上执行 Forward / Backward / optimizer.step。

---

## 1. R4C-C-B 实测基准

依据本轮 `R4C_C_final_budget_recommendation.md` 与 `R4C_C_budget_scenarios.csv`：

| 指标 | Scratch | Synthetic Pretrained |
|---|---:|---:|
| Timed global steps | 50 | 50 |
| Median step | 0.2281 s | 0.2227 s |
| P90 step | 0.2292 s | 0.2285 s |
| P95 step | 0.2359 s | 0.2294 s |
| 完整 Validation（936 张） | 68.06 s | 67.02 s |

其他实测：
- 四卡 Benchmark 窗口：206.58 秒；
- Benchmark 预留：0.2295 GPU-hours；
- Scratch 代表 Checkpoint：920,148,370 bytes；
- Checkpoint 保存：11.98 秒；
- Checkpoint 恢复：3.63 秒；
- 两份正式权重哈希一致：True；
- 正式训练更新：0。

**解释限制：** step time 统计来自每组 50 个 timed global steps，不能保证长时间运行完全相同。Checkpoint 保存/恢复只有代表性测量。因此本版本改用 P90 step time，并将资源余量提高到 25%，同时设置硬预算上限。

---

## 2. 修订后的训练规模建议

Train manifest 有 4296 个样本，Global Batch=4。若 sampler 每个 epoch 无重复、无漏样本，则每个完整 Epoch 对应：

\[
4296 / 4 = 1074 \text{ global updates}
\]

| 每组累计 Updates | 约合 Epoch | 两组总 Updates |
|---:|---:|---:|
| 5000 | 4.66 | 10000 |
| **10000** | **9.31** | **20000** |
| 15000 | 13.97 | 30000 |
| 20000 | 18.62 | 40000 |

### 推荐策略：分阶段提高预算

- **第一阶段目标：每组 10000 Updates。**
- 在每组 5000 Updates 时进行一次中期决策，但两组必须保持配对预算。
- 若两组都稳定、指标仍有改善且没有关键区域系统性退化，继续到每组 10000 Updates。
- 到 10000 Updates 后，再决定是否扩展至 15000 或 20000。
- **20000 Updates / Arm 是本轮规划上限，不是自动训练目标。**
- 任何扩展都必须依据训练曲线、冻结 Validation 指标和结构代理指标，并另行确认资源授权。

不建议一开始就把 20000 Updates 设成必达终点。先把 10000 作为正式首轮目标，避免在指标已经停滞或局部结构退化时继续消耗 GPU。

---

## 3. 修订后的 GPU 预算

### 3.1 预算计算口径

相较 V1.0，本版使用更保守的估算方式：

1. 训练 step 使用实测 **P90**，不再使用 Median；
2. 每组每 500 successful updates 执行一次完整 Validation；
3. 每组每 500 successful updates 保存一次 Checkpoint；
4. 每组另计一次代表性 Checkpoint 恢复；
5. Validation 使用每组实测耗时；
6. Checkpoint save 使用实测 11.98 秒；恢复使用 3.63 秒；
7. 在基础估算上增加 **25% 资源余量**；
8. Scratch 与 Pretrained 顺序运行，不能把两个 arm 的 wall-clock 当作并行时间。

### 3.2 预算情景

| 每组累计 Updates | 每组 Epoch | 两组总 Wall Clock（含25%余量） | 四卡 GPU-hours（含25%余量） |
|---:|---:|---:|---:|
| 5000 | 4.66 | 约 81.5 分钟 | 约 5.43 |
| **10000** | **9.31** | **约 162.3 分钟** | **约 10.82** |
| 15000 | 13.97 | 约 243.1 分钟 | 约 16.21 |
| 20000 | 18.62 | 约 323.9 分钟 | 约 21.60 |

以上为基于当前 Benchmark 的规划估算，不是运行时间保证。长时间运行时如 GPU 被其他任务占用、I/O 抖动或验证耗时增加，应以实际资源监控和硬上限为准。

### 3.3 建议预算上限

| 预算层级 | 资源上限 | 对应规划 |
|---|---:|---|
| 首轮 10000 / Arm | **12 GPU-hours** | 约 3 小时四卡 wall-clock |
| 累计扩展至 20000 / Arm | **24 GPU-hours** | 约 6 小时四卡 wall-clock |

建议：
- 首轮先按 12 GPU-hours 申请；
- 另外预留最多 12 GPU-hours 作为后续扩展空间；
- 10k 结果审阅通过后，才申请扩展；
- 24 GPU-hours 是两组累计的总硬上限，不是每组各 24 GPU-hours；
- 不得因为剩余预算尚有余额就自动延长训练。

---

## 4. 训练执行与检查节点

两组均按相同的累计 Update 节点执行：

| 节点 | 每组累计 Updates | 每组约 Epoch | 动作 |
|---|---:|---:|---|
| D0 | 0 | 0 | 启动前审计、哈希与配置冻结 |
| D1 | 500 | 0.47 | Validation + Checkpoint |
| D2 | 1000 | 0.93 | Validation + Checkpoint |
| D3 | 2000 | 1.86 | Validation + Checkpoint |
| D4 | 3000 | 2.79 | Validation + Checkpoint |
| D5 | 4000 | 3.72 | Validation + Checkpoint |
| D6 | 5000 | 4.66 | Validation + Checkpoint + 中期审阅 |
| D7 | 6000–9000 | 5.59–8.38 | 每 500 Updates 验证并保存 |
| D8 | 10000 | 9.31 | Validation + Checkpoint + 首轮结项审阅 |

如果获准扩展：
- 10000 → 15000：每 500 Updates 继续验证和保存；
- 15000 → 20000：每 500 Updates 继续验证和保存；
- 15000 / 20000 节点均需单独审阅，不自动越过。

Scratch 完成后再执行 Synthetic Pretrained，或按预先冻结的配对方案执行；两组必须有相同的 Update 终点、验证节点、Noise/Tau 对应关系和 Checkpoint 规则。

---

## 5. A/B 配对训练配置不变

除预算外，V1.0 中的训练配置与科学约束全部保留：

| 项目 | 冻结候选 |
|---|---|
| GPU | 4 卡 DDP，一卡一进程 |
| Precision | FP32 |
| TF32 | Off |
| World Size | 4 |
| Local Batch | 1 |
| Global Batch | 4 |
| Gradient Accumulation | 1 |
| Objective | 原始 continuous OU epsilon MSE，不修改 |
| Train manifest | 冻结的 4296 样本 OOF Train manifest |
| Sampler | DistributedSampler，seed=777，按 epoch 调用 set_epoch |
| A 组 | Scratch_R3_Update000 |
| B 组 | Synthetic_Pretrained_R3A_Update500 |
| Optimizer | 每组重新初始化相同配置 AdamW |
| Scheduler | 每组按相同规则重新初始化 |
| B 组初始化 | 只加载模型权重，不加载 Synthetic AdamW moments |

必须在启动前确认：
- Train manifest SHA-256；
- 模型代码与初始权重 SHA-256；
- 四卡 UUID / Rank 映射；
- A/B 共享 Noise/Tau manifest；
- sampler 无重复、无遗漏；
- Validation callable 与配置哈希；
- Checkpoint 保存、恢复、RNG 和 sampler 状态。

若任一关键项尚未冻结，停止在 D0，不得启动训练。

---

## 6. Validation 与科研判定原则

每组每 500 Updates 执行一次冻结 Validation：

- 936 个样本；
- 897 Main 与 39 Monitor 分开统计；
- 5 个连续 OU Tau 节点；
- 每样本 1 份固定 Gaussian Noise；
- 五区域 epsilon 指标；
- per-patch 统计；
- source_group 内先平均 patch，再 source_group 等权平均；
- Main / Monitor 分开报告；
- 不保留 dense prediction arrays；
- 不运行 K16 逆向采样。

每个检查点关注：
1. Train epsilon MSE 趋势；
2. 五 Tau × 五区域 Validation epsilon MSE；
3. 未观测区域与已观测区域误差；
4. 强梯度代理区域误差；
5. mean bias、std ratio / RMS ratio 与相关性；
6. per-patch 和 source_group 等权汇总；
7. Main / Monitor 分开变化；
8. A/B 对应的 sample、Noise、Tau 和输入状态是否完全匹配。

**不要仅凭训练 Loss 下降或全图平均 MSE 下降就认定真实细小微血管已经恢复。** 强梯度代理不是人工血管标签；本轮训练也不等于最终逆向采样质量验证。

---

## 7. 停止与扩展规则

### 7.1 硬停止

出现任一情况，停止当前配对实验并保留现场：
- Loss、梯度、参数或输出出现 NaN / Inf；
- OOM、NCCL error、Rank 不一致或进程挂起；
- A/B 样本、Noise、Tau 配对关系不一致；
- successful update 计数与 sampler 位置不一致；
- Checkpoint 无法恢复或恢复状态不一致；
- 正式初始权重或历史冻结资产出现非预期变化；
- 超出用户批准的 wall-clock 或 GPU-hours 硬上限。

不得自动重启、自动降 Batch、自动切换 GPU 或扩大预算。

### 7.2 中期扩展判断

在 5000 和 10000 Updates 节点审阅：
- 若验证指标仍有一致、可解释的改善，且关键区域没有系统性退化，可继续下一阶段；
- 若多个连续检查点停滞，先分析原因，不自动延长；
- 若整体误差下降但未观测强梯度区域持续恶化，不能以整体 Loss 掩盖；
- 若 Scratch 与 Pretrained 差异不稳定，先核对 Noise/Tau、样本顺序和初始化状态；
- 任何单臂失败都不能通过只延长另一臂来维持“等预算 A/B”结论。

具体数值停止阈值必须沿用已冻结的实验判据；本文件不擅自新增阈值。

---

## 8. D0 启动前审计与授权边界

Codex 当前只可执行：
1. 读取 V1.1 与 R4C-C-B 报告；
2. 复核训练入口、Validation、Noise/Tau 和四卡配置；
3. 核验所有 manifest / checkpoint / code hash；
4. 生成 10k / Arm 资源预算回执；
5. 检查输出盘空间和预计 Checkpoint 容量；
6. 提交 `R4C_D1_prelaunch_audit.md` 与 `R4C_D1_authorization_request.md`。

**在用户另行明确批准前，禁止真实 PAM 数据 GPU Forward / Backward / optimizer.step。**

### 建议启动授权申请内容

- 首轮目标：每组最多 10000 successful updates；
- 四卡 DDP、FP32、TF32 Off；
- Global Batch=4，Local Batch=1；
- 每 500 Updates Validation + Checkpoint；
- Scratch 与 Synthetic Pretrained 使用相同预算与配对随机过程；
- 首轮 wall-clock 硬上限：约 3 小时；
- 首轮 GPU-hours 硬上限：12；
- 不含 K16 逆向采样；
- 10000 Updates 之后停止并提交结果；
- 不自动扩展到 15000 / 20000。

后续如申请扩展，累计总上限为 24 GPU-hours，最多 20000 Updates / Arm；必须基于首轮结果另行批准。

---

## 9. 最终建议

**将首轮正式训练规模从 2000 提高到 10000 Updates / Arm。**

这相当于每组约 9.31 个 Epoch，比原先 2000 Updates 的约 1.86 个 Epoch 更有机会观察训练趋势，同时仍控制在约 10.82 GPU-hours（含 25% 余量）的规划预算内。

将 20000 Updates / Arm 作为条件性累计上限，而不是第一轮必须完成的目标。这样既充分利用四张 GPU，也避免在没有验证证据时盲目长时间训练。

**当前状态：BUDGET_REVISED_PROPOSED_NOT_AUTHORIZED。**
