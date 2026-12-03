# P25.1-R2 输入与时间条件静态审计

|核对项|结果|证据边界|
|---|---|---|
|输入顺序|[x_tau,LQ4,M4,B0]；OU cond=0|训练与Stage2 wrapper函数源文相同|
|epsilon语义|dimensionless epsilon；unweighted BCHW epsilon MSE|训练loss无输出额外变换，Stage2原样记录pred|
|OU前向|a=exp(-tau),b=(50/255)sqrt(1-exp(-2tau))|780个保存x_tau与CPU FP32表达式逐位一致，最大误差0|
|残差|GTuint8→float32/255−B0；identity signed|不clamp、不逐图归一化|
|dtype/device历史|Train B4、Stage2 B1；模型输入输出FP32 CUDA0；tau时钟FP64|本阶段只在CPU读数组/参数，没有执行这些GPU调用|
|模型/权重|相同EpsilonPrior/ResidualPrior定义；Stage2读取正式CP100|训练1–100期间权重本来逐步变化，不声称每个训练batch都用CP100|
|条件路径|LQ4/M4/B0经context拼接进入intro，时间经SinusoidalPosEmb及每个NAFBlock的scale/shift|路径可达不证明有效使用；没有条件或时间消融|
|边界/padding|同一check_image_size；4encoder阶段，padder16，256整除无新增边界像素|源码+冻结shape检查，不是新网络重放|
|mask|1为观测4096点，0为未观测61440点|LQ4未观测点可非零；未人为清零|
|Train/Validation条件|Train是OOF12k；monitor是冻结路由B12k|冻结协议差异，不能混称完全相同的条件张量|

- training.dataset：`/data1/tw/xishu/PAM_Training/experiments/P25_1_residualprior_eps_dsm_pilot_20261118/runtime/p251_model_data.py:30–42`；SHA `729fea2e6a7d5efbd8d4e8f976e643d84104fd25cc337bbf073b6aa50d16f000`

- training.collate：`/data1/tw/xishu/PAM_Training/experiments/P25_1_residualprior_eps_dsm_pilot_20261118/runtime/p251_model_data.py:52–55`；SHA `729fea2e6a7d5efbd8d4e8f976e643d84104fd25cc337bbf073b6aa50d16f000`

- training.loss：`/data1/tw/xishu/PAM_Training/experiments/P25_1_residualprior_eps_dsm_pilot_20261118/runtime/p251_model_data.py:17–23`；SHA `729fea2e6a7d5efbd8d4e8f976e643d84104fd25cc337bbf073b6aa50d16f000`

- training.wrapper：`/data1/tw/xishu/PAM_Training/experiments/P25_1_residualprior_eps_dsm_pilot_20261118/runtime/p251_model_data.py:9–16`；SHA `729fea2e6a7d5efbd8d4e8f976e643d84104fd25cc337bbf073b6aa50d16f000`

- stage2.main：`/data1/tw/xishu/PAM_Training/experiments/P25_1R_reverse_instability_audit_20261119/stage2_forward_only_20261119/runtime/s2_forward.py:4–65`；SHA `f5613e07a2e80e36206b582ef04af1eadbc5f9e567a1e83c559714a657661155`

- clock.coefficients：`/data1/tw/xishu/PAM_Training/experiments/P24_1_score_parameterization_alignment_20261118/runtime/aligned_epsilon_dsm.py:14–15`；SHA `e4da5d57e9dd2a8ea89f1c2310b3765dd0a0b80960f1d486db0126f1eba5b711`

- clock.perturb：`/data1/tw/xishu/PAM_Training/experiments/P24_1_score_parameterization_alignment_20261118/runtime/aligned_epsilon_dsm.py:22–23`；SHA `e4da5d57e9dd2a8ea89f1c2310b3765dd0a0b80960f1d486db0126f1eba5b711`

- clock.embedding：`/data1/tw/xishu/PAM_Training/experiments/P24_1_score_parameterization_alignment_20261118/runtime/aligned_epsilon_dsm.py:21–21`；SHA `e4da5d57e9dd2a8ea89f1c2310b3765dd0a0b80960f1d486db0126f1eba5b711`

- epsilon.loss：`/data1/tw/xishu/PAM_Training/experiments/P24_1_score_parameterization_alignment_20261118/runtime/aligned_epsilon_dsm.py:28–28`；SHA `e4da5d57e9dd2a8ea89f1c2310b3765dd0a0b80960f1d486db0126f1eba5b711`

## 保存重复的输入响应

195个固定来源组/时间单元，每单元4次噪声；读取现有输入与输出，形成1170对重复、两个区域共2340行统计。所有重复对的epsilon_hat差异RMS都非零，支持模型对变化的x_tau有响应。未新增消融forward，不能据此证明对LQ4/M4/B0/时间的使用程度，也不能排除输入利用仍不足。

## 未完成、未声称的复现

Stage2没有为每次调用另存LQ4、M4、B0的CUDA张量。这里核对了来源文件SHA、静态读取转换路径、mask语义和保存x_tau数值；没有声称逐元素独立重放所有CUDA条件张量、padding后中间激活或权重敏感度。训练没有保存逐样本/分tau loss，无法从batch均值和已知tau唯一分解。
