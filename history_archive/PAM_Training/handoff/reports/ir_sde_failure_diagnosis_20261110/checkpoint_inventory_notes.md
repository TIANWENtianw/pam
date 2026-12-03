# 检查点与训练日志核验

21/21 份文件存在并以 weights-only、mmap、meta 张量方式读取。文件 SHA-256 和训练回执一致。保存步数为 5000, 10000, 12000, 15000, 20000, 25000, 30000, 35000, 40000, 45000, 50000, 55000, 60000, 65000, 70000, 75000, 80000, 85000, 90000, 95000, 100000。

普通权重字段为 `model`。每份含 Lion 动量、cosine scheduler、四个 rank 的 RNG、采样 epoch/offset、配置与下一组随机数探针。当前训练使用 FP32 张量，因此 AMP/scaler 字段不适用。EMA 未保存。

100k 两个 draw 加载同一个 `checkpoints/step_100000.pt`，SHA-256 `3d360a9aa36e5caec53db3237a229de69c6aa4a3f0db36d4635f43ddb3767db7`。实际日志为 `/data1/tw/xishu/PAM_Training/experiments/P1_4x4_IRSDE_seed777_formal_20261109_172219/logs/formal_updates_from_000000.jsonl`。100,000 步连续、每步四个不同样本，前 12,000 步与 B0 样本顺序一致。训练约 6.86 小时，梯度范数范围 0.00053856801–0.12014301。逐步记录均为有限数，日志未检出异常关键字。正式运行从初始状态开始，段起点为 0。

首/末 1,000 步的一步 L1 均值 0.0047358232 → 0.00063350883。初始学习率 4e-05，末步实际使用 1.0000001e-07，末步调度后 1e-07。每个保存区间的原始日志均值见 `checkpoint_training_segments.csv`。

训练循环与保存 `/data1/tw/xishu/PAM_Training/experiments/P1_4x4_IRSDE_seed777_formal_20261109_172219/scripts/formal_worker.py:94–168`。
