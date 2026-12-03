# C1 训练与反向公式核验

训练从 t=1…100 均匀采样，用 native HQ 构造条件前向状态，条件 μ 为 x8 LQ。训练和推理共用冻结 `get_score_from_noise`。
令 `score_t=-εθ/sigma_bar(t)`。训练一步的预测均值为 `x_t - [theta_t*(mu-x_t) - sigma_t²*score_t]*dt`。
随机推理再减 `sigma_t*sqrt(dt)*z`，其中 z 为标准正态。减号和 RNG 调用顺序均沿用 K4。
t 从 100 递减到 1。t=0 用来表示终态，sigma_bar(0)=0，禁止用于 score 分母。
t=1、50、100 的 CPU 公式等值检验最大差为 0。全表记录 theta、sigma、边际尺度、一步和累计均值衰减。
