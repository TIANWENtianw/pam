# P25.1-R4C-C1：真实 Route A DDP 训练入口、共享 Noise/Tau 与实时 Validation 冻结任务书

**Codex 服务器端执行版｜V1.0｜2026-11-20**

> **当前判定：R4C-C Stage A = BLOCKED。**
>
> CPU 资产核验、正式 Checkpoint CPU 加载、FrozenTrain CPU sampler 分片、四卡 inventory 和盘空间核验已完成；真实数据 GPU Forward、Backward、optimizer.step 均为 0。
>
> **本文件不是 GPU Benchmark 授权，也不是正式训练授权。** 本阶段只允许进行代码审计、独立入口实现、CPU/合成 fixture 测试和配置冻结。禁止真实 PAM 数据 GPU Forward / Backward / optimizer.step。完成后必须提交报告并停止，等待用户单独批准 R4C-C-B GPU Benchmark。

---

## 0. 本轮工作结论

本轮上传的 `R4C_C_stageA_decision.md` 和 `R4C_C_validation_workload_freeze.json` 表明，Stage A 不能进入 C-B。阻断不是 GPU 数量或 NCCL，而是缺少可审计、可冻结的真实 Route A 四卡训练与验证链路。

### 0.1 已完成项目

| 项目 | 当前结果 |
|---|---|
| 资产与正式 Checkpoint CPU 核验 | 完成 |
| 真实 FrozenTrain CPU sampler 分片 | 完成 |
| 四卡 inventory | 完成 |
| 磁盘空间核验 | 完成 |
| 真实数据 GPU Forward | 0 |
| 真实数据 GPU Backward | 0 |
| 真实数据 optimizer.step | 0 |

### 0.2 当前三个工程阻断点

1. **真实 Route A DDP 训练入口缺失。** 历史 Route A 真实训练入口是单卡；现有四卡训练代码只有 Stage B 临时 fixture 流程，不能直接当作真实训练入口。
2. **A/B 共享 Noise/Tau 实现尚未冻结。** 需要明确如何按 global sample ID 和 successful update 预先确定噪声与时间，并保证 Scratch / Synthetic Pretrained 完全匹配。
3. **实时 DDP Validation 入口缺失。** 现有 R4B 诊断脚本会加载历史两组权重，不接受当前正在 benchmark 的 live DDP model；旧 ResidualPrior 验证入口包含 K16 逆向和稠密数组落盘，不符合本阶段范围。

**上述三项必须全部解决，才能申请 C-B。** 不能只修 Validation 就宣称 Stage A 通过。

---

## 1. 本任务目标

在独立的新工作目录中，完成以下三个可复核组件：

- `Route A` 真实训练逻辑的四卡 DDP 包装入口；
- Scratch / Synthetic Pretrained 共用、可复现的 Noise/Tau 生成与预提交清单；
- 接收 live model、不重新加载历史权重的 DDP Validation callable。

目标是让后续 C-B 可以在同一套真实入口上测量：
- DataLoader；
- Forward / Backward / optimizer.step；
- DDP 通信；
- 完整 Validation；
- Checkpoint save / resume。

本任务不判断模型恢复质量，不调整网络或算法。

---

## 2. 保护范围与禁止事项

### 2.1 必须只在独立目录工作

建议目录：

```text
/data1/tw/xishu/PAM_Training/experiments/
P25_1R4C_C1_ddp_entrypoint_freeze_<date>/
```

- 不直接修改历史 P25.0、P25.1、R3、R3A、R4A、R4B、R4B2、R4C-B 文件。
- 不覆盖任何历史训练入口或验证脚本。
- 如需复用历史逻辑，复制或提取到新目录，并记录源文件路径与 SHA-256。
- 所有新代码、配置、测试和日志均写入本次独立目录。
- 不删除、移动或清理历史 Checkpoint、Smoke 文件及 `disposable_step001.pt`。

### 2.2 本阶段禁止

- 不启动真实 PAM 数据 GPU Forward / Backward；
- 不执行真实 PAM 数据 optimizer.step；
- 不启动 Scratch / Pretrained 正式训练；
- 不执行 10+50 步真实 GPU Benchmark；
- 不运行 K16、逆向 SDE 或图像恢复；
- 不生成稠密预测数组、图像或 PDF；
- 不修改模型结构、OU schedule、epsilon MSE、数据划分、mask 或预处理；
- 不自行变更训练 seed、Noise/Tau 分布或验证节点；
- 不因实现方便而缩短验证工作量。

允许 CPU 代码审计、CPU sampler 检查、CPU 合成 fixture、静态类型/接口测试、代码哈希和配置冻结。

---

## 3. 冻结的基础训练配置

沿用 `R4B2_R4C_DDP_candidate.json`，不在本任务中重新选择：

| 项目 | 冻结候选 |
|---|---|
| 模型路线 | Frozen P25.1 Route A |
| World Size | 4 |
| Global Batch | 4 |
| Local Batch | 1 |
| Gradient Accumulation | 1 |
| Precision | FP32 |
| TF32 | Off |
| Objective | unchanged continuous OU epsilon MSE |
| Sampler | DistributedSampler，seed=777，shuffle=True，按 epoch 调用 set_epoch |
| Train 样本数 | 4296 |
| 每 epoch global update | 1074（需用实际 sampler 再核验） |
| A 组 | Scratch_R3_Update000 |
| B 组 | Synthetic_Pretrained_R3A_Update500 |
| A/B 优化器 | 每组重新初始化相同配置 AdamW 与 Scheduler |
| B 组初始化 | 只加载模型权重，不加载 Synthetic AdamW moments |

### 3.1 Train manifest

```text
/data1/tw/xishu/PAM_Training/experiments/
P25_0_full_model_interface_data_freeze_audit_20261118/
train_oof12k_manifest_frozen.csv
```

SHA-256：

```text
21fdd04c9f5d11d41d5a6b3d1b4443100db9330a84472b490b705ec5a8cf10b6
```

4296 个样本、157 个 source_group。继续沿用已完成的 CPU sampler 审计结果；本任务重新读取并核对哈希，但不得改动 manifest。

### 3.2 A/B 对照规则

- 两组顺序执行，不并行拆分成两个双卡任务。
- 使用相同四张 GPU、同一 Rank/UUID 映射规则。
- 每组重新初始化相同配置的 AdamW / Scheduler。
- 两组按同一 global sample 顺序、同一 Noise、同一 Tau 规则。
- 每个 global update 的 4 个样本及 Noise/Tau 必须可追溯。
- 任何无法证明 A/B 匹配的随机项都必须在启动前报告，不允许事后解释为“随机波动”。

---

## 4. 工程任务 A：冻结真实 Route A DDP 训练入口

### 4.1 先审计，不要直接重写

从真实 Route A 单卡入口逐项定位并记录：
1. 模型构造和初始化；
2. Train Dataset / DataLoader；
3. 输入张量顺序、shape、dtype 和单位；
4. 连续 OU 时间 Tau 的生成与时钟转换；
5. Gaussian noise 的生成；
6. x_tau 构造；
7. epsilon prediction；
8. unweighted mean BCHW epsilon MSE；
9. AdamW 配置；
10. Scheduler 更新时机；
11. global_step / successful update 计数；
12. Checkpoint 保存与恢复字段；
13. RNG / sampler 状态。

输出 `R4C_C1_routeA_single_gpu_audit.md` 和逐文件 SHA 清单。

### 4.2 独立 DDP 入口要求

新入口必须满足：

- `torchrun` 启动，一个进程对应一张 GPU；
- 运行前刷新设备 inventory，并冻结 UUID → Rank 映射；
- 每个 rank 的 Local Batch=1；
- Global Batch=4；
- Gradient Accumulation=1；
- FP32、TF32 Off；
- DDP 参数梯度同步；
- 每个 epoch 的 sampler 调用 `set_epoch(epoch)`；
- global_step 只在一次全局成功 optimizer update 后增加；
- NaN/Inf、OOM、NCCL error、rank 不一致立即停止；
- 正式初始化权重只读加载；
- A/B 各自新建 AdamW 和 Scheduler；
- Checkpoint 写入独立临时目录，禁止写入历史正式目录。

### 4.3 Loss 与梯度缩放必须核验

原始目标是 unweighted mean BCHW epsilon MSE。若每个 rank 的 local batch=1，则 DDP 平均梯度必须等价于 global batch=4 的全局均值梯度。

必须在 CPU 合成 fixture 上对比：
- 单进程 B=4 的 loss / gradients；
- 四 rank、每 rank B=1 的 DDP 等价逻辑（若 CPU 环境支持多进程 Gloo，则运行多进程测试）；
- 梯度相对误差、参数更新相对误差；
- optimizer step 前后 global_step；
- scheduler 是否只更新一次。

不得为了“看起来一致”额外乘除 world_size。若实现与单卡 global batch=4 不一致，标记 BLOCKED。

### 4.4 训练入口验收

| 检查 | 通过标准 |
|---|---|
| 模型结构 | 与 Route A 原模型一致 |
| 输入顺序/shape | 与原入口逐项一致 |
| Loss | 与原 unweighted mean BCHW epsilon MSE 一致 |
| Precision | FP32，TF32 Off |
| Global Batch | 4 |
| Optimizer/Scheduler | 配置及更新时机一致 |
| A/B 初始化 | 只加载各自模型权重 |
| 正式权重 | SHA 前后不变 |
| 历史代码 | 无修改 |
| 真实数据 GPU 更新 | 仍为 0 |

---

## 5. 工程任务 B：冻结 A/B 共享 Noise/Tau

Stage A 明确指出需要冻结共享 Noise/Tau 实现。不能仅写“同 seed”，必须落实到每个 global sample 和 successful update。

### 5.1 必须先提取现有 Route A 定义

逐项读取原始单卡训练代码：
- Tau 的分布与取值范围；
- Tau 是否按 sample 采样；
- Gaussian noise 的 dtype、shape、生成器；
- Noise 与 Tau 是否独立；
- 随机数是在 CPU 还是 GPU 生成；
- RNG 与 DataLoader worker 的关系；
- 恢复 checkpoint 后如何恢复 RNG；
- 是否存在不同 rank 共享/重复随机流的风险。

若现有定义不能保证 A/B 可复现，先生成 `R4C_C1_noise_tau_policy_proposal.json`，写明差异和候选规则，**停止等待用户批准**。不得自行选择新 seed 或改变原分布。

### 5.2 预提交清单

批准后再建立 immutable manifest。至少包括：

| 字段 | 说明 |
|---|---|
| arm-independent global_update | A/B 共用更新序号 |
| epoch | 训练 epoch |
| global_batch_position | 全局 batch 序号 |
| sample_id | 样本唯一 ID |
| source_group | 来源组 |
| tau | 连续时间 |
| noise_seed / noise_key | 可重建的随机标识 |
| noise_sha256 | 实际 float32 Noise 字节哈希 |
| x_tau_sha256 | 构造后状态哈希 |
| generator / dtype | RNG 与数值类型 |
| config_sha256 | 配置版本 |

要求：
- Scratch / Pretrained 的对应 global update、sample_id、tau、noise_sha256 完全一致；
- 记录 warm-up 和 timed updates；
- checkpoint 恢复后不能重用已消耗的随机项；
- 任何无法复现的随机项均阻断 C-B。

### 5.3 训练 Noise/Tau 与 Validation Noise 必须分开管理

训练 Noise/Tau 使用 Route A 训练策略，不得擅自套用 R4B 前向诊断的 seed。

R4B Validation 的 noise 方案是独立冻结资产，详见下一节。不得将两者混为一套随机策略。

---

## 6. 工程任务 C：冻结实时 DDP Validation callable

### 6.1 入口必须接收 live model

新接口可采用如下设计（仅为接口草案，具体签名由代码审计后冻结）：

```python
evaluate_live_model(
    model=live_ddp_model,
    validation_manifest=frozen_manifest,
    arm_id=arm_id,
    rank=rank,
    world_size=world_size,
    output_dir=isolated_output_dir,
    frozen_eval_config=frozen_config,
)
```

必须满足：
- 输入是当前 benchmark 进程内的 live model；
- 不从磁盘重新加载 R3 Update000 或 R3A Update500；
- 不重建另一份模型来代替 live model；
- 进入 eval / inference mode；
- 验证完成后恢复训练模式状态；
- 不执行 backward 或 optimizer.step；
- 验证前后参数与 buffer 哈希不变；
- 不改变训练 RNG 状态；
- A/B 使用相同验证配置、样本、Noise、Tau 和 mask。

### 6.2 必须原样继承的 R4B Validation 工作量

| 项目 | 冻结值 |
|---|---:|
| Validation 总样本 | 936 |
| Main（排除 Monitor） | 897 |
| Monitor（单独报告） | 39 |
| Draws per sample | 1 |
| Tau 节点 | 5 |
| Sample-level forward / arm | 4680 |
| 两组历史 sample-level forward | 9360 |
| 两组历史 batch calls | 2350 |
| 历史 R4B Mask SHA-256 | `ab723f966eefd5853133f808cb02a265583a4138cf6c634238f8e8228b766ed3` |

### 6.3 五个 Tau 节点

必须使用冻结 JSON 中的原值，不得重新采样或四舍五入后参与计算。

| Index | Tau | Model time | a | b |
|---:|---:|---:|---:|---:|
| 39 | 0.5266504804455696 | 9.939957618713379 | 0.5905798190861163 | 0.15823122152450467 |
| 59 | 1.564545297416835 | 29.529098510742188 | 0.2091831076511956 | 0.19174048801258947 |
| 73 | 2.6503434021574845 | 50.022361755371094 | 0.07062695544673256 | 0.19558878403425164 |
| 84 | 3.6687111874897615 | 69.24295043945312 | 0.025509325507646154 | 0.19601462435457917 |
| 95 | 4.77918279257154 | 90.201904296875 | 0.008402863044522414 | 0.19607150888688576 |

**注意：** 五个节点的所有系数仍须以原始冻结 JSON 的数值为准，并在配置冻结时核对 SHA-256。

### 6.4 R4B Validation Noise 冻结规则

- NumPy 版本：1.26.4；
- Generator：PCG64；
- 采样：`standard_normal`；
- dtype：float32；
- base seed：20261119；
- key：`SHA256(P25_1R4B/v1|base_seed|sample_id)`，取 first64 little modulo \(2^{63}\)；
- 同一 patch 的一份 Noise 在 A/B 和五个 Tau 之间共享；
- Noise 规则与训练 Noise/Tau 独立。

必须逐样本验证 Noise SHA、x_tau SHA 与历史 R4B 规则一致。

### 6.5 DDP Rank Dispatch 设计与验收

不得直接使用会自动补齐重复样本的默认 `DistributedSampler` 来评估 Validation，除非明确剔除 padding 并证明没有重复计入指标。

先审计 Route A 模型 `forward()` 是否包含分布式 collective、buffer broadcast 依赖或 batch-coupled 计算，再冻结以下一种方案：

**优先候选 A：DDP wrapper 等步数调度**
- 以 R4B 原始样本顺序和分组为基准；
- 每个 global batch 在四个 rank 上各分配一个样本；
- Main 与 Monitor 分开调度；
- 最后一个不完整 global batch 使用明确标记的 dummy slot；
- dummy 仅用于保持 rank 调用次数一致，绝不进入任何指标、样本数或 source_group 汇总；
- 所有 rank 在每个验证节点执行相同数量的 forward；
- 核对有效样本恰好 897 + 39，无重复、无漏样本。

**候选 B：同步权重后使用 unwrapped module 分片**
- 验证开始前逐 rank 核对 model 参数与 buffer 哈希一致；
- 使用 `model.module` 前，确认 forward 内无分布式 collective；
- 对 897 Main 与 39 Monitor 分别做无 padding 的 rank 分片；
- 各 rank 独立推理，最后由 rank 0 汇总；
- 仅在证明无 DDP 隐式同步、无跨样本耦合且结果等价后采用。

Codex 必须根据实际模型代码、DDP 设置和 CPU fixture 测试结果选择，不得只凭经验指定。若两种方式都无法通过，BLOCKED。

### 6.6 指标、聚合和写入范围

- 五个区域的精确定义必须从原始 `p251r4b_forward.py` 和其依赖代码中提取，逐字记录到配置；不得自行命名或重算定义。
- 复用 R4B epsilon metrics 的既有实现。
- 保留 tensor/array 哈希。
- 每个 patch 先统计，再按 source_group 内平均 patch，最后 source_group 等权平均。
- Main 897 和 Monitor 39 分开报告。
- 不保留 dense predictions。
- 不生成 NPZ 大数组、图像、PDF 或图集。
- 只输出 CSV、JSON 和简短 Markdown。
- 所有输出写入独立目录，不覆盖 R4B 历史结果。

旧 `p251_evaluate.py` 的 monitor 入口包含 K16 且写入 dense arrays，明确不兼容本阶段，禁止复用其执行路径。

---

## 7. CPU / 合成 Fixture 测试

本节允许执行，不涉及真实 PAM GPU 计算。

### 7.1 Train DDP 逻辑测试
- CPU 模型结构与参数映射；
- synthetic tensor 输入 shape / dtype；
- loss reduction；
- 单进程 global batch4 与四 rank local batch1 的梯度等价；
- optimizer / scheduler update 计数；
- sampler 无重复、无遗漏；
- checkpoint 状态字段完整；
- RNG / sampler resume 一致。

### 7.2 Validation callable 测试
- 使用 synthetic fixture model，不加载真实 PAM 权重；
- 验证入口接收 live model；
- 验证入口不调用 `torch.load` / `load_state_dict` 加载历史 A/B 权重；
- Main / Monitor 计数与分组正确；
- 五节点调用次数正确；
- 每 rank 任务分配一致；
- dummy slot 不进入统计；
- 每个有效 sample 恰好出现一次；
- Noise/Tau fixture 在 A/B 与各节点间一致；
- 五区域指标接口与 R4B 实现一致；
- per-patch / source_group 汇总复核；
- 参数、buffer 和 RNG 前后哈希一致；
- 无 K16、无 inverse SDE、无 dense array 输出。

### 7.3 真实代码入口静态审计
- 新 DDP runner 与真实 Route A 模型代码的导入关系清楚；
- 不包含隐式单卡 fallback；
- 不硬编码 GPU0；
- Rank / UUID 映射从运行时 inventory 获取；
- 任何异常均全 rank 可退出，不留下挂起进程；
- 所有新代码有 SHA-256。

**CPU / synthetic fixture PASS 不能被表述为真实 PAM GPU Forward PASS。**

---

## 8. 交付文件

建议输出：

```text
R4C_C1_routeA_single_gpu_audit.md
R4C_C1_routeA_ddp_entrypoint.py
R4C_C1_train_config_frozen.json
R4C_C1_train_noise_tau_policy_audit.md
R4C_C1_train_noise_tau_policy_proposal.json
R4C_C1_train_noise_tau_fixture.csv
R4C_C1_validation_callable.py
R4C_C1_validation_config_frozen.json
R4C_C1_validation_rank_dispatch_audit.md
R4C_C1_validation_metric_mapping.json
R4C_C1_cpu_fixture_test_report.md
R4C_C1_ddp_gradient_equivalence.json
R4C_C1_checkpoint_resume_fixture_audit.json
R4C_C1_code_config_hash_manifest.json
R4C_C1_stageA_blocker_resolution_report.md
R4C_C1_C_B_authorization_request.md
```

若某项不适用，写明原因并标记 SKIPPED；不得用空文件伪装完成。

---

## 9. Stage A 解除阻断的验收条件

| Gate | 必须达到 |
|---|---|
| G1 | 真实 Route A DDP 入口完成静态审计与 CPU fixture 测试 |
| G2 | 单卡 B=4 与四 rank local B=1 的 loss/gradient 等价 |
| G3 | A/B 共享 Noise/Tau 策略冻结，或明确提交待批准提案 |
| G4 | Validation callable 接受 live DDP model，不重新加载历史 A/B 权重 |
| G5 | 936 样本、897 Main、39 Monitor 的 rank dispatch 无漏无重 |
| G6 | 五 Tau 节点、Noise、mask、五区域指标与 R4B 原实现一致 |
| G7 | source_group 等权聚合与写入范围冻结 |
| G8 | 无 K16、无逆向采样、无 dense arrays |
| G9 | 正式历史权重与历史文件无修改 |
| G10 | 新代码、配置、测试和证据哈希齐全 |

全部 PASS 后，Stage A 才能标记为 `READY_FOR_C_B_AUTHORIZATION`。如果 Noise/Tau policy 需要用户选择，或任何关键 Gate 未通过，仍然 BLOCKED。

---

## 10. 下一阶段授权边界

本任务完成后，只提交 C-B 授权申请，不自动执行：

**R4C-C-B 真实数据 GPU Benchmark（待另行授权）**
- 四卡 DDP；
- FP32、TF32 Off；
- Global Batch=4、Local Batch=1；
- 每组 10 warm-up + 50 timed global steps；
- Scratch 与 Pretrained 顺序执行；
- 完整 Validation 按冻结协议执行；
- 临时 Checkpoint save / resume；
- 原建议资源上限 1800 秒 wall-clock、2 GPU-hours。

本文件不批准上述 GPU 运行，更不批准正式训练。

---

## 11. Codex 最终执行指令

1. 先读取 Stage A 决策报告、Validation workload freeze、R4B 决策报告、R4B2 强梯度代理复核和原始 Route A 单卡训练入口。
2. 记录每个被复用文件的实际路径与 SHA-256。
3. 只在新的 R4C-C1 独立目录建立 DDP 入口、共享 Noise/Tau 方案和 live-model Validation callable。
4. 只执行 CPU / synthetic fixture 测试，不使用真实 PAM 数据进行 GPU 计算。
5. 所有历史文件保持原样；正式权重哈希前后必须一致。
6. 输出完整 Gate 表、失败项、未解决项和 C-B 授权申请。
7. **执行完毕立即停止，等待用户审阅与单独授权。**

**最终原则：先把真实 Route A 的训练入口、随机过程和验证入口冻结成同一套可审计协议，再测 GPU 吞吐。不要为了尽快得到一个 step/s 数字，而在训练路径和验证路径尚未统一时提前消耗真实数据 GPU 预算。**
