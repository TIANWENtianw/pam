# 完整网络I/O契约

独立wrapper复用实际ResidualPrior主体，seed777全新初始化，未加载任何旧权重。intro为4->64，encoder[1,1,1,28]、middle1、decoder[1,1,1,1]，ending为单通道。真实网络合成B1/B4及非16整除尺寸测试通过，padding/cropping和stage形状见stage_feature_shapes.csv。

intro前hook逐元素确认四通道为[x_tau,LQ4,M4,B0]，不是按名称猜测。M4=1表示phase(0,0)4x4观测，语义从P23真实mask和预测脚本核对；forward使用独立构造的合成mask。输入均为FP32同device同shape；time_mlp前hook确认B个不同非整数时间、FP32和CUDA0。

ending输出的dimensionless epsilon是唯一epsilon-MSE目标所定义的契约；新网络未训练，不能说已经学会epsilon或scale稳定。backward只检查计算图、梯度与权重不变，无optimizer。GT/OOF真实图像从未传入该网络。

旧P22训练入口仍是fullTrain50k in-sample与L1 posterior目标，不是本轮新入口。新入口仅为审计用epsilon_loss，强制SYNTHETIC_AUDIT_ONLY；dataset只在独立CPU进程读冻结Train并做collation，从未调用网络。不引入其他loss、归一化、alpha修改或checkpoint写入。
