# 当前：标准NAFNet双种子20k已完成并结项（2026-10-21）

GPU2/seed23456与GPU3/seed12345均已完成20k及CPU审计，所有本实验控制器/worker已退出。每路20,013，总40,026更新全部使用完，剩余0。没有重新启动、追加或安排本地自动化。

本地独立复算与固定9实际目视已完成：数值均未通过，基本视觉通过，联合不通过，不替换ConditionalNAF直接GT固定avg20k基线。12345：SSIM+.002634313、缺失MSE下降1.6007%、9/9组SSIM改善；23456：SSIM-.002132470、缺失MSE下降1.1054%、0/9组改善。不能挑种子或10k中间值代替预先冻结20k主终点。两架构不同且参数量不同，不是纯时间条件消融。

最终报告：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/standard_naf20k_parallel_v1_20261020/independent_review_20261021/标准NAFNet双种子20k_最终报告.md`。
联合最终判定：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/standard_naf20k_parallel_v1_20261020/final_review.json`；结项状态：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/standard_naf20k_parallel_v1_20261020/closure_status.json`。
两子run的原queue.json/decision.json及联合旧queue保留历史“等待目视”快照；最终状态以上述final_review与closure_status为准，不据旧快照重新启动。

用户现要求人工查看降采样前GT。当前实际评价使用的84张开发验证GT原PNG已按白名单下载本地（256裁片、13来源9组），不是完整源MAP或封存500最终测试。所有原PNG字节和评分GT像素一致；本地有可勾选页面、7张总览及CSV。本轮两个临时下载包已按SHA校验删除；原数据/模型/日志/预测均保留。

下一步等待用户返回筛选CSV/编号：记录保留/排除理由，另存新的开发分析子集，保留原84全量结果，先复用既有预测做零训练分层复核。不把删掉困难图后的指标提高写成模型提升；不把已反复开发的84改称全新测试；不自动改训练集/数据对或启动新训练。封存500和源MAP禁止访问，GPU0/1及其他任务不操作。本轮没有剩余训练预算。

旧累计总整理包仅在本地更新，服务器只有本轮必要复核与接续证据。原论文草稿及writing_*记录保留，内容不会自动补入新结论。
