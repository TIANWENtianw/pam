# PAM接续入口

先读`/data1/tw/xishu/PAM_Training/handoff/PAM_CONTINUE_HERE.md`和同目录CURRENT_STATE.json。

当前为phase_adapter2k_fork20k_v1_20261015短筛，实际进度需读queue/status与PID。回家继承文档：`/data1/tw/xishu/PAM_Training/handoff/PAM_HOME_HANDOFF_20261015.md`。硕士方法候选尚未验证，不把普通微调或旧失败结果当创新。

新增训练上限4026，结束即停；不重复启动、不自动扩预算、不读封存500/源MAP；仅空闲GPU2/3，无本地自动化/通知。
