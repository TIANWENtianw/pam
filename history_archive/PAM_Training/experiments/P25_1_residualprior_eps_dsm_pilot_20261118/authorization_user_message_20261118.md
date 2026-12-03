正式批准启动 P25.1 GPU0 单卡 Pilot。

执行配置严格沿用《P25.1启动前报告》及已冻结的P25.1方案：GPU0单卡、FP32、Global Batch=4、Gradient Accumulation=1、全新seed=777初始化、AdamW、学习率4e-5，最多1000次成功更新，Checkpoint为100/300/1000，总训练与评估预算不超过6 GPU小时。

批准调整Zero负对照的尺度异常处理规则：
- Zero路径std>10或ratio>100时，仅记录尺度异常，标记该对照路径异常，不触发全局Pilot停止。
- Learned路径继续严格执行std>10或ratio>100的原始停止阈值，触发即停止整个Pilot。
- 任意路径出现NaN/Inf，立即停止整个Pilot。
- 不允许通过clamp、alpha缩放、逐图归一化或其他后处理绕过停止条件。

同时冻结启动前报告中的Train sampler、Validation seed、Forward诊断seed及辅助指标实现约定。Oracle继续SKIPPED，不自行创造Oracle公式。
禁止加载旧20-update权重，禁止切换四卡DDP，禁止自动修改Batch、精度、学习率或训练预算。
执行前检查GPU0资源、所有manifest和代码哈希。遇到资源冲突或哈希异常立即停止。
完成100、300、1000节点及39组monitor评估后，提交完整训练日志、Checkpoint哈希、Learned/Zero对照、残差尺度报告、细节保真指标和最终决策报告。

正式训练现在获得授权，可以启动。不得将39组Pilot结果表述为完整936张Validation结论。
这1000次更新不是为了单纯训练出一张更清晰的图，而是要回答核心问题：在原始采样信息不足的情况下，ResidualPrior能否利用合理的生成先验恢复真实存在的微血管，同时避免生成原本不存在的血管细节？
