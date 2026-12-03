# PAM当前接续入口：直接GT单因素20k调度对照运行中

更新时间：2026-10-12T20:52:29.240407+08:00（香港时间）。先读取run实时JSON，禁止重复启动。
服务器10.26.37.52，用户momi，密码由用户交互提供，不写入文件/配置/日志。
项目：/data1/tw/xishu/PAM_Training
当前run：/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/direct_gt_cosine20k_seed12345_v1_20261012
启动说明：/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/direct_gt_cosine20k_seed12345_v1_20261012/20k直接GT调度对照启动与接续.md

GPU2，fresh seed12345，固定20k；13预检已通过，总新增上限20013。控制器1244845、worker1244861已独立后台执行。模型/优化器/调度器/采样器和全部随机状态精确恢复通过，原初始化及完整84对0步预测与旧基线完全匹配；本地采样与学习率前缀已复核。GPU3未启动任务。

同6768训练/84开发/9内容组、原ConditionalNAF76,604,929参数、原直接GT L1/Lion/batch2/lr4e-5，无新模块、损失、增强、投影或转置平均。唯一训练因素：CosineAnnealingLR T_max700k→20k，eta_min1e-7不变。旧基线没有逐步批次哈希日志，以冻结算法重放和最终采样器状态匹配核对，不能声称旧逐步日志逐点验证。

预计香港时间今天22:15—22:35结束（估计）；关本地电脑不影响服务器。没有本地自动化、通知或周期任务。服务器只顺序完成预检、20k、独立CPU复算和固定9页面，然后退出等待视觉复核。

核查顺序：launch_receipt.json、launch_status.json、preflight.json、status.json、direct_seed12345/status.json、worker.log及失败文件（若有）。评估期间须看子目录计数，不凭训练步数停留误判卡死。结束后读decision.json、server_review/independent_numeric_review.json、summaries.json、per_image.json、fixed9_page1/2/3.png，按需下载四终点原始NPZ、参考NPZ、日志与断点元数据，不需巨大权重。

冻结门槛：相对同seed旧direct20k，SSIM≥0.655898946128、missing MSE≤0.005687320367、至少6/9组SSIM改善；同时SSIM≥线性+.02、missing MSE≤.95×线性、全部有限及固定9无严重新增伪影。裁片→来源→内容组分层，等权9组。灰度[0,1]、误差[0,.2]。固定20k主终点，不挑最佳5k/10k。

CPU会重算420预测对、全部数据哈希、x8配对、201全采样记录点、解析学习率曲线、原初始化/0步匹配、完整断点状态，并保存无严重伪影视觉待审核。数值与人工视觉均通过后仅提出单独seed23456确认，当前不自动开始；失败停止这一调度尝试，不放宽或延长预算。

上一轮20k锚点条件IR-SDE已数值失败并最终关闭，不重启旧控制器。其报告：/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/anchor_condition_irsde20k_seed23456_v1_20261012/final_review/20k细化最终复核与主线收敛.md。

禁止访问封存500最终测试与封存源MAP，仅操作本实验PID和GPU2，不操作GPU0/1/3其他任务。故障保留现场，完整恢复状态核对后才可考虑预算内恢复。SSH失败只说明不能核查。开发84反复复用不能称为独立测试、统计泛化、完整论文复现或真实解剖恢复。

论文及历史：handoff/references/main.pdf、handoff/reports/累计工作总结与研究主线.md、各run最终报告；旧入口备份PAM_CONTINUE_HERE_pre_cosine20k_20261012.md。当前以此入口和实时run为准。
