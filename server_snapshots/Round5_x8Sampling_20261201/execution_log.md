# V5 执行日志

- 服务器启动于 2026-12-01T23:43:08+0800，汇总于 2026-12-02T01:48:58+0800。
- 共计 7.656 GPU·小时，上限 18。
- 四种掩膜承诺固定 1,024 点。冻结协议和掩膜文件附 SHA256。
- 模型保留原始 NAFNet-B0 深层 28 块，使用统一三通道输入和观测点写回。
- Stage 2 入口将同一种子重置到匹配的批次序列。纯 L1 和走向损失使用相同学习率计划，GAN 沿用 Round 3 优化器配置。
- 综合排序选中 S2_Staggered_64x16，Lab valid 上选型。封存图像读取数为零。

## GPU 作业

- S1_Staggered_32x32_s12345 · GPU 1 · 3052.4 s · 退出 0
- S0_Regular_8x8_s12345 · GPU 0 · 3115.7 s · 退出 0
- S3_BlueNoise_1024_s12345 · GPU 3 · 3115.7 s · 退出 0
- S2_Staggered_64x16_s12345 · GPU 2 · 3149.2 s · 退出 0
- S1_Staggered_32x32_s23456 · GPU 1 · 3101.2 s · 退出 0
- S3_BlueNoise_1024_s23456 · GPU 3 · 3073.9 s · 退出 0
- S0_Regular_8x8_s23456 · GPU 0 · 3106.9 s · 退出 0
- S2_Staggered_64x16_s23456 · GPU 2 · 3136.4 s · 退出 0
- SB_BestGeom_Orient_s12345 · GPU 0 · 654.3 s · 退出 0
- SB_BestGeom_Orient_s23456 · GPU 1 · 663.3 s · 退出 0
- SB_BestGeom_GAN005_s23456 · GPU 3 · 693.3 s · 退出 0
- SB_BestGeom_GAN005_s12345 · GPU 2 · 699.3 s · 退出 0
