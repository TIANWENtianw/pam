# 训练 Noise/Tau 随机策略审计

历史入口在 CPU 用默认 Torch RNG 按样本抽 FP64 `tau=(1-U)H`，在 CUDA 采用 `randn_like` 按全局批生成 FP32 epsilon。二者来自各设备的默认随机流，受调用顺序、批大小和设备状态影响。历史恢复保存 Python、NumPy、CPU Torch、CUDA Torch 及样本顺序。

CPU 反例复现了同 seed 不能替代共享清单的问题。原逻辑的 4 个样本 tau 全部不同，而四个独立 rank 各从同 seed 起步时得到 4 个相同 tau。更换 rank seed 仍不足以按样本与成功步重建随机项。没有执行 GPU 反例或任何模型操作。

R4B 验证噪声保留已冻结的 NumPy PCG64 规则，独立于训练生成策略。