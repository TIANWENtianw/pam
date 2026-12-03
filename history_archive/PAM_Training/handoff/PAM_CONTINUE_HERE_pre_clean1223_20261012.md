# PAM当前接续入口：20k直接GT调度对照已最终复核，增益失败

更新时间：2026-10-12T23:07:02.613516+08:00（香港时间）。本实验没有活跃训练，不要重复启动旧控制器。CURRENT_STATE.json是快照，新增final_review为最终判定；旧launch/status的待视觉原始记录保留。

服务器10.26.37.52，用户momi，密码仅交互输入，不写文件、配置或日志。项目：/data1/tw/xishu/PAM_Training
最新run：/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/direct_gt_cosine20k_seed12345_v1_20261012

先读：
- /data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/direct_gt_cosine20k_seed12345_v1_20261012/final_review/20k调度对照最终复核与下一步.md
- /data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/direct_gt_cosine20k_seed12345_v1_20261012/final_review/final_review.json
- /data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/direct_gt_cosine20k_seed12345_v1_20261012/final_review/13来源误差与人工核查清单.csv
- /data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/direct_gt_cosine20k_seed12345_v1_20261012/final_review/zero_training_diagnostic.json

正式20k+13预检共20013更新已完成。独立复算420预测对和201采样摘要点匹配；解析学习率、原初始化/84对0步预测、数据/x8及断点状态通过核查。固定9三个页面已直接查看，63显示图块与原始数组/尺度一致。无严重新增伪影，但无稳定增益。

新T_max20k：SSIM0.645405503、missing MSE0.00586187201。旧同seed700k前缀20k：SSIM0.650898946、missing MSE0.00580338813。新SSIM−0.005493443、missing MSE+1.00775%，仅1/9组SSIM改善。冻结进一步改善门槛失败，停止调度尝试；其仍优于线性基本门槛，不将其解释为直接GT无效。

保留原全训练direct GT两种子20k作为主基线。前一轮锚点条件IR-SDE20k失败也已关闭，不重启。禁止挑5k/10k替代20k、放宽门槛、追加种子、延长训练或自动扫衰减周期。

已完成零训练13来源误差审计：原direct已测点MSE6.694e-6，未测点0.005803388；仅替换已测点对整体MSE的最大改善约0.00183%，对missing MSE为零。GT>.35亮度代理分层平均面积5.92%、平方误差23.1%；它不是血管或组织标签，多数误差仍在其外。优先核查密集来源s5c412ac191b8，同时保留全部84和9组，不因误差自动删数据。CSV中专家GT/细支/高亮分类仍空，不能伪称专家标注已完成。

下一步：来源级核查可辨细支、密集交叉/GT歧义与真实高亮组织，明确MAP/JPEG模拟x8任务的可观测与GT约束，再另外冻结一个针对已确认缺陷的方案和预算。当前没有部署新的训练，也没有要求打开最终测试。

只使用用户允许且空闲的GPU2/3，不操作GPU0/1及他人任务。禁止解码/评分封存500最终测试和封存源MAP。只安排服务器一次性任务，不设本地自动化/通知。重复开发84和训练种子不能证明独立测试、统计泛化、收敛或真实解剖恢复。

原论文：handoff/references/main.pdf；历史累计报告：handoff/reports/累计工作总结与研究主线.md（顶部已更新本轮结论）；旧接续入口备份PAM_CONTINUE_HERE_pre_schedule_final_20261012.md。各run原始证据、日志与权重均保留，不删除。
