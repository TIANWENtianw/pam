# P25.1独立入口审计

正式入口train_p25_1_eps_dsm.py先校验独立用户授权receipt以及config/code/data哈希，之后才导入torch、构造网络或读真实数据。准备阶段从不创建授权receipt，也不运行该训练入口。

EpsilonPrior是独立包装，复用已审计ResidualPrior架构和DeviceSafeClock；独立dataset仅消费P25.0冻结OOF12k列，不打开GT、不调用B0、不复用P25.0的synthetic-only loss/dataset。loss直接调用冻结ContinuousEpsilonDSM.loss，即epsilon平方误差对BCHW无权重mean；没有旧P22 L1/in-sample目标。

GPU0、FP32、batch4/累积1、AdamW4e-5/betas(.9,.9)/wd0、Cosine1000至1e-7、无AMP/EMA/增强/裁剪。每次finite更新推进一次scheduler，日志记录前向/梯度/参数/时间/显存及源哈希。checkpoint100/300/1000和安全停止状态原子保存并回读；scope拒绝旧权重和合成I/O文件。

专用validation seed与训练RNG隔离，同sample跨路径/跨checkpoint复用相同初态和采样流，GT仅在评价及单独GT_CONDITIONED_FORWARD_DIAGNOSTIC支路使用。Oracle公式未在冻结真实PAM方案定义，明确SKIPPED。辅助指标复用P23/P21既有实现是待确认的执行约定。

严格尺度停止仍适用于Zero；合成Zero负对照确实会触发。这是方案执行风险，未放宽阈值。6GPU小时包括真实训练/保存/评估，以单卡进程累计壁钟计时；预留最后30秒安全保存，不自动延长。

resume只接受本namespace文件、receipt SHA和相同code/config/data。累计预算保留；未完成的先前monitor不得被静默跳过。准备阶段没有检验真实PAM质量或进行任何optimizer.step。
