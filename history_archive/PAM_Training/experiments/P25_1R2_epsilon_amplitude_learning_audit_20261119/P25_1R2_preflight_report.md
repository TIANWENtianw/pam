# P25.1-R2 CPU审计预检与执行范围

已完整读取执行书、启动前报告、P25.1停止报告、P25.1-R CPU报告、Stage2报告与ZIP。ZIP没有NPZ，已在服务器原目录检查并读取780份原始NPZ，未从CSV伪造数组。

输入门槛：19388个文件SHA核验；正式CP100、modelcore、Stage2配置/代码/CSV/JSON、训练日志/数据manifest及历史数学协议一致。初始参数参照严格另核文件与core SHA。

环境限定CUDA_VISIBLE_DEVICES为空，CPU两线程。没有模型或optimizer实例化，没有任何新forward/backward/optimizer.step、K16、Checkpoint写入；新输出仅在P25_1R2独立目录。

数值协议在复算前记录代码SHA、atol1e-10+rtol1e-9和拟合方向；49,095项逐调用/组/时间CSV及JSON对照通过。标定只用于诊断，未修正epsilon输出。

原始输入与历史结果保持不变；审计完成后停止等待下一步审批。
