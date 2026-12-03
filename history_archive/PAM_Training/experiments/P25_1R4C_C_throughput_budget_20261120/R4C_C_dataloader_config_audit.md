# Train DataLoader 审计

历史 P25.1 训练入口使用 `FrozenTrain` 和 `EpochOrder` 同步索引，在 CPU 堆叠后调用 `.to(cuda:0)`。模型侧 tau 由冻结时钟连续抽样，训练噪声来自 `torch.randn_like`，历史入口没有 A/B 共用的逐样本 noise/tau 清单。

冻结 `FrozenTrain` 逐个核对 LQ4、M4、OOF12k B0 与 signed residual 的 SHA-256。LQ4 通过 PIL 解码并除以 255，其余读取冻结 256×256 数组。无在线随机裁剪或增强。

CPU 审计采用 `DistributedSampler(4, seed=777, shuffle=True, drop_last=False)`，设置 `set_epoch(0)`。Local Batch=1，`num_workers=0`、`pin_memory=False`、`persistent_workers=False`、`prefetch_factor=None`，DataLoader `drop_last=False`。四 rank 各 1074，合计 4296 个唯一 ID，顺序与历史全局排列一致。上述参数为本轮 CPU 审计构造的配置，实际 GPU benchmark 入口仍待冻结。
