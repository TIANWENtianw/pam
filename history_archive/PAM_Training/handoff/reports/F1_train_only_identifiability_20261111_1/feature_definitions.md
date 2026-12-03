# 无 GT 输入特征设计

本文件仅为预登记设计，未计算特征或筛选方向。新增公式均为 exploratory。尺度 1、2 px 沿用归档；GT 不进入特征。B、D、LQ 均 Raw/255，无 clip；M[y,x]=1 当且仅当 y,x 均为4的倍数。统计 float64，eps=1e-12。

|特征|公式|预登记方向|
|---|---|---|
|residual_signed|D-B|two-sided|
|residual_abs|abs(D-B)|negative|
|residual_mean|Gaussian_sigma(R)|two-sided|
|residual_variance|max(Gaussian_sigma(R^2)-Gaussian_sigma(R)^2,0)|negative|
|B_gradient_x|B[y,min(x+1,W-1)]-B[y,x]|two-sided|
|B_gradient_y|B[min(y+1,H-1),x]-B[y,x]|two-sided|
|B_contrast|sqrt(max(Gaussian_sigma(B^2)-Gaussian_sigma(B)^2,0))|two-sided|
|B_highpass_energy|Gaussian_sigma((B-Gaussian_sigma(B))^2)|two-sided|
|IR_HF_increment|Gaussian_sigma((D-Gaussian_sigma(D))^2)-Gaussian_sigma((B-Gaussian_sigma(B))^2)|two-sided|
|residual_coherence|abs(Gaussian_sigma(R))/(Gaussian_sigma(abs(R))+eps)|positive|
|observation_advantage|K_sigma(M*abs(B-LQ))/K_sigma(M)-K_sigma(M*abs(D-LQ))/K_sigma(M)|positive|
|observation_error_B|K_sigma(M*abs(B-LQ))/K_sigma(M)|two-sided|
|observation_error_D|K_sigma(M*abs(D-LQ))/K_sigma(M)|negative|
|distance_observation|min_q_in_M Euclidean_distance(p,q)|negative|
|B_baseline|Gaussian_sigma(B)|two-sided|
|D_baseline|Gaussian_sigma(D)|two-sided|
|LQ_baseline|Gaussian_sigma(LQ)|two-sided|

Gaussian 使用 reflect、truncate=4；K 为同一核，观测残差仅在 M 处计算后归一传播。不得以重复 LQ 的非观测像素增加测量分母。two-sided 方向同时报告，不事后选择较好一侧为发现。距离按有限图像中真实观测坐标求最小值。

Train 分位阈值在读标签前冻结，不使用 Dev。相等标签单列。胜率、净收益及其正负质量须同时给像素池和来源组等权结果；组内分母为零跳过并报告有效组数。

历史分层参考 P0_P1_background_ridge_validation 的 scripts/bg_common.py：暗区 max5x5(uint8 GT)<=12，nearest；细脊使用四个横断方向、±2对比>=2、沿脊邻点>=中心−2，排除2px边界。63–129骨架/弱脊及分叉交叉双峰须沿用历史拓扑代码，当前未执行，不能把线响应称作真实血管。评价分层允许 Train GT，部署特征不允许。
