# P25.0方案审核

执行范围为整网合成forward/backward、K16 mock接口验证与P23清单冻结。未训练网络的epsilon语义只能由唯一MSE计算图与输出契约定义，不能由随机输出证明已学会score或恢复PAM。

旧训练入口仍是P22 fullTrain50k in-sample +L1后验均值拟合；不得复用为P25训练入口。P24.1提供的是独立数学适配器，尚非完整GPU训练工程。本轮新建独立RouteA wrapper、受控K16路径及只消费冻结清单的dataset/无训练loss函数，全部仅用于审计，不创建optimizer或训练循环。

静态审查发现P24.1时钟构造将CPU零张量与theta表直接cat；当真实SDE在GPU时需要设备兼容检验。先记录原分支结果，若失败即停该分支；允许的设备布局修正仅在P25.0独立副本按单变量记录实施，原P24.1代码/数学定义不改写。

CPU数据核验可解码Train GT以重新验证有符号残差和LQ坐标；Validation选择只用冻结metadata中的ID/分组/路由。先冻结字典序39ID，再核验文件字节SHA，不解码Validation GT。所有真实数据均不传给网络；合成mask与图像单独构造。

当前GPU0单卡草案与四卡DDP是不同配置。本轮仅GPU0，DDP不启动。全部技术门槛通过也仅生成P25.1待批准状态，不能自动训练。
