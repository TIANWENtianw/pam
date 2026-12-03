# PAM接续入口：数据对照运行中，毕业设计研究主线已重新整理

更新：2026-10-13T00:02:49.573409+08:00香港时间。本文件是快照，先查实时JSON，不重复启动。
服务器10.26.37.52、用户momi；凭据只交互输入，禁止文件/日志保存。
项目/data1/tw/xishu/PAM_Training。当前run /data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/direct_gt_clean1223_match_v1_20261012，代码/data1/tw/xishu/PAM_Training/experiments/pam_direct_gt_clean1223_match_v1_20261012。

GPU2独立后台控制器1245958、worker1245974，fresh12345直接GT，B1223/62来源/47组，同84/13来源/9组验证；正式20k+预检13=20013上限。这是最后数据质控策略诊断，不是创新模块。保持原76M ConditionalNAF、Lion batch2、700k余弦前缀和GT L1；与全6768相比覆盖/曝光同时变化，不能作纯组织质量因果。原初始化与0步全84精确匹配，独立采样/数值核查通过。
预计10月13日01:00–01:20结束，实际以状态为准。服务器按已冻结协议完成0/5k/10k/20k评价、独立CPU复算、固定9页面后停止，不追加种子/预算。本地关闭不影响，无本地自动化或周期通知。

读取launch_receipt.json、launch_status.json、preflight.json、status.json、direct_seed12345/status.json、worker.log和failure。结束后decision.json、server_review/independent_numeric_review.json、summaries.json、固定9灰度[0,1]误差[0,.2]。固定20k主终点，不挑中间最好；原冻结门槛不改。数值+视觉复核后写最终结论，不能自动启动下一轮。

本次空闲GPU3的trajectory_probe_v1_20261012只是已有700k与A20k的完整100步推理，固定9+公开59、两扰动，训练更新0，结束即退出；不是新的训练预算。检查该run receipt、independent_review及对照报告。

最新毕业设计计划：/data1/tw/xishu/PAM_Training/handoff/reports/pam_thesis_direction_20261012/毕业设计现状与下一阶段计划.md
论文16节证据卡：/data1/tw/xishu/PAM_Training/handoff/reports/pam_thesis_direction_20261012/paper-card.md；审核audit-report.json。
主要结论：长程公开代码适配复现做过，但论文正文800k/batch2与历史700k/globalbatch4不同；Fig6曲线为×2单示例的恢复100步，不是训练收敛或全测试均值。新84两种子直接GT显著优于同骨干IR-SDE20k，但不能据短预算否定长程原方法。原锚点替换μ及20k快速余弦均失败并停止。
拟议研究主线：保留μ=LQ的干净图辅助监督/共享预测头，需先最小机制对照与查新。当前尚未实现/启动，禁止将计划写成已验证创新。先收束基线与当前诊断，再单独冻结未来预算。

禁止最终500或封存源MAP解码评分、GPU0/1及其他任务。仅本实验GPU2和已结束的本次GPU3推理。原700k/旧实验文件只读；原失败控制器不重启。开发84重复使用不等于独立测试，source不等于动物，两种子不等于生物重复。
