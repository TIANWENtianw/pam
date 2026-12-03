# E3 方法与接口规范
**冻结设计草案；training_authorized=false。** 首轮只有NAFNet-B0，不新增结构模块。对应CPU参考 scripts/e3_contract.py 是小规模接口实现；不是生产训练入口。

## 数据与前向
训练数据显式从S4 Train清单读同一GT：O4=A4(GT)，O8=A8(GT)，NN重复得到LQ4/LQ8。GT只进入监督和已冻结评价；教师仅接收LQ4，学生仅接收LQ8。固定phase00，禁用新增强。

|张量|shape（含batch B）|数值|
|---|---|---|
|GT、LQ4、LQ8、t0、s、w|B×1×256×256|原图uint8→float32/255；s/t0保持Raw；w∈[.1,1]|
|O4|B×1×64×64|4096独立观测|
|O8|B×1×32×32|1024独立观测，O4[...,::2,::2]|
|encoder e0/e1/e2/e3|B×32×256² / B×64×128² / B×128×64² / B×256×32²|只审查尺度，首轮不蒸馏特征|
|middle|B×512×16×16|不作为推理附加条件|

CPU接口 StudentInference.__call__(observed8)→raw预测，TeacherInference.__call__(observed4)→raw预测。未来骨干 API forward(lq)→image；不传GT、mask、采样率标识或教师特征。训练loss接口可以有GT，与推理API严格分开。任何未来空间增强须先变换GT，再分别采样两路。对原生网格直接flip/90度旋转不保持phase00；转置可保持两路对称phase00，因此D1仅用转置探测教师稳定性。

## 目标与损失
B8: s=S(E8(O8))，LGT=mean|s−GT|。T4独立直接监督，t=T(E4(O4))。B8、T4及D0/D1均从同一新theta0开始，禁止让蒸馏学生多继承B8的12k训练。教师只在其固定终点通过门槛后冻结，eval/no_grad，不更新。

D0：w=1。D1：教师身份视图目标仍为t0，与D0完全相同，只改变权重：
t0=T(LQ4)；t1=transpose_back(T(transpose(LQ4)))；
d=|t0−t1|；w=stopgrad(clip(exp(−d/tau),.1,1))。
tau训练前尚无数值：教师冻结后，仅在Train每Patch用SHA256(patch_id,seed20261106)确定的64个均匀坐标取d，共433152数；tau=max(P75(d),1/255)，固定保存清单/种子/算法/哈希。无GT误差、无Dev校准。D1不把第二视图平均到目标，不做学生增强。代理过于均匀或饱和时保持D1未发布，不靠Dev调tau。

Lout = batch_mean[sum_pixel(w|s−stopgrad(t0)|)/sum_pixel(w)]。
L = (LGT + lambda_out Lout)/(1+lambda_out)，lambda_out=.05，lambda_feat=0。
此处对任务书建议的未归一化和式做了显式归一化：同一D0/D1规则；教师=GT且w=1时恰好退化为原GT监督，避免单纯梯度尺度混淆。lambda=0时不读取教师或权重、数值精确退化为LGT。权重有.1下界，分母严格正，不靠eps掩盖非法权重。每Patch独立归一化，再等权batch平均，不能让高权重和的Patch占优。
教师/权重全部detach，rho取绝对值。归一化前教师/GT单像素系数比≤lambda/w_min=.5，小于1；无约束逐像素加权L1的中位解仍为GT。这只是限制教师标签覆盖力度，不保证有限网络、有限训练的保真或增益。D0/H2可能完全失败。D1和完美教师组合也可能只是GT空间重加权，条件性G1以同一w、GT替代教师目标排除此归因混淆。

若改用含|T−GT|的w，禁止直接用训练内拟合误差：须Train内source/content二部图并集连通块5折OOF。已生成纯元数据草案246块，折Patch数1368/1368/1344/1344/1344，不改变Train/Dev。每折教师只在其余4折训练12k，共额外60k；只预测未见来源/内容块。D0_OOF/D1_OOF须共享相同OOF目标，不能把D1_OOF对全Train教师D0当单因素对照。其样本量与教师训练分布变化仍需报告；无OOF预算就继续默认无GT代理或暂缓D1。

## 未来训练伪代码（本轮禁止执行）
1. 冻结本设计人工审核后的版本与数据哈希；用隔离的新role-aware训练入口。
2. 固定theta0、6768顺序、PCG64批次和优化设置，B8/T4各12k成功更新。两者只改变E8/O8与E4/O4。
3. 只评价12k终点，按共同M8和固定结构规则判H1；失败即停。
4. 冻结T4；D0从theta0开始，每批只更新学生，GT+输出蒸馏；12k终点判H2，失败即停。
5. 在Train校准tau并做代理入门检查；D1从theta0开始。每批先no_grad计算两教师视图和w，再同一t0蒸馏，仅更新学生；12k终点与D0比较H3。
6. 若D1通过且需要归因于教师知识，另行批准G1同权重GT控制。未做G1时仅可报告加权混合目标的总体效果。

所有路无feature/Hessian/gradient/HQ额外损失、无观测点替换，保持输出Raw。学生部署只保留Student(theta_Dx)与E8，移除Teacher、O4、tau、w、GT和训练清单；一次O8输入即可前向。

## 公平评价及保真判据
每路包括T4都用同一M8计算Observed8/Missing8。另外分M8(1024)、C=M4−M8(3072)、U4(61440)记录误差；T4原生M4指标只作明确标记的辅助项。全图MSE=(E_M8+3E_C+60E_U4)/64，Missing8=(3E_C+60E_U4)/63。学生在C的改善是学习结果，不能称推理直接观察到C；U4改善更不能当无条件可恢复证明。
data_range1、不clip、不逐图归一化，PSNR先逐Patch计算再Patch→source→内容组等权，SSIM复用sigma1.5 Gaussian原代码。冻结81ROI/223单峰/155双峰，Profile MAE计算全部线；失败、单峰资格率、双峰两峰匹配率、固定GT峰谷误差均保留。FWHM/峰距/谷深只在可测时报告并附资格/分母，不能只用共同有效子集宣布成功。“两峰valid”还需同时检查谷深/塌陷状态，不能等同完整解析。
暗区固定GT局部5×5最大≤.05，错误亮响应pred>.1、正超调mean(max(pred−GT,0))；保留旧dark Laplacian诊断。双尺度HF新定义为Hsigma(z)=z−Gaussian_sigma(z)，sigma=1/2px、reflect边界，比较MSE(Hsigma(pred)−Hsigma(GT))，不是能量增加。其历史基准值为N/A，本轮未读预测重算。
每个指标均按来源/9内容组报告方向和量级；不把Patch/像素/随机种子当动物。候选宽度/连通/峰谷是自动数字代理，解剖标注仍待人工。预登记列有数值停止门槛草案，不满足或必需指标N/A即不发布下一路；禁止延长训练、临时选Dev最佳或改ROI。
