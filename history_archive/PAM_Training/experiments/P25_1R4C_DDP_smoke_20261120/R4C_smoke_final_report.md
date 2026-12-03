# R4C-B 四卡工程试跑 STOPPED

- CPU 与设备预检 BLOCKED_OR_FAILED。
- NCCL NOT_RUN，实际 UUID 映射通过 0/4 rank，故障退出 NOT_RUN。
- 梯度同步已核验 0 步。单卡相对四卡数值一致性 未完成。
- 临时 Checkpoint 保存及恢复核验 0/4 rank。
- 单卡参考完成 0 次更新，DDP 完成 0 次全局更新。
- GPU 阶段 0.00 秒，四卡按窗口预留计算 0.0000 GPU-hours。
- DDP 每步墙钟秒数 {}，各 rank 分配显存峰值 MiB {}。
- 预热后计时样本 0 个。Median、P90、P95 见状态 JSON，样本量仅支持初步预算估算。
- 正式 Checkpoint 哈希一致 None，正式训练更新 0。
- 初步预算估算条件 未满足。
- 停止原因 `KeyError: 'core_sha256'`。
