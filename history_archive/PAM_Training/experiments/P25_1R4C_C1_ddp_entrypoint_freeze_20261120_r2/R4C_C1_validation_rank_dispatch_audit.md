# 验证调度采用 B

原 Route A 模型无 BatchNorm、活跃 Dropout、已注册 buffer 或模型前向 collective。去掉 DDP wrapper 后按 cohort 无补齐分片，进入验证前比对四 rank 状态哈希。CPU 归档回放通过 936 个 epsilon 和 4680 个 x_tau 哈希。完整 callable 的状态保护和分片等价由 Gloo fixture 验收。
