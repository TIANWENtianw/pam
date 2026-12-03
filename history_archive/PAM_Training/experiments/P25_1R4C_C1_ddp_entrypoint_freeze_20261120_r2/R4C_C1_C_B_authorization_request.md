# C-B 启动范围

用户已在对话中明确授权「允许执行GPU训练」。该授权用于 C-B 临时 benchmark，Scratch 与 Synthetic Pretrained 依次四卡运行。每组 10 步预热及 50 步计时，最多 120 次全局更新，总 GPU 窗口 1800 秒及 2 GPU-hours。每组执行一次完整验证，Checkpoint I/O 按 §4.6 测一个 Scratch 代表组。正式训练预算待实测后冻结。
