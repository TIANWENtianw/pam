# P25.1-R Route A 公式—实际代码审计

数学唯一来源：P24.1 continuous_score_derivation.md、time_grid_compatibility_audit.md、primary_route_config.json与冻结适配器。下列公式从已封存文件提取，未借通用模板替换原实现。

训练100步和逆向采样属于不同P25.1运行时版本，已根据Checkpoint内manifest、恢复审计、采样授权manifest分别定位；没有按同名文件猜测版本。

常数：s=0.19607843137254902，H=5.2983171542758072，original_dt=0.10409380495548248。

|环节|冻结数学表达式|实际代码表达式/约定|判定|
|---|---|---|---|
|OU坐标与系数|`dX=-theta*X*dt+sqrt(2*s²*theta)*dW; tau=integral(theta dt); a=exp(-tau); b=s*sqrt(1-exp(-2tau))`|`coefficients: exp(-t), s*sqrt(-expm1(-2*t)); s=50/255`|一致|
|前向扰动|`X_tau=a*R+b*epsilon`|`a,b cast to R.dtype; a*R+b*epsilon; target=GTfloat32/255-B0`|一致|
|积分时钟|`tau_nodes[t]=sum(theta[1:t]*original_dt); H=tau_nodes[100]`|`DeviceSafeClock only moves canonical accumulation to CPU FP64; coefficients remain originalSDE`|一致；CPU表与P24.1逐位一致|
|训练时间|`tau=(1-U)*H, U~Uniform[0,1), tau in(0,H]`|`torch.rand([B,1,1,1],dtype=float64) on CPU; GPU transfer preserves values`|一致；400个时间精确重建|
|模型时间|`v=100*tau/H, shape[B], float32`|`embedding_time check_tau then float().reshape(-1)`|一致；1600个记录误差0|
|训练目标|`MSE(epsilon_hat,epsilon), all B,C,H,W unweighted`|`(predicted_epsilon-epsilon).square().mean()`|一致|
|epsilon→score|`score=-epsilon_hat/b(tau)`|`IRSDE.get_score_from_noise called against ContinuousEpsilonDSM.sigma_bar; cast back to epsilon dtype`|一致；条件score与边际score必须区分|
|反向SDE确定项|`x_next=x+[theta*x+sigma²*score]*delta, mu=0`|`x - (theta*(mu-x)-sigmas[t]**2*score)*(original_dt/16)`|一致；sigma²储存舍入差最大相对1.473e-7|
|随机扩散|`-sigma*sqrt(delta)*Z, sigma²=2*s²*theta`|`mean - sigmas[t]*(randn_like(x)*sqrt(dt)); dt=original_dt/16`|一致；随机项负号是冻结实现，并非符号错误|
|K16子步|`delta=original_dt/16; h=theta[t]*delta; tau_before=tau_nodes[t-1]+h*j, j16..1`|`100 intervals*16, positive decreasing networktau; output belongs tau_before-h`|一致；存储std是更新后，存储tau是更新前|
|末端处理|`last t1,j1 omits stochastic term; no score(tau=0)`|`return mean if final else mean-dispersion; final networktau>0, output at0`|一致；是冻结约定，未把它误称完整精确SDE|
|终端先验|`conditional q_H=N(a(H)*R,b(H)²); stationary approximation N(0,s²)`|`x=randn_like(B0)*clock.s`|有限H近似；并非严格相等，差值见priorJSON|
|网络输入|`[x_tau,LQ4,M4,B0], zero OU mean, output dimensionless epsilon`|`context=cat([lq4,mask,base]); ResidualPrior cat([inp-cond,context]); cond=0`|一致；GT不是额外条件通道|
|输出组合|`Raw=B0+residual; DC=M4*LQ4+(1-M4)*Raw`|`原样保存Raw和DC；未观测区逐位相同`|一致；不clamp/alpha缩放/逐图归一化|

## 来源、SHA和逐函数位置

- OU坐标与系数：`/data1/tw/xishu/PAM_Training/experiments/P24_1_score_parameterization_alignment_20261118/runtime/aligned_epsilon_dsm.py:14` (SHA256 `e4da5d57e9dd2a8ea89f1c2310b3765dd0a0b80960f1d486db0126f1eba5b711`)

- 前向扰动：`/data1/tw/xishu/PAM_Training/experiments/P24_1_score_parameterization_alignment_20261118/runtime/aligned_epsilon_dsm.py:22` (SHA256 `e4da5d57e9dd2a8ea89f1c2310b3765dd0a0b80960f1d486db0126f1eba5b711`)

- 积分时钟：`/data1/tw/xishu/PAM_Training/experiments/P25_0_full_model_interface_data_freeze_audit_20261118/runtime/route_a_integration.py:8` (SHA256 `65462d385d75b1ea65ecad0da80980f32ac0df0e01701df8aada002fca01ade9`)

- 训练时间：`/data1/tw/xishu/PAM_Training/experiments/P24_1_score_parameterization_alignment_20261118/runtime/aligned_epsilon_dsm.py:24` (SHA256 `e4da5d57e9dd2a8ea89f1c2310b3765dd0a0b80960f1d486db0126f1eba5b711`)

- 模型时间：`/data1/tw/xishu/PAM_Training/experiments/P24_1_score_parameterization_alignment_20261118/runtime/aligned_epsilon_dsm.py:21` (SHA256 `e4da5d57e9dd2a8ea89f1c2310b3765dd0a0b80960f1d486db0126f1eba5b711`)

- 训练目标：`/data1/tw/xishu/PAM_Training/experiments/P24_1_score_parameterization_alignment_20261118/runtime/aligned_epsilon_dsm.py:27` (SHA256 `e4da5d57e9dd2a8ea89f1c2310b3765dd0a0b80960f1d486db0126f1eba5b711`)

- epsilon→score：`/data1/tw/xishu/PAM_Training/experiments/P24_1_score_parameterization_alignment_20261118/runtime/aligned_epsilon_dsm.py:17` (SHA256 `e4da5d57e9dd2a8ea89f1c2310b3765dd0a0b80960f1d486db0126f1eba5b711`)

- 反向SDE确定项：`/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/utils/sde_utils.py:181` (SHA256 `b05778ef8be2e597ddadbf047481e71b3c6fe31e45638a63b3628dc2c1f0a924`)

- 随机扩散：`/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/utils/sde_utils.py:187` (SHA256 `b05778ef8be2e597ddadbf047481e71b3c6fe31e45638a63b3628dc2c1f0a924`)

- K16子步：`/data1/tw/xishu/PAM_Training/experiments/P25_1_residualprior_eps_dsm_pilot_20261118/runtime_recovery_v2/p251_evaluate.py:13` (SHA256 `88d735599d05df9067d66948f9e9bf7a7c5870fecee1ffa37726455bd3eb2e7f`)

- 末端处理：`/data1/tw/xishu/PAM_Training/experiments/P24_1_score_parameterization_alignment_20261118/runtime/aligned_epsilon_dsm.py:29` (SHA256 `e4da5d57e9dd2a8ea89f1c2310b3765dd0a0b80960f1d486db0126f1eba5b711`)

- 终端先验：`/data1/tw/xishu/PAM_Training/experiments/P25_1_residualprior_eps_dsm_pilot_20261118/runtime_recovery_v2/p251_evaluate.py:13` (SHA256 `88d735599d05df9067d66948f9e9bf7a7c5870fecee1ffa37726455bd3eb2e7f`)

- 网络输入：`/data1/tw/xishu/PAM_Training/experiments/P22_NAFNet_IRSDE_residual_prior_20261116/runtime/p22_residual.py:14` (SHA256 `2fccc3131a640b74d0a58ef98b1c57ad32054042b5fa2c42cbb98f53d593e041`)

- 输出组合：`/data1/tw/xishu/PAM_Training/experiments/P25_1_residualprior_eps_dsm_pilot_20261118/runtime_recovery_v2/p251_evaluate.py:56` (SHA256 `88d735599d05df9067d66948f9e9bf7a7c5870fecee1ffa37726455bd3eb2e7f`)

## Shape / dtype / device契约

|函数/调用|输入|输出|
|---|---|---|
|FrozenTrain.__getitem__|冻结文件：GT派生残差npy、B0npy、LQ4uint8、M4uint8|CPU float32 [1,256,256]；GT不在模型额外通道|
|collate|4条CPU记录|CUDA0 float32 [4,1,256,256]|
|sample_training_times|B4；CPU RNG|CPU float64 [4,1,1,1]，reshape[4]后传GPU|
|perturb|R/epsilon FP32 BCHW；tau FP64 B111同设备|FP32 BCHW，同R设备|
|EpsilonPrior.forward|x/LQ/M/B FP32 BCHW；tau FP64 [B]|epsilon_hat FP32 BCHW；内部四通道intro|
|loss|epsilon_hat/epsilon FP32 BCHW|FP32 scalar|
|epsilon_to_score|epsilon_hat FP32 BCHW；tau FP64 B111|FP32 BCHW同epsilon设备，b计算允许FP64|
|actual k16|固定真实样本条件FP32 [1,1,256,256]；原种子|FP32残差/Raw/DC；每步std汇总FP64|
|reverse_step|x/score同形FP32 CUDA；index整数；k16|FP32同形，保持真实IRSDE运算顺序|

CPU新测试采用独立FP64小张量/标量参考；不等于已验证GPU逐位重放。sigma表中的FP32舍入被单列且在预先声明容差内，不把舍入误差称为新的数学参数化。

## 数据语义

所有4296个Train残差目标逐元素等于GTuint8/float32(255)-OOF12k B0；39个monitor以冻结B12k计算同尺度GT-B0。mask=1为4×4 phase00实际观测，共4096点；mask=0为61440个未观测点。观察点LQ与GT最大差0。LQ在未观测点可以非零，不假定它是零填充稀疏图，更没有将它清零。B0及有符号残差可越出[0,1]，本阶段未裁剪。

## 一致性结论与边界

源码/公式、CPU独立参考、完整1600点网格审计未发现未解释差异；终端stationary prior是明确的有限H近似。上述结论不测量实际Checkpoint100的score估计误差，也不证明所有GPU浮点轨迹可逐位重现。
