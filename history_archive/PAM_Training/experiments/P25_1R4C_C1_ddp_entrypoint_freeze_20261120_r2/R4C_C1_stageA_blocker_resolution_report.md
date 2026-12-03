# C1 CPU Gate 验收通过

| Gate | 证据 |
|---|---|
| G1 | 冻结实际 Route A 入口，CPU 严格加载两组权重，原结构合成输入通过 |
| G2 | 四 rank Gloo 与单进程等价，成功步和调度器各递增一次 |
| G3 | 按用户确认冻结共享策略，240 个 Train 样本输入双次回放完全一致 |
| G4 | live DDP module 调用，返回原训练模式与 RNG，无权重重载 |
| G5 | 897 Main 与 39 Monitor 独立无补齐分片 |
| G6 | 原 R4B 五节点、区域定义、936 份噪声和 4680 份 x_tau 全部核验 |
| G7 | 组内先聚合 patch，再 source_group 等权，写入 CSV 和 JSON |
| G8 | K16、逆向采样、稠密预测输出均为 0 |
| G9 | 两个正式 Checkpoint 前后哈希一致 |
| G10 | 新入口、配置、测试和证据随清单固化 |

CUDA 通信、真实模型 GPU 一致性和端到端时间由已单独授权的 C-B 验证。
