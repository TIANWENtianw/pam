# V6 执行记录

- 总 GPU 时长 6.680 GPU·小时，上限 22。
- 验证后选中 CAS_BScanSeg_512。
- 通过冻结的两阶段采样流程。归一化卷积和 ScoutNet 耗时以实际 CUDA 计时列出。
- 封存测试集无可用 HQ 分区标签。本轮合焦复核限实验室验证集。

- FD_UNet_x8_S0_s12345 · GPU 3 · 900.6 s
- ScoutNet_512_s12345 · GPU 0 · 1356.9 s
- ScoutNet_256_s12345 · GPU 1 · 1362.9 s
- FD_UNet_Orig2020_x4_s12345 · GPU 2 · 1431.9 s
- S2_NormConv_Check_s12345 · GPU 3 · 2689.3 s
- CAS_MicroTile_512_s12345 · GPU 1 · 2950.3 s
- Oracle_MicroTile_512_s12345 · GPU 3 · 2953.3 s
- CAS_MicroTile_256_s12345 · GPU 2 · 2977.4 s
- CAS_BScanSeg_512_s12345 · GPU 0 · 3154.5 s
- ScoutNet_512_s23456 · GPU 0 · 1353.6 s
- CAS_BScanSeg_512_s23456 · GPU 0 · 2917.5 s
