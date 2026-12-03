# P25.1-R4C-E1：六组 Checkpoint 的 K16 逆向采样与微血管结构恢复验证计划

**Codex 执行计划版｜V1.0｜2026-11-22**

> **当前阶段：** R4C-D 两组 10K 训练和 R4C-F1 四组 5K 配对训练均已完成。本阶段不新增训练、不更新模型参数，使用六份已冻结 Checkpoint 开展统一 K16 逆向采样验证。
>
> **状态：PROPOSED_NOT_AUTHORIZED。** Codex 可先做只读审计和 CPU 侧配置核查。真实 GPU K16 Pilot 与完整推理必须等待用户单独批准。本计划不授权任何训练、optimizer.step 或 Checkpoint 覆盖。

## 1. 本轮要回答的研究问题

**DC 约束在改善观测区域误差之后，是否真正改善了最终逆向恢复图像？Synthetic Pretrained 是否能在保留观测一致性的同时，更好地恢复未观测区域中的真实微血管细节？**

R4C-F1 的前向验证显示：
- Scratch 配对中，DC 使观测区 epsilon MAE 下降 7.4683%，epsilon MSE 下降 1.6137%；
- Pretrained 配对中，DC 使观测区 epsilon MAE 下降 4.9427%，epsilon MSE 下降 5.1884%；
- 两对比较的未观测区 epsilon MSE 分别上升约 0.0009% 和 0.0024%；
- 强梯度未观测区 epsilon MSE 分别上升约 0.0202% 和 0.0417%。

因此，前向指标不能证明 DC 改善了最终图像恢复。本轮必须通过相同设置下的 K16 逆向采样直接检验。

## 2. 六份模型权重与冻结身份

六个模型均为已完成训练的 Checkpoint。必须只读加载，禁止覆盖或重新保存到原始目录。

| 编号 | 来源 | 训练路径（省略公共根目录） | SHA-256 |
|---|---|---|---|
| E-A | R4C-D Scratch 10K | `scratch/update_10000/checkpoint.pt` | `2c09b9e9fb78dd616cfa6c7c5f4c904a664c9e5a892b1be9839e4194d3a1d352` |
| E-B | R4C-D Synthetic Pretrained 10K | `synthetic_pretrained/update_10000/checkpoint.pt` | `5b7b26c92bea3a54a06322fa8a6441f0130021ec15fc5fc9365762d4b7c6544b` |
| E-C | F-A Scratch + baseline | `F-A/update_05000/checkpoint.pt` | `18868ab41f6bea758fa52f3a8cccbf4b1bd84332122bd084fb50c32efd135eed` |
| E-D | F-B Scratch + DC | `F-B/update_05000/checkpoint.pt` | `350a14e0ee2e4db0f6c420082375dafa93adcd5f8f659c07c8d8fa843bd0f199` |
| E-E | F-C Pretrained + baseline | `F-C/update_05000/checkpoint.pt` | `b65dabede6e4a40886b8d8d41e0df0445c8ad7b8fd9eee9f21d6a33666aaacb6` |
| E-F | F-D Pretrained + DC | `F-D/update_05000/checkpoint.pt` | `2128444882c63501a74213336f051d16dc0efc2edceede6b8e0e76bddc095bae` |

完整绝对路径以 `checkpoint_and_training_integrity.json` 为准。表中路径为简写，不可直接作为程序输入。

### 2.1 启动前哈希核验

Codex 必须：
1. 从原始 integrity JSON 读取六份权重的绝对路径；
2. 对六个文件重新计算 SHA-256 并逐项核对；
3. 检查模型结构、参数键、EMA / 非 EMA 权重约定、归一化元数据和训练配置；
4. 记录实际推理加载的是 EMA 还是非 EMA 参数，六组必须采用同一约定；
5. 只读打开，不修改原文件。

任何哈希不一致、权重键不兼容或 EMA 约定不清楚，立即停止并报告。

## 3. 实验分组与比较关系

| 比较 | 对照 | 实验组 | 要回答的问题 |
|---|---|---|---|
| 原始初始化收益 | E-A | E-B | Synthetic Pretrained 是否改善最终恢复 |
| Scratch 继续训练 | E-A | E-C | 不加 DC 继续训练是否有收益 |
| Scratch 中 DC 收益 | E-C | E-D | DC 是否改善 Scratch 的最终恢复 |
| Pretrained 继续训练 | E-B | E-E | 不加 DC 继续训练是否有收益 |
| Pretrained 中 DC 收益 | E-E | E-F | DC 是否改善 Pretrained 的最终恢复 |
| 最终方法比较 | E-B | E-F | Pretrained + DC 是否优于原始预训练基线 |

最重要的两组消融是 E-D 对 E-C、E-F 对 E-E。E-A / E-B 用于确认 R4C-D 原始基线，E-C / E-E 用于隔离继续训练本身的影响。

## 4. K16 推理配置冻结

### 4.1 不得擅自改变的项目

必须从项目现有 K16 实现和既有配置中读取并冻结：
- K16 的真实算法定义、步数和时间网格；
- OU schedule 与逆向更新公式；
- 每一步所用模型输出参数化；
- 初始状态构造方式；
- 稀疏观测输入、采样 Mask / 索引；
- 观测数据归一化与反归一化；
- clipping、padding、边界处理和输出尺度；
- stochastic / deterministic sampler 的实际行为；
- 任何已有 data consistency 或 measurement projection 操作。

不得仅凭“K16”名称猜测算法，也不得自行重写逆向公式。若项目中存在多个 K16 实现，先列出差异并指出此前实际使用的版本，不能自行选择。

### 4.2 六组严格一致的推理条件

六份 Checkpoint 对同一 patch 必须使用完全相同的观测 y、Mask / 采样索引、预处理、K16 配置、输出尺度和后处理。

如果 K16 为随机采样：
- 不能只依赖“设置相同 seed”就宣称噪声完全配对；
- 应按 sample ID、seed、reverse step 生成并保存可复现的噪声键或噪声张量；
- 六个模型在同一 patch、同一 reverse step 使用相同噪声；
- 记录噪声 manifest 的 hash。

如果 K16 为确定性算法，则记录 deterministic 配置和实现 hash，不额外引入随机噪声。

## 5. 数据范围与两阶段评估

### 5.1 数据划分约束

- Main：897 个 patch；
- Monitor：39 个 patch；
- 内容组：39 个 source_group；
- 先在 source_group 内聚合，再对 source_group 等权汇总；
- Main 与 Monitor 分开报告；
- Monitor 不用于训练、损失权重选择、阈值调整或模型挑选。

不得将 936 个 patch 直接等权平均后替代 source_group 等权统计，也不得把 39 个 source_group 描述为 39 个独立动物。

### 5.2 第一阶段：39 个 source_group 分层 Pilot

每个 source_group 预先选择一个 Main patch，共 39 个 patch。选择规则必须在查看六组模型输出前冻结：
- 依据 manifest 中固定排序或稳定 hash 规则；
- 不依据图像恢复指标、模型输出或视觉效果挑选；
- 保存 patch ID、source_group、选择规则和 manifest hash。

六个模型均对相同 39 个 patch 运行 K16，即 234 个 model-patch 推理任务。

Pilot 检查：
1. 六份权重能否正常加载；
2. K16 输出是否全部有限（无 NaN / Inf）；
3. 输出 shape、dtype、数值范围是否符合预期；
4. 观测位置数据一致性是否能复算；
5. 推理时间、显存峰值和磁盘开销；
6. 随机噪声配对是否正确；
7. 是否存在全黑、饱和、爆值、棋盘纹、断层或异常结构；
8. 同一模型重复推理是否满足既定确定性 / 随机性要求。

Pilot 结束后必须提交结果并停止，等待完整推理授权。不能因为 Pilot 通过就自动运行 897 张完整 Main。

### 5.3 第二阶段：完整 Main + 独立 Monitor

Pilot 通过并获得单独授权后：
- 六个模型对 897 个 Main patch 全部推理；
- 39 个 Monitor patch 单独推理和报告；
- Monitor 不参与模型选择或阈值调优；
- 每个 patch 保留唯一 sample ID；
- 每个模型与每个 patch 的结果一一对应。

总计：
- Main：897 × 6 = 5,382 个 model-patch 推理任务；
- Monitor：39 × 6 = 234 个 model-patch 推理任务；
- 全部：5,616 个 model-patch 推理任务。

## 6. 评价指标

### 6.1 图像域指标

在完整 GT 与输出具有相同物理尺度、归一化和空间对齐的前提下，计算 MAE、MSE / RMSE、PSNR、SSIM。

至少分别报告：
1. 全图；
2. 观测区域；
3. 未观测区域；
4. 强梯度未观测区域。

所有区域 mask 沿用冻结的 R4C 验证定义。若图像尺度、动态范围或 mask 定义不兼容，先报告原因，不得直接混算。

### 6.2 数据一致性

在原始测量域中报告 \(A(\hat{x}_0)\) 与 y 的误差、观测位置误差；必要时同时报告归一化域和原始尺度域结果。

必须调用真实采样算子 A。不能把像素 Mask 假设当作真实 PAM 采样过程，除非项目审计已证实二者等价。

### 6.3 微血管结构代理指标

当前没有可核验的人工微血管口径与拓扑标注，因此：
- 强梯度区域仅称为结构代理区域；
- 可以报告 GT 支持的高梯度细节保留情况；
- 可以报告输出中 GT 不支持的新增边缘 / 分支候选；
- 可以报告连通分量、骨架长度、分支点候选和局部宽度分布；
- 不得将这些代理统计称为真实血管召回率、伪血管率或拓扑准确率。

结构代理指标的阈值、滤波尺度和连通规则必须在查看模型输出前冻结，并对六组使用相同定义。

### 6.4 统计口径

先按 patch 计算，再在每个 source_group 内对 patch 聚合，最后对 source_group 等权平均；Main / Monitor 分开；同时提供配对差值、改善组数 / 总组数及每个 source_group 的结果。

## 7. 计算资源与存储计划

当前尚无 K16 单 patch 推理耗时和显存实测，因此不预先虚构完整推理 GPU-hours。

Pilot 必须实测六个模型各自的平均 / P90 单 patch 推理耗时、每张 GPU 的峰值显存、39 个 patch 的总 wall-clock、输出数组大小与压缩比例。

基于 Pilot 实测耗时，按 5,382 个 Main 任务和 234 个 Monitor 任务估算完整预算，并显式加入资源余量。预算需考虑四卡并行效率，不可简单把单卡时间除以四后当作保证。

建议四张 GPU 使用独立 inference worker 分配任务，不需要 DDP 梯度同步；每个 worker 记录 GPU UUID、checkpoint ID、patch ID、seed、K16 config hash。若推理代码不支持安全并行，则先串行 Pilot，不得为提速擅自改动算法。

存储规则：
- 只在独立 E1 输出目录写入；
- 原始六份 Checkpoint 只读；
- Pilot 保存六模型输出以便复核；
- 完整推理前先测量单样本输出体积并估算总存储；
- 优先保存最终恢复输出和必要的噪声 / 配置 manifest；
- 不保存每一步 dense reverse trajectory，除非诊断确实需要；
- 不生成图集、PDF 或绘图脚本；
- 不清理 R4C-D / R4C-F 历史文件。

## 8. 执行阶段与停止条件

### E0：只读启动前审计（可先执行）

1. 复核六个 Checkpoint 的 SHA-256；
2. 核实 EMA / 非 EMA 权重约定；
3. 定位并读取此前实际使用的 K16 推理入口；
4. 冻结 K16 config、OU schedule、Mask、归一化与后处理 hash；
5. 检查六组 checkpoint 与模型代码兼容性；
6. 冻结 39 个 Pilot patch ID；
7. 设计随机性配对和 noise manifest；
8. 在 CPU / synthetic fixture 上验证数据接口与输出统计；
9. 测量输出存储格式并检查磁盘空间；
10. 提交 E0 审计报告和 Pilot 资源预算申请。

如果无法确认 K16 实际算法、模型权重约定或测量算子，E0 标记 BLOCKED。

### E1：39 patch GPU Pilot（需用户单独批准）

六个模型、相同 39 个 patch、相同 K16 配置和随机性配对策略；不训练、不更新参数；记录推理耗时、显存、输出范围和指标。

Pilot 完成后停止，提交报告，等待是否扩展到完整 Main 的授权。

### E2：897 Main 完整推理（需第二次明确批准）

Pilot 通过且完整预算审计完成后，运行六组完整 Main。Monitor 作为独立附加评估，按批准范围执行。

### E3：配对结果审计

完成 source_group 等权统计、六模型对照、结构代理指标和失败案例数值审计。若要人工查看图像，另行准备少量预先定义的样本，不让 Codex 自行生成图集。

## 9. Codex 必须交付的文件

建议独立目录：

```text
P25_1R4C_E1_K16_six_checkpoint_eval_<date>/
```

E0 输出：

```text
R4C_E0_checkpoint_hash_reaudit.json
R4C_E0_K16_implementation_audit.md
R4C_E0_K16_config_frozen.json
R4C_E0_OU_reverse_equation_audit.md
R4C_E0_measurement_operator_audit.md
R4C_E0_pilot_patch_manifest.csv
R4C_E0_randomness_pairing_manifest.json
R4C_E0_storage_and_runtime_estimate.json
R4C_E0_pilot_authorization_request.md
```

E1 Pilot 输出：

```text
R4C_E1_pilot_runtime.csv
R4C_E1_pilot_memory.csv
R4C_E1_pilot_patch_metrics.csv
R4C_E1_pilot_source_group_summary.csv
R4C_E1_pilot_output_integrity.json
R4C_E1_pilot_result_audit.md
R4C_E1_full_run_budget_request.md
```

E2 完整推理输出：

```text
R4C_E2_main_patch_metrics.csv
R4C_E2_monitor_patch_metrics.csv
R4C_E2_source_group_summary.csv
R4C_E2_six_model_paired_comparison.csv
R4C_E2_structure_proxy_summary.csv
R4C_E2_runtime_and_storage_receipt.json
R4C_E2_final_report.md
```

Codex 产物以 CSV、JSON 和简明 Markdown 为主，避免无必要的大型缓存、dense trajectory 和图像图集。

## 10. E1 之后如何决定下一轮训练

| E1 结果 | 后续行动 |
|---|---|
| DC 组观测一致性改善，未观测结构也改善 | 设计 DC + 结构约束的独立消融 |
| DC 只改善观测区域，未观测区域无收益 | 重新设计局部 / 区域化约束，不直接增大 DC 权重 |
| Pretrained 明显优于 Scratch，DC 无额外收益 | 优先研究生成先验、Tau 和采样策略 |
| 六组未观测细节均差，且解析基准也领先 | 回到逆向过程、OU 参数化和先验表达审计 |
| 图像指标改善但新增结构候选增加 | 优先研究结构真实性与保守恢复约束 |
| 结果对随机种子高度敏感 | 增加配对随机种子敏感性实验，不急于训练 |

## 11. 最终执行边界

1. 本轮是推理评估，不是训练。
2. 六份 Checkpoint 必须只读，哈希不变。
3. K16 必须复用项目真实实现，不得凭名称猜算法。
4. 六组使用完全配对的输入、Mask、Noise 和输出处理。
5. 先 39 source_group 分层 Pilot，再决定是否运行完整 897 Main。
6. Monitor 39 张独立报告，不参与调参。
7. 完整推理预算以 Pilot 实测为依据。
8. Codex 完成 E0 后停止等待 GPU Pilot 授权；Pilot 完成后再次停止等待完整推理授权。
9. 不自动启动任何下一轮训练。

**本轮真正的成功标准：** 不只是某一模型的 PSNR 或 SSIM 更高，而是确认它能否在遵守真实稀疏观测的同时，改善 GT 支持的未观测细节，并且没有增加不受 GT 支持的结构候选。
