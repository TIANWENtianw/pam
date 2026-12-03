# PAM指标优先：完整6768直接GT，GPU0/1匹配D4对照

用户2026-10-24明确以提高PSNR、SSIM为主要目标，授权GPU0、1。本轮保持直接GT强基线路线，GPU0 identity、GPU1只加D4，各从相同seed12345原初始化20k；不是原IR-SDE、不是续训旧模型。原GPU2/3的700k任务独立继续，不修改/停止/重启它们。

项目/data1/tw/xishu/PAM_Training；本轮runs/pam_vessel_v1/direct_full_d4_match20k_v1_20261024；代码experiments/pam_direct_full_d4_match20k_v1_20261024。先读protocol、frozenInputs/code、PREPARED、launch_receipt、queue、release、preflight_identity/d4/result和两arm_seed12345/status及failure日志。禁止重复启动。当前CURRENT_STATE指针属于本轮GPU0/1；所有四张GPU的任务另见handoff/PAM_FOUR_GPU_REGISTRY_20261024.json，不能因为主flag结束就判断GPU2/3也结束。

完整6768训练/原84主开发验证/固定26次开发验证、原固定9和目标固定9均未变。不读最终500或封存MAP，不为提升分数换容易验证。原ConditionalNAF76604929、model(lq,lq,1)原始GT L1、原Lion、batch2/lr4e-5/700k余弦前缀20k、固定5000:100:20000共151份FP64参数平均，raw为次。无新增模块/损失/投影/TTA或光度增强。只改变训练GT是否在线D4；先变换最终uint8GT再生成GT[::8,::8]及nearestrepeatLQ。

parentGenerator12446与augmentationGenerator12547分开；两臂都消耗增强code。父图序列与历史最强full6768 direct20k完全相同，避免额外改变抽样次序。历史控制是否逐权重完全复现仍需核验，不能凭设计预设；新的两臂是本轮匹配对照，已有强基线另作不可弱化的参考。正式20k主平均终点，不挑中间最好。预检每臂13次含非空平均累积器的4步完整恢复比对及5份全参数CPU均值校验；预检后重新初始化。两臂总无故障执行上限40026。每次优化intent/completed日志记录物理次数，不能盲目重跑预检或恢复时漏计。

0/5k/10k/20k保存raw和可用average预测NPZ与逐图指标。每1k覆盖rolling完整断点，固定里程碑保留；含model/Lion/scheduler/FP64average/两个Generator/Python/NumPyglobal/torchCPU/CUDA。故障保留现场，无自动重试或预算外追加。time_estimate仅短预检，正式100/1000步更可靠。本地关闭不影响独立服务器会话；不设置本地自动化或提醒。

首要门槛为原84上对同期identity的PSNR至少+.05dB、SSIM至少+.003、missingMSE降2%、6/9组SSIM改善，同时对历史强基线PSNR至少+.05、SSIM至少+.003且missingMSE不恶化；固定目标26 PSNR/SSIM不低于历史强基线。只超过本轮较弱控制而未超过旧强基线，不能宣称当前指标提升。历史强基线完整6768 direct20k average：原84 PSNR24.0904408238/SSIM.6560977949，目标26 PSNR26.6020129912/SSIM.7276394189；完整逐图与来源/内容组记录在PROJECT_IMPROVEMENT_REFERENCE.json。

完成后下载协议、预检、decision/summary、各里程碑预测NPZ、逐图指标、日志、平均累计/probes和断点元数据，通常不下传大权重。独立复算84配对x8、来源→内容组等权，重算线性/最近邻，复核两臂完整父序列和两Generator、平均151参数语义。分别查看原固定9与目标9，统一灰度[0,1]/误差[0,.2]，从NPZ可重建目标9。只有数值和视觉都通过才作为候选；单训练种子和反复开发验证不证明独立测试或解剖正确。完成后报告并停止，不自动追加。


## 2026-10-25四路终点独立复核

四路已完成，无活跃训练。本轮直接GT的D4通过冻结数值和相对严重视觉退化检查；原84 PSNR24.277946/SSIM0.661094，固定26 PSNR26.759647/SSIM0.731264。无增强预测逐元素复现历史强基线。IR-SDE700k两臂仍弱于直接GT及主验证线性插值，D4数值门槛未通过。完整复核与两套固定9逐图观察见/data1/tw/xishu/PAM_Training/handoff/reviews/four_gpu_20261025。新文件reviews/home_20261025/independent_review.json写在两个run内，原协议/代码/decision未改。当前只归档，不重启旧控制器，不自动追加预算。下一项建议seed23456同协议直接GT无增强/D4各20k配对确认，尚未启动；不把常规D4直接视作毕业设计创新，也不把单种子开发验证视作独立测试。
