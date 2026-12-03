# B细节分支20k：恢复训练接续

快照2026-10-20T05:23:52.478466+08:00；阶段`complete_waiting_independent_visual_review`。实时读取`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/detail_multiscale20k_B_v1_20261019/recovery_v1_20261019/queue.json`及seed23456/status.json，不能凭此快照重复启动。

原失败目录`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/detail_multiscale20k_B_v1_20261019`完整保留。用户已确认追加700，累计上限20713；旧预检13和旧正式700仍扣账。本次从原初始化独立执行20k，物理GPU2，不重复优化预检。权威账本仍是原目录budget.json/budget_journal.jsonl；新目录的同名文件为指向该账本的链接，不是另一份预算。当前累计保留20713、本次保留20000。

只改变故障记录、完整断点保存与恢复版本，不改变B架构、数据6768/84、GT L1、Lion、700k调度前缀、seed23456及151状态平均。主终点仍为20k；原基线avg20k SSIM.6585634514、MissingMSE.0055363827，全部原整体及25图代理子集门槛不变。第二种子未授权，不读封存500或封存来源MAP。

前1000步每100步保存完整断点，之后每500步保存，保留上一个断点。第100步包含零额外优化的完整状态恢复与CPU独立核验；之后在本次正常更新内重核旧700步日志前缀。进程退出时记录PID/返回码/信号；原故障根因仍未证实，不能宣称已找到OOM或外部kill原因。

服务器控制器与本地连接独立，不创建本地安排任务。异常时保留现场并停止，无自动重启/预算扩展。完成后查看decision及review，实际打开固定9三页后另写final_review；单种子筛选不代表真实解剖恢复或独立泛化。
