# R3纯合成输入条件

[x_tau,LQ4,M4,B0]均为FP32、B×1×256×256，R=0。LQ4和B0全0；mask由CPU独立构造phase00 stride4网格，4096个1，其余0。源码要求shape/dtype一致及mask为0/1，该mask合法且不含真实PAM信息。所有训练与验证使用相同条件，不读取真实mask/图像/GT。Gaussian样本按N(0,1)分布抽取，未强制逐图均值0或std1。
