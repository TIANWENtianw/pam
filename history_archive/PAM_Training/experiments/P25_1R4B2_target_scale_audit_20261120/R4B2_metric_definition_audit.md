# R4B2 指标定义与汇总复核

`/data1/tw/xishu/PAM_Training/experiments/P25_1R4B_forward_diagnostic_20261119/p251r4b_forward.py` 的 `measure` 从每 patch 的同一区域选取预测 p 和目标 t，转 FP64 后计算 MSE=`mean((p−t)²)`、MAE=`mean(|p−t|)`、Pearson=`cov(p,t)/(std(p)std(t))`、Cosine=`mean(pt)/sqrt(mean(p²)mean(t²))`、β1=`cov(p,t)/var(t)`、β0=`mean(p)−β1 mean(t)`、std ratio=`std(p)/std(t)`、RMS ratio=`sqrt(mean(p²)/mean(t²))`、bias=`mean(p)−mean(t)`。零分母时保留空值。定义采用总体方差。

原 `p251r4b_report.py` 的 `verify` 核对全部调用与配对，`aggregate` 在本独立目录的进程内逐条复算并对照原四份汇总 CSV。按 source_group 内 patch 等权，再按组等权。样本胜出用配对 MSE，内容组胜出用组内平均 MSE。Monitor、去 Monitor、全部 Validation 分列。`R4B2_beta_std_distribution.csv` 同时保存 patch 等权、组等权、组内分布。原逐样本指标保存于 R4B，模型输出只有 SHA，模型指标的像素级重新计算不在本次可复算范围。

`mean(|β1−1|)` 与 `|mean(β1)−1|` 是不同统计量。59、73、84 的预训练均值低于 1，仍可分别比 Scratch 的平均绝对偏差更小。该比较以 Scratch 为参照，不能作为每个 patch 幅度已校准的证据。

基于已封存的标量，逐样本从目标二阶矩、均值、std 比与 β1 交叉复核 RMS 比、Cosine、Pearson、β0、均值差和 MSE。共核对 280,800 项标量恒等式。MAE 及模型预测像素不能由这些矩恢复，汇总复算使用历史 MAE，未重新运行模型。
