# P25.0 整网接口与训练数据冻结审计结果

完成时间：2026-11-18T19:43:10.003256+08:00。**technical_audit_status=PASS**；**p25_1_launch_status=NOT_AUTHORIZED**。本轮审计已完成，停在训练审批前。

## 结果与有效范围

真实ResidualPrior完整网络参数76,606,081，可训练参数同数；seed777新初始化，未加载旧20-update权重。B=1、B=4、255×253 padding/cropping的合成forward通过。intro前hook逐元素确认[x_tau,LQ4,M4,B0]，time_mlp前hook确认每样本独立非整数时间、shape B和float32/CUDA0。
B=4合成epsilon MSE=1.00409341，668个梯度张量均存在且finite，全局梯度范数1.23220481。权重前后SHA完全一致：`c93577c5ea66e2dff7bfff9b1303d78b6939a8d7f8e2659c59e412aa5273d659`。没有创建optimizer、没有step或新checkpoint。
输出epsilon的含义由唯一MSE计算图与接口定义；这是未训练随机网络的接口审计，不是已学会预测epsilon、PAM恢复有效或std42问题已解决的证据。

## 设备修正与K16

复现了P24.1原适配器的GPU构造错误：CPU零张量与CUDA theta表直接cat。原分支停止并保留BLOCKED证据。仅在P25.0独立DeviceSafeClock副本中把canonical时钟表放在CPU；GPU SDE系数仍留在CUDA0，十个数学/采样方法原样继承。CPU101个时钟节点与H逐位一致，CPU/GPU扰动和score验证通过；历史P24.1文件未修改。

K16在GPU0合成输入上实测100×16=1600次mock epsilon调用，1599次dispersion随机项；仅最后t1,j1不加噪声，tau严格下降且始终为正，score0调用0。theta/sigma原100物理区间和总时间未变，t_model=100tau/H为连续float32。alpha固定1，Raw/DC分开保存；4096个观测点DC=LQ，61440个未观测点DC=Raw，Raw没有被覆盖。

完整K16用解析Gaussian mock测试接口；真实完整网络只做少量合成forward/backward，未做1600次真实网络采样。没有真实PAM learned/zero/oracle推理。

## 冻结数据

|清单|样本|source_group|核验结果|
|---|---:|---:|---|
|Train OOF12k|4296|157|唯一heldout模型；base/residual哈希与逐元素恒等式通过|
|Validation B12k全量路由|936|39|复用P23冻结group路由；预测SHA通过|
|Validation B12k monitor|39|39|每组sample_id字典序首个；selection protocol先冻结|

全部4296组Train残差重新验证为float32(GT/255−base)，LQ4与GT的4×4 phase00坐标一致；signed残差保留正负，无clamp/逐图归一化。Train与Validation在sample/source/group/decodedGT哈希层面无交叉，in-sample混入0。只消费P23有效OOF清单，未使用6768/84旧配对口径或重建OOF。

39个monitor先按metadata中的source_group与sample_id冻结，再核验文件；不按GT、预测误差或图像质量筛选。Validation GT解码0，只对选定39张做文件字节SHA核对。matching B0是同sample、同routing的B12k预测。39monitor不等同完整936，也不改变P22的50k主终点。

冻结dataset仅在CPU做B1/B4 collate，输出FP32同空间的LQ/M4/base/residual；不打开GT、不调用网络。旧P22 L1/in-sample训练入口没有复用，新候选入口只有审计用epsilon MSE与受控wrapper，没有训练循环。

## 设备、预算与批准边界

当前profile为GPU0_SINGLE_CARD_DRAFT，global batch4、accumulation1、无DDP。合成GPU测试峰值allocated约10.113GiB；无AdamW状态，不能把它写成正式训练显存。GPU1–3其他作业未干预。
四卡若每卡batch1、accumulation1，global batch4；若每卡batch4，global batch16。这些只是推演，四卡未批准/未测试。P25.1必须先确认profile与预算，不会自动启动。

K16每图1600次score评估，39monitor每节点62,400次，三个节点187,200次；完整936三节点4,492,800次，本轮均不执行真实图像评估。6GPU小时只是pilot草案上限，不是实测完成保证。少量合成forward耗时只作接口参考，未据此推定全pilot壁钟。

后续主指标仅冻结定义：delta_MAE=MAE(ResidualPrior Raw)−MAE(matching B0 Raw)，Raw未观测域、来源组等权，负值更好。辅助HP/gradient/direction及score统计待批准阶段再算；本轮没有PAM性能结果。

## 交付和完整性

P24.1交付62项通过核验；结束时52项历史来源资产及18,199项数据依赖逐文件SHA复核差异0。没有复制大型checkpoint或P23全目录，未修改历史代码、权重、数组或manifest。
服务器目录：`/data1/tw/xishu/PAM_Training/experiments/P25_0_full_model_interface_data_freeze_audit_20261118`。原GPU构造失败、独立单变量修正、完整hook/梯度、K16轨迹、两份冻结CSV、配置/代码哈希与验收矩阵均已记录。
