# PAM当前接续入口：20k细化已最终复核并停止

更新时间：2026-10-12T20:02:13.566823+08:00（香港时间）。此文及CURRENT_STATE.json是交接状态，run原始日志不改写。没有活跃的本实验训练，也没有部署新训练。

项目：/data1/tw/xishu/PAM_Training，服务器10.26.37.52，用户momi。密码仅交互输入，不写文件。
最新run：/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/anchor_condition_irsde20k_seed23456_v1_20261012

固定20k训练和CPU已完成；本次独立重算672预测对、201采样记录点完全匹配，两档噪声固定9直接视觉已完成。SSIM0.550583312，missing MSE0.00863920692，相对锚点SSIM下降0.089698359、missing MSE增加49.22%，0/9组改善。冻结数值门槛失败。有限的无严重伪影视觉门槛通过不表示细化有效或解剖恢复。

首先读：
- /data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/anchor_condition_irsde20k_seed23456_v1_20261012/final_review/20k细化最终复核与主线收敛.md
- /data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/anchor_condition_irsde20k_seed23456_v1_20261012/final_review/final_review.json
- /data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/anchor_condition_irsde20k_seed23456_v1_20261012/final_review/下一轮直接GT调度对照草案.md（未冻结、未启动，不是启动指令）
- /data1/tw/xishu/PAM_Training/handoff/home_continue_20261012/RESULTS.md

当前动作：停止本轮IR-SDE追加、保留全训练direct GT两种子主线。草案下一项仅验证20k预算匹配学习率调度；必须在新训练前明确新协议及预算后冻结，当前不自动执行。不得重启旧控制器、挑5k/10k替代20k或放宽旧门槛。

仅使用用户允许且空闲的GPU2/3，不动GPU0/1或其他任务。不解码/评分封存500最终测试及封存源MAP。只安排服务器一次性任务，不设本地自动化或通知。固定开发84反复使用不能代表独立测试或统计泛化。

历史论文和累计报告：handoff/references/main.pdf、handoff/reports/累计工作总结与研究主线.md。
完整历史交接：handoff/PAM_PROTOCOL_DETAILS_20261012.md及PAM_CONTINUE_HERE_pre_final_20261012.md；其中旧状态已被本次最终复核覆盖，不能按旧待审核状态再启动。
