# PAM直接GT D4：50k完整状态续至累计200k

用户2026-10-25明确同意本轮：GPU0单路，从原调度raw50k完整断点继续累计200k，新增150000正式更新+13次预检，上限150013。没有第二分支，没有自动下一项训练；不得重启旧50k控制器。GPU1/2/3及其他任务保持原样。服务器detached独立运行，不设置本地安排任务、提醒或自动监测。

项目/data1/tw/xishu/PAM_Training；run runs/pam_vessel_v1/direct_d4_extend200k_v1_20261025；code experiments/pam_direct_d4_extend200k_v1_20261025。首先读CURRENT_STATE、protocol、PREPARED、launch_receipt、queue、preflight_prefix/result、release、prefix_seed12345/initialization、status、worker_prefix.log和failure。不要重复启动。预检只用13次物理更新验证恢复与速度，正式重新加载50k源，不继承预检权重。

源为direct_d4_extend50k_v1_20261025/prefix_seed12345/checkpoint_50000.pt，SHA256 d62246779fd1c8d910aabe8af77e462c11f059ba5d9faf9e2b0d19a8cf7b8452；raw模型730387debfff8ad3cee7d3465aaa89877a884483fcd786883b193b3f5c77602b。恢复原Lion动量、双Generator、Python/NumPy/CPUtorch/CUDA全部随机状态，维持原700k解析余弦，以全局步数连续取学习率；不是200k完整退火周期。原ConditionalNAF76604929参数、model(lq,lq,1)、GT L1、6768训练、batch2、D4不变。新输出平均器固定190k:100:200k共101份FP64平均，仅次终点，不继承旧平均器、不从平均权重配raw动量开始。

用户已将现有固定26张指定为后续主要开发验证（9来源、6内容组）；名单SHA ac0fb7a23de7d406ccda6ec3e09e7bc9b6b4af2152ef54992001a9685d00a98e。84张原验证仍完整推理归档，作为历史次要参考，不能修改旧冻结协议或把旧失败重写成功。全部指标先裁片来源内平均，再来源在内容组内平均，最后六组等权；不是26张简单平均。训练/验证名单、x8采样和固定9/ROI均未改变。

正式新增0步必须逐数组复现源raw50k的84个GT/LQ/预测后才开始更新。75k/100k/150k/200k评估与保留里程碑；每1k保存覆盖完整rolling状态，原始200k为主终点，不挑中间最好。数值采用门槛已预先冻结：固定26相对raw50k和average50k两参考均PSNR至少+.05dB、SSIM至少+.003、缺失位置MSE至少降2%、至少4/6组SSIM改善。参数平均作为次终点单列；原始和平均不得混用。达到200k后即结束，不自动延长预算或换模块。趋势停滞如实报告，不承诺训练更长能解决信息缺失。

阶段完成后下载协议、预检、决策、summary、逐图指标、原始预测NPZ、固定样例、日志、采样摘要、平均元数据、断点元数据；无需下载巨大训练权重。独立复算配对/x8、指标层级、全200k两Generator抽样序列和物理intent/completed预算。固定26全部浏览，重点对照既有targetfixed9及visual_plan.json六个固定ROI；灰度[0,1]、绝对误差[0,.2]，检查弱细支遗漏、密集间隙融合和新伪桥接。数值通过与视觉改善分开记录，不能把变锐、多画线或高SSIM说成真实解剖恢复。

禁止读取/解码/评分最终500测试和封存源MAP。仅使用现有已准入的6768训练+84验证PNG。单训练种子、重复开发验证不能证明独立泛化、收敛、论文完整复现或真实解剖。故障保留现场，无自动恢复，先核对全部完整状态、随机状态、日志预算和进程身份，再判断是否可在剩余额度内恢复；不盲目重跑。密码只用交互输入，不存文件、配置、日志。本地关闭不影响服务器独立进程，但关闭期间无法保证监测和通知。
