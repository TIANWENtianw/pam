# V4 执行日志
- 启动时间 2026-12-01T18:19:21+0800
- 汇总时间 2026-12-01T20:53:35+0800
- 训练和评估 GPU 保留时长 7.818 GPU·小时，预算 28 GPU·小时。
- Stage 1 选择使用完整 Duke valid。Stage 2 取第 3,000 步。
- 启动阶段修复了日志打开模式和 PyTorch 内存布局参数。调度器接管了原有 PatchGAN 进程，重启其余退出的训练任务。
- Restormer 有效 batch 为 8，训练目录的配置记录各次微批大小。
- 新增 ×4 盲测在权重锁定后逐样本执行一次，旧预测直接复用。
- ×8 训练和选型限 train/valid。第二种子按预定放行规则排程。

## 作业记录

- GPU 1 · FD_UNet_s12345 · 退出 1 · 3.0 s · 初次启动错误
- GPU 2 · Restormer_Small_s12345 · 退出 1 · 3.0 s · 初次启动错误
- GPU 3 · Restormer_Small_s23456 · 退出 1 · 3.0 s · 初次启动错误
- GPU 1 · FD_UNet_s23456 · 退出 1 · 3.0 s · 初次启动错误
- GPU 2 · X8_OGNet_s12345 · 退出 1 · 3.0 s · 初次启动错误
- GPU 1 · X8_OrientLoss_s12345 · 退出 1 · 3.0 s · 初次启动错误
- GPU 0 · R4_GAN005_noDC_s12345 · 退出 0 · 771.8 s
- GPU 0 · W1_early_blind · 退出 0 · 201.1 s
- GPU 1 · FD_UNet_s12345 · 退出 0 · 1389.8 s
- GPU 3 · FD_UNet_s23456 · 退出 0 · 1440.8 s
- GPU 0 · R4_L1_DC_GAN005_s12345 · 退出 0 · 735.4 s
- GPU 0 · R4_GAN005_noDC_s23456 · 退出 0 · 811.5 s
- GPU 0 · R4_L1_DC_GAN005_s23456 · 退出 0 · 768.7 s
- GPU 1 · X8_OrientLoss_s12345 · 退出 0 · 3582.9 s
- GPU 2 · Restormer_Small_s12345 · 退出 0 · 6969.1 s
- GPU 0 · X8_OGNet_s12345 · 退出 0 · 4230.4 s
- GPU 2 · W2_pilot_eval · 退出 0 · 21.0 s
- GPU 3 · Restormer_Small_s23456 · 退出 0 · 6999.6 s
- GPU 3 · W1_final_blind · 退出 0 · 18.0 s
- GPU 0 · final_valid_predictions · 退出 0 · 186.1 s
