# P24 ResidualPrior数值稳定性诊断结果

完成时间：2026-11-18T17:47:13.408836+08:00。最终状态：**P24_BLOCKED**。没有新训练更新，没有启动P25；原P22/P23资产保持不变。

## 核心结论

原100步A1可以精确复现自身Euler离散公式，但在本轮预定义的小残差Gaussian检验中没有达到2%协方差恢复精度。它属于可量化、随步长收敛的离散精度问题；未发现基本符号、sqrt(dt)、sigma²或255单位混用。

训练又用Euler反向均值去拟合exact OU posterior mean，存在有限步长的目标不一致。网络输出名为noise，实际损失并不是epsilon MSE。正式训练前应明确究竟以哪种离散过程和参数化为目标。

真实smoke残差std约42的严重放大，不能归因于这里约12%的方差误差：正确Gaussian score在原100步下的输出std约0.02117，仍接近目标0.02。zero-score解析std约45.07196，反向反漂移累乘164.56359，与历史zero控制吻合；20步learned输出约42与zero接近，支持score稳定作用不足的解释，仍不能完整排除条件/模型实现问题。

## 解析与单变量测试

|案例|原100步SDE协方差相对误差|细分每段8步|
|---|---:|---:|
|1D_small|12.0657%|1.3868%|
|2D_correlated|10.1466%|1.1914%|
|1D_broad|1.4464%|0.1785%|

前向闭式边际和前向Euler的实测均值/协方差，均通过各自理论值的6SE+舍入容差；它们不是相同的有限步长分布。所有运行的反向Monte Carlo结果与逐步离散矩递推一致。随机种子20261118，样本量65,536；最小候选seed20261119。测试使用一维窄Gaussian、相关二维Gaussian和宽尺度对照，不是全分布正确性的证明。

原小Gaussian的SDE协方差误差：100/200/400/800步为12.07%/6.77%/3.50%/1.77%，与一阶收敛一致。概率流ODE独立使用0.5score系数，原100步误差21.56%，不是把SDE随机项删掉后当作相同方程。原100段固定时钟细分8步后，小/二维误差为1.39%/1.19%，但这只是独立合成分支的通过。

t0 score未调用，sigma_bar(0)=0；tT索引合法，终端alpha=.005，stationary初始化与exact terminal边际两种起点测试结果相近，差异不能解释std42。批维时间广播和epsilon→score代数往返通过。

## 全Train OOF尺度重新计算

逐文件读取并核验12,888份封存残差SHA；计算每样本、每source_group以及全局像素汇总。以下全局统计是描述性尺度，不用于像素级显著性检验，也未使用Validation GT决定scale。

|节点|域|全局残差std|全局残差MAE|
|---|---|---:|---:|
|12000|full|0.04072002|0.01979289|
|12000|unobserved|0.04205371|0.02105792|
|25000|full|0.04294919|0.02098337|
|25000|unobserved|0.04435686|0.02234592|
|50000|full|0.04556438|0.02236199|
|50000|unobserved|0.04705834|0.02383778|

这些是全局像素池化值，与P23的来源组等权MAE口径不同，不能直接混用。所有尺度候选未应用到旧模型；归一化改变必须另建方法/训练配置，不可用推理后缩放掩盖异常。

## 真实PAM路径停止点

按“解析测试通过后才进入真实smoke”执行：原链未通过，因此新的learned/zero/oracle、OOF12k以及ValidationB三路推理均未运行。25k/50k只复算封存OOF尺度和冻结基础预测统计，没有新的ResidualPrior推理。learned_score_smoke_trace.csv和validation_strategy_B_diagnostic_summary.csv明确记录SKIPPED，不冒充已完成数据。

旧400条rank时间步记录已复核，独立保存在archived_learned_score_trace.csv。它们是历史fullTrain50k in-sample四个patch的短smoke，不是新的OOF或Validation实验。标量统计不足以重建GT score相关性/cosine/MSE，报告不填造这些量。GT oracle不可部署，不计入模型性能。

![Diagnostic curves](05_decision/p24_diagnostic_curves.png)

## 审核建议与P25边界

先明确连续score与离散训练目标的对应关系、固定T100时钟下的积分方案，以及网络在非整数时间的输入/噪声尺度约定；解析通过后再进行固定OOF12k、ValidationB及历史50k复现对照。不能直接把T改800喂给旧模型，也不能只调alpha、clamp或强行缩放std。

本次不批准进入P25。若这些门槛将来通过，可提交候选pilot：单seed777、GPU0、有效batch4、最多1,000成功更新，检查点100/300/1000；12k及策略B仅作为待冻结候选，优化器/学习率/归一化和采样器须随修正方法预先写明。主指标建议固定Validation未观测Raw MAE（39来源组等权），同时报告HP1/2误差、方向、观测误差与残差尺度。有限性、梯度、解析门槛或尺度异常即停，不自动扩展为五折全量；预算与完整方案仍需用户确认。

## 完整性与资源

重新核验40项受保护历史资产SHA，差异0；独立代码7文件SHA有记录。20步checkpoint为5d9453ca629efd3292a2b8c742324bfe4a86a3695772c4c4b4868c001d33a182，日志恰好20次成功更新、intro权重64×4×3×3。没有创建optimizer，没有新PAM模型forward；只在GPU0运行合成数据，GPU1–3作业未干预。
服务器目录：`/data1/tw/xishu/PAM_Training/experiments/P24_ResidualPrior_numerical_stability_20261118`。全部交付物及状态见deliverables_manifest.json；源码公式定位、完整轨迹、容差协议和最小候选数据均已封存。

本轮新增产物约19.3 MB，未复制训练checkpoint；全部数值轨迹与完整性证据已下载到本地。通用强误差阶与本加性问题的区别见公式审计补充说明。
