# P22独立收尾检查

状态：P22_PARTIAL。收尾材料完整，残差训练更新实际20，新增更新0；历史B0 dry20单列，不凑成残差40步。

| 项目 | 结果 |
| --- | --- |
| checkpoint/模型/优化器/scheduler/RNG/sampler恢复 | PASS |
| 四rank float32/256x256/finite输出、唯一目录 | PASS |
| 观测点DC一致、未观测域Raw不变 | PASS |
| 数值幅度 | WARN_NOT_PASSED |
| 历史脚本、状态、日志、checkpoint与10步数组不变 | PASS |
| 正式ResidualPrior性能或训练许可 | 不通过/未授权 |

rank0：target std=0.0190018；model residual std=42.3283；std比=2227.593；maxabs范围[-170.72,174.843]；零score控制std=45.0621；GT-score oracle控制std=0.0190018，oracle相对target MAE=2.14227e-07；零score反漂移乘积=164.564。

rank1：target std=0.0219678；model residual std=42.143；std比=1918.402；maxabs范围[-171.634,173.361]；零score控制std=44.8561；GT-score oracle控制std=0.0219678，oracle相对target MAE=2.13982e-07；零score反漂移乘积=164.564。

rank2：target std=0.0374299；model residual std=42.476；std比=1134.816；maxabs范围[-189.445,191.911]；零score控制std=45.1783；GT-score oracle控制std=0.0374299，oracle相对target MAE=2.13188e-07；零score反漂移乘积=164.564。

rank3：target std=0.00826222；model residual std=42.2635；std比=5115.272；maxabs范围[-203.201,174.787]；零score控制std=45.0919；GT-score oracle控制std=0.00826222，oracle相对target MAE=2.1246e-07；零score反漂移乘积=164.564。

模型score不足时，零OU均值下反向mean含(1+theta_t*dt)*x项；无score校正会沿100步放大状态。相同噪声的零score控制和GT-score oracle仅用于数值路径诊断；oracle用GT，不是恢复性能结果。该证据解释了短smoke的量级增长路径，不能证明正式残差模型训练后必然稳定。没有修改归一化、SDE、输出头、alpha，也没有clamp。

导出路径修复完成，但若仍有尺度警告，残差幅度/数值稳定性未通过，原P22_PARTIAL继续保留。B0基准训练和936张验证结果独立有效。五折B0数据准备与ResidualPrior稳定性认证分别记录；未解决的尺度问题阻止ResidualPrior进入正式训练评审，不被OOF准备结果覆盖。
