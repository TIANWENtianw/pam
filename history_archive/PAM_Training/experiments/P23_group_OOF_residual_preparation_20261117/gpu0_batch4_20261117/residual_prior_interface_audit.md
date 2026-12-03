# ResidualPrior接口审计，无训练

实际旧代码intro4通道：[r_t−OUmean,LQ4,M4,B0]；OUmean=0，M4=1表示phase00观测，residual有符号且归一化/反归一化为原/255单位恒等，alpha1。没有HP loss、门控或新正则。GT−OOFbase已存为训练目标，Validation不在目标目录。

已有20-step模型只作forward-only导出，原RNG/末batch恢复、shape/dtype/finite、Raw/DC检查通过，新增optimizer update0。其模型残差std约42、目标约0.02，反向链缺少充分score抵消，零score控制/GT-score oracle结果见P22 closeout；幅度审计仍不通过。这不是充分训练模型，也不能以有限值或DC通过认定数值尺度合理。该尺度/接口问题阻止正式ResidualPrior训练评审通过，不被OOF数据准备完成覆盖。

未来base条件必须来自已批准策略；当前B为推荐而非选择。SDE/Raw/DC不作改动，观测投影不改变未观测域，不可隐藏Raw。
