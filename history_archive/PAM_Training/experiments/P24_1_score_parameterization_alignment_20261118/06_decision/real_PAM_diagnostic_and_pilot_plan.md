# 后续真实PAM诊断与P25草案（未批准、未启动）

新候选需要新权重；旧20update checkpoint不能充当新epsilon-MSE/积分时钟模型。P24.1所有真实PAM learned/zero/oracle forward继续SKIPPED。

后续先冻结GPU设备/时间广播和完整模型接口，再由用户决定是否批准新seed777的1000update pilot。若获准，使用原4通道ResidualPrior架构、width64、FP32、AdamW lr4e-5 betas(.9,.9) wd0、Cosine1000 eta1e-7、无梯度裁剪/EMA/增强、唯一epsilon MSE、恒等残差归一化，checkpoint100/300/1000。所有新权重使用独立命名空间。

Train用封存OOF12k条件和有符号目标；Validation用冻结路由B12k，A/C不替代主策略。12k在此为待批准的pilot候选，不能改写P22的50k主终点；B构造更接近单模型OOF，不等于统计等价。39组各取字典序首patch形成固定诊断monitor，运行前只按ID冻结而不按GT筛选。此39patch主指标不能冒充完整Validation936结果。

固定样本与同种子下运行learned、zero及ORACLE_NOT_DEPLOYABLE三路径；三路输入和网格相同。Oracle仅用于条件代数/数值对照，不能成为恢复性能。对已知forward扰动状态统计epsilon MSE、score相关性/cosine/范数比，和off-distribution逆链增长分开报告。

主SDE每图1600次score评估，39patch每节点62,400次，三节点187,200次；另加zero/oracle无需网络但仍有数值成本。full936三节点需4,492,800次网络评估，本草案不自动执行。提出6 GPU小时上限，并不承诺能完成所有节点；超预算暂停报告，不增加卡或延长。主诊断为固定39patch的Raw未观测MAE相对同输入B0差值（来源组等权），辅以高通/梯度/方向及幅度，不能只看能量。

NaN/Inf、哈希或资源冲突立即停。残差std>10或相对同样本目标std>100时暂停并报告尺度阻断，不调alpha/clamp或自动加训练量。达到1000成功更新或6GPU小时即停。完整参数和停止条件见p25_pilot_proposal_DRAFT.json；这不是执行授权。
