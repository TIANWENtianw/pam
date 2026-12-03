# PAM当前接续入口

快照：2026-10-15T22:15:05.923055+08:00，不是实时状态。最新运行`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/phase_adapter2k_fork20k_v1_20261015`两臂各2k训练已完成、含预检4026执行已用完，原控制器和worker已退出。没有新的训练启动。

原queue仍保留`failed_preserve_scene`：这只是CPU初始化优化器哈希重建漏字段，不是训练失败。补充CPU复核已修复，冻结代码、协议、失败现场和权重未覆盖。正式结果见`/data1/tw/xishu/PAM_Training/handoff/reports/phase_adapter_home_review_20261015/final_review.json`及`复核结论与2k预算说明.md`。

Phase22k SSIM0.648497795；Control22k0.648183479；原20k0.650898946。相位对control仅+0.000314316，missingMSE反增0.0212%；相对原20k SSIM下降0.002401152、missingMSE增0.4171%。9/9组相对control微升，0/9组胜原20k。冻结数值门槛未通过，固定9无严重新增伪影但弱细支/圆滑/融合仍在，本轮短筛关闭。

服务器完整断点和本地336预测独立复核均完成。相位模块5个张量均更新，冻结权重/buffer/历史动量完全不变。2k只回答早期信号，不能证明充分训练或否定整个方向，不许把短筛负结果写成方法无效。不能自动延长、重跑launch/worker、换模块或重启历史任务；任何更长确认先另定有限协议与预算。

仅允许处理本实验；GPU0/1和其他任务不动，最终500/封存MAP不访问；无本地自动化、通知或云任务。先读CURRENT_STATE.json和本轮最终报告，旧20261013与18:45运行快照为历史。
