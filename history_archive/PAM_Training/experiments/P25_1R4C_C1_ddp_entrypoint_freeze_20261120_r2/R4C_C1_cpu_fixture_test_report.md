# C1 CPU fixture PASS

四进程 Gloo 的合成 256×256 fixture 完成 B=4 与四 rank 各 B=1 的两步对照。含一次 checkpoint 恢复，下一样本、Noise/Tau、优化器、调度器和四 rank RNG 核验一致。验证 callable 在不均匀分片上完成 60 次样本级前向，模型和 RNG 哈希保持不变。真实验证只在 CPU 重建并复核历史输入哈希。C1 的真实 PAM 模型 GPU 前向、反向和更新均为 0。
