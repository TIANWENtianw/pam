# N0 K5.1 断点恢复结果

两组从各自 step 500 的完整状态恢复，保留 optimizer、scheduler、Python/NumPy/Torch CPU 与 CUDA RNG 和冻结计划游标。仅在 step 1000 验证。
- N0_seed12345：COMPLETE，新增 500 步，最后 step 1000。 重现旧日志重叠 208 步，loss 最大绝对差 0。
- N0_seed23456：COMPLETE，新增 500 步，最后 step 1000。 重现旧日志重叠 189 步，loss 最大绝对差 0。

旧 K5 的日志末步是 708 和 689，因此从 500 恢复时包含 208 和 189 步重放。训练权重及评估用三个视野，尚无动物级独立性证据。
