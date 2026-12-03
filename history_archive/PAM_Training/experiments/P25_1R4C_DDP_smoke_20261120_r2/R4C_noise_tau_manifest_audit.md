# 噪声与 tau 预检

两轮各 4296 行均由冻结 FrozenTrain 实际 DataLoader 读取并校验。按固定 sample ID 和成功更新序号生成共享的 SHA-256 种子，rank 与实验组均不参与。CSV 记录两轮种子。后续正式预算确定后再展开完整清单，候选实现使用独立 CPU generator 的 FP32 `torch.randn` 与冻结 `sample_training_times`。本次 Stage B 单独使用临时 fixture 种子和数据。
