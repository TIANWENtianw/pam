# OOF fold_1 训练前核验

PASS。五折由 source_group 隔离，种子 20261113；fold_1 在查看该折模型指标前固定。训练 5232 张、196 组，held-out 1536 张、50 组。sample_id、source_id、source_group 交集均为 0。只训练 fold_1；其余四折仅组成训练集，不训练其折模型。

沿用原四卡 NCCL、每卡 1、有效 batch 4。B0 从头 Seed777、AdamW、fp16 autocast/FP32 loss、固定 12k；IR 从头 Seed777、Lion、FP32、固定 100k。损失、前向构造、预处理和优化器更新语句的 AST 对照通过。变更仅为 fold 输入/计数、输出路径和禁止训练中 Dev84/held-out 评价。完整差异见 code_adaptation.diff 与两份配置。

预估存储 25 GiB，当前可用 541.4 GiB。历史四卡训练估算 B0 约 40 分钟、IR 约 6.86 小时，IR held-out 四卡推理模型时间约 0.48 小时，另计 I/O 和核验。实际用时可能变化。启动前必须再次检查四张卡，没有外部作业才启动。

两主干共享同一 fold 数据。所有模型只在固定末端权重上预测 held-out，GT 在预测完成后离线评分。不加载全 Train 模型作为初始化；只在故障恢复时允许加载该折自己的完整状态。每个 checkpoint 保存优化器、调度器、随机状态和 sampler 断点。最终结果仅标记 OOF_PILOT。
