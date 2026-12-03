# 服务器训练监督接续入口

本轮监督的是2026-10-20标准NAFNet两路原有训练：seed23456/GPU2、seed12345/GPU3。不是旧B任务。

实时记录（每60秒更新，最大运行20小时，两路结束或失败后退出）：
- /data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/standard_naf20k_parallel_v1_20261020/supervision/训练监督与接续.md
- /data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/standard_naf20k_parallel_v1_20261020/supervision/latest.json
- /data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/standard_naf20k_parallel_v1_20261020/supervision/history.jsonl

监督进程PID：2760138。它仅观察元数据、进程、预算、有限损失/梯度与已产生评估，不使用GPU，不做任何优化更新，不重启或终止训练。现有训练控制器负责硬预算、阶段门禁和CPU后评估。进度异常只落盘，不发送通知。服务器或监督进程终止时不保证继续记录；接续前必须检查文件更新时间和进程。

上限仍为40026次，两路各20013。训练失败保留现场，不盲目重启；本轮结束不自动新增训练。20k平均是固定主终点，不按中途分数择优。两种子逐项报告，不隐藏失败。

训练结束后原控制器会执行CPU审计、生成固定9图册。接续Codex必须实际查看两种子各3页图册、核对数值证据后再写final_review；监督进程不会声明目视通过。数值失败也应如实汇总。

封存500/MAP不访问。没有本地定时任务或通知。所有监督输出位于原PAM_Training项目目录。
