# IR-SDE 目标函数与 SDE 审计

实际网络输出采用 noise 参数化；代码将其变为 score=−noise/sigma_bar(t)。训练损失不是 clean-image L1，也不是直接 epsilon MSE，而是 reverse_sde_step_mean(states,score,t) 与 reverse_optimum_step(states,GT,t) 的平均绝对差。不能将日志 mean_reverse_l1 当作重建 MAE，或与 B0 的 L1 数值直接比较。此参数化在训练和推理路径一致，未发现目标张量或通道广播错配的直接证据。

`/data1/tw/xishu/PAM_Training/experiments/P15_DC_OOF_fold1_20261113/fold1_ir/scripts/formal_worker.py`，`main`，L111–139，SHA-256 `f3d60a33ea54e33a1ff0b89c18e6e706ed2c7142b242c7926340eae85000b0d2`

`/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/config/models/modules/DenoisingNAFNet_arch.py`，`forward`，L148–183，SHA-256 `3d0a6987c4d7c476fa1ed34a9b392fc68d335af598e442b09822495573b4f6ec`

`/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/utils/sde_utils.py`，`get_score_from_noise/noise_fn/reverse_optimum_step`，L190–211，SHA-256 `b05778ef8be2e597ddadbf047481e71b3c6fe31e45638a63b3628dc2c1f0a924`

设 μ=LQ4、σmax=50/255，Θt=Σθ−θ0。源码使用 μbar=μ+(x0−μ)exp(−ΘtΔt)、σbar=σmax√(1−exp(−2ΘtΔt))。cosine 的 θ 来自归一化 cos² 序列的 1−alpha，并非相邻 alpha 比值；这是本项目该 IRSDE 的 θ schedule，不能因它不等于 DDPM beta 公式就判错。Δt 会被覆写为 −ln(eps)/ΘT，而非保留基类的 1/T。

训练 t 在 1…100 整数上均匀采样，状态为上述条件均值加 σbar(t) Gaussian；推理逐一执行 100→1，不是从1000步中任意抽100步。reverse drift=(θ(μ−x)−σ²score)Δt，step=x−drift−σ√Δt z，均值训练和推理沿用同一函数。减号 Gaussian 仍为对称噪声，不能仅凭该符号宣称反向方向写反。target 的后验系数在 t=1 退化到 GT；完整训练状态、目标和噪声输出形状一致。反向 loss 对模型输出的确定性系数为 σ²Δt/σbar(t)，因此各 t 的有效 loss 权重并不相同。

`/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/utils/sde_utils.py`，`SDE.reverse_sde_step_mean/reverse_sde_step`，L44–51，SHA-256 `b05778ef8be2e597ddadbf047481e71b3c6fe31e45638a63b3628dc2c1f0a924`

`/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/utils/sde_utils.py`，`IRSDE._initialize/mu_bar/sde_reverse_drift`，L114–188，SHA-256 `b05778ef8be2e597ddadbf047481e71b3c6fe31e45638a63b3628dc2c1f0a924`

`/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/utils/sde_utils.py`，`generate_random_states/noise_state`，L315–333，SHA-256 `b05778ef8be2e597ddadbf047481e71b3c6fe31e45638a63b3628dc2c1f0a924`

解析系数表仅用 NumPy float64 复写标量公式，无网络前向、无轨迹模拟或采样。Δt≈0.104093808，终点均值保留率=0.005，σbar(T)≈0.19607598，σmax≈0.196078431。推理初态为 μ+σmax z，训练终点为 μ+eps(x0−μ)+σbar(T)z：存在源码明确的终态近似差异，但它是近似条件 prior 的设计，**尚不能认定为导致31.4%泛化差距的实现根因**。

没有在实际路径发现噪声尺度50未除255、t反向顺序错误、loss target尺寸错配、detach断梯度或 DDP 多乘/少除4的直接证据。IR每个参数的梯度存在与有限性由执行代码断言；梯度通过 score 和 reverse mean 回传。目标和 sampler 的方法选择是否适合当前任务，仍需要单变量、隔离来源组的实验；本轮不执行。

概率流 ODE、上游会存图的 reverse_sde、smoke 的 dry_eval 和通用 train_ddp.main 都不是 Fold1 实际执行入口。实际使用 pam_common.reverse_sample，无逐步存图。不能把这些未进入运行的分支当作 Fold1 缺陷。
