# P25.1-R2 输出路径静态审计

本文件只读源码和Checkpoint；未实例化模型、未执行任何forward/backward。以Checkpoint100代码manifest锁定训练V1，以Stage2 code manifest锁定诊断入口及recovery_v2。

|节点|实际路径/表达式|静态结论|
|---|---|---|
|外部epsilon入口|EpsilonPrior.forward(x,LQ4,M4,B0,tau)|x/条件FP32 BCHW；时间为连续tau|
|时间映射|embedding_time=100tau/H；float32 [B]|同一冻结时钟|
|四通道|context=cat([LQ4,M4,B0]); cat([inp-cond,context]); cond=0|严格[x_tau,LQ4,M4,B0]|
|intro|Conv2d(4,width64,3,padding1)|四通道经同一卷积进入特征|
|Encoder/Middle/Decoder|NAFBlock([feature,time_embedding])，down/up及encoder skip|所有块有时间分支；不等于已证明条件被有效利用|
|块内部|LayerNorm→时间scale/shift→卷积/SimpleGate；beta/gamma残差门控|有学习型乘法门控与内部归一化，不能忽略；没有证据证明它们造成最终幅度压缩|
|最后输出头|ending Conv2d(64,1,3,padding1)；weight[1,64,3,3], bias[1]|线性无界输出|
|return|ending(x)[...,:H,:W]|只裁回空间尺寸；无sigmoid/tanh/clamp、末端LayerNorm、固定epsilon乘数或inp相加|

- training.wrapper：`/data1/tw/xishu/PAM_Training/experiments/P25_1_residualprior_eps_dsm_pilot_20261118/runtime/p251_model_data.py:9–16`；SHA `729fea2e6a7d5efbd8d4e8f976e643d84104fd25cc337bbf073b6aa50d16f000`

- stage2.wrapper：`/data1/tw/xishu/PAM_Training/experiments/P25_1_residualprior_eps_dsm_pilot_20261118/runtime_recovery_v2/p251_model_data.py:9–16`；SHA `144fd47a70e57f311c6e565d87223d0703d9b677c3f6a9b4bb4dcc78a7544e9f`

- ResidualPrior.init：`/data1/tw/xishu/PAM_Training/experiments/P22_NAFNet_IRSDE_residual_prior_20261116/runtime/p22_residual.py:11–13`；SHA `2fccc3131a640b74d0a58ef98b1c57ad32054042b5fa2c42cbb98f53d593e041`

- ResidualPrior.forward：`/data1/tw/xishu/PAM_Training/experiments/P22_NAFNet_IRSDE_residual_prior_20261116/runtime/p22_residual.py:14–23`；SHA `2fccc3131a640b74d0a58ef98b1c57ad32054042b5fa2c42cbb98f53d593e041`

- NAF.init：`/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/config/models/modules/DenoisingNAFNet_arch.py:88–146`；SHA `3d0a6987c4d7c476fa1ed34a9b392fc68d335af598e442b09822495573b4f6ec`

- NAF.padding：`/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/config/models/modules/DenoisingNAFNet_arch.py:185–190`；SHA `3d0a6987c4d7c476fa1ed34a9b392fc68d335af598e442b09822495573b4f6ec`

- block.init：`/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/config/models/modules/DenoisingNAFNet_arch.py:15–47`；SHA `3d0a6987c4d7c476fa1ed34a9b392fc68d335af598e442b09822495573b4f6ec`

- block.time：`/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/config/models/modules/DenoisingNAFNet_arch.py:49–52`；SHA `3d0a6987c4d7c476fa1ed34a9b392fc68d335af598e442b09822495573b4f6ec`

- block.forward：`/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/config/models/modules/DenoisingNAFNet_arch.py:54–84`；SHA `3d0a6987c4d7c476fa1ed34a9b392fc68d335af598e442b09822495573b4f6ec`

- LayerNorm.forward：`/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/config/models/modules/module_util.py:75–79`；SHA `02e255b10f3f61fa785f3e6b1f096726bf52326f846e9529b30ba52c8dc44d86`

- SimpleGate：`/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/config/models/modules/DenoisingNAFNet_arch.py:10–12`；SHA `3d0a6987c4d7c476fa1ed34a9b392fc68d335af598e442b09822495573b4f6ec`

- time.embedding：`/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/config/models/modules/module_util.py:34–41`；SHA `02e255b10f3f61fa785f3e6b1f096726bf52326f846e9529b30ba52c8dc44d86`

## 参数证据

ending.weight 当前std=0.0252655889318、L2=0.606431598428；已核验初始std=0.0247091303615；真实参数差L2=0.0881425474587。bias从0.00712253153324变化至0.00825761817396。所以它既不是全零输出头，也不是从未发生参数变化的输出头。

72个beta/gamma门控张量的历史初始值全部为0，Checkpoint100中每个张量都含非零值，当前L2范围[0.02009667030564968, 0.06943072857817016]。这是源码与保存参数可证明的结构/训练事实，不等于已定位压缩根因。零门控使初始块走恒等残差路径；后续时间分支的实际作用仍需激活/消融证据，当前没有做新forward。

历史合成I/O文件的core SHA与正式seed777初始化审计逐位相同，故可作为只读初始参数参照；没有将其作为warmstart、没有load_state_dict进模型、没有用新随机初始化冒充初始权重。

## 判断

未发现最终输出路径上的固定常数缩放、限幅激活或错误返回通道。块内归一化和学习型门控确实存在，但仅凭当前参数/预测std不能证明其因果作用，也不能宣称架构没有任何动态压缩效应。
