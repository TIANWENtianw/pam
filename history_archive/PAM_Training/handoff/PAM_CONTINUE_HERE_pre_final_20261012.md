# PAM当前接续入口

更新时间：2026-10-12T18:17:54.376252+08:00（新加坡时间）。先读实时run状态，禁止重复启动。

当前run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/anchor_condition_irsde20k_seed23456_v1_20261012`。
当前状态：complete_waiting_cpu_and_visual_review，20000/20000步；控制器complete_waiting_two_noise_fixed9_review。
下一步：20k数值门槛未通过。停止细化训练，补两噪声固定9描述和最终归档，保留全训练direct GT主线。

先读`/data1/tw/xishu/PAM_Training/handoff/home_continue_20261012/HOME_CONTINUE.md`及`/data1/tw/xishu/PAM_Training/handoff/home_continue_20261012/RESULTS.md`。家庭接续提示、只读命令、一次性报告任务和分支说明均在那里。CURRENT_STATE.json是快照，run实时JSON优先。

总新增上限20013（正式20000加已完成13预检），仅GPU2/3；不扩大预算、不访问500或封存源MAP；只安排服务器任务，不设本地自动化、通知。当前训练在GPU2，GPU3备用。冻结代码和协议不修改。

完整协议和证据：`/data1/tw/xishu/PAM_Training/handoff/PAM_PROTOCOL_DETAILS_20261012.md`（历史快照，不能按旧400步状态重启）；当前protocol SHA256：`1200c2f9fe89bd7634de7b03f00a372d037eca841a84043a1d07dc8d75da01ca`。
主终点固定20k，两噪声逐图指标平均后分层，CPU复算后还须直接看777/888固定9。不能改选5k/10k。所有数据是重复使用的84开发验证，不是独立测试。
