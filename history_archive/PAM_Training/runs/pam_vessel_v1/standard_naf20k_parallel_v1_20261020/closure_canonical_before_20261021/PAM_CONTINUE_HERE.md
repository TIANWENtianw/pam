# 当前：标准NAFNet双种子GPU2/3并行20k

用户明确要求“用显卡2，3同时训练呗”。保留GPU2/seed23456既有任务原样，在GPU3独立新增seed12345。每路正式20k+恢复预检13，总执行上限40026。两控制器各自独立执行，不是同一模型DDP，也不承诺单个任务时间减半。没有重启GPU2或修改其协议/代码/预算。

共同数据6768/84、固定9、GT L1、Lion/batch2/lr4e-5/700k余弦前缀、标准NAFNet灰度width64及原输入残差；67886529参数。各从原初始化训练，抽样Generator(seed+101)，平均5000:100:20000共151状态。

GPU2实际run：`runs/pam_vessel_v1/standard_naf20k_seed23456_v1_20261020`。
GPU3实际run：`runs/pam_vessel_v1/standard_naf20k_seed12345_v1_20261020`。
联合清单：`runs/pam_vessel_v1/standard_naf20k_parallel_v1_20261020/parallel_manifest.json`。

必须逐个读取实际queue.json、budget.json、seed目录status/train.jsonl、exit/failure和checkpoint100检查。联合queue及CURRENT_STATE只是检查时快照，不会定时刷新。不因SSH失败或快照旧重启任务。若一臂失败，保留现场与已消费预算，不能盲目重复或放宽门槛。

每种子对各自冻结ConditionalNAFavg20k：SSIM至少+.003、missingMSE比<=.98、至少6/9组SSIM改善；固定高强度代理25对不退化、固定9基本视觉。两臂主终点均20k平均；曲线不替代终点。若任一失败，联合结论降级，不能只报最好种子。两种子不增加独立动物或开发来源，架构与参数不同，不作纯时间条件/严格等容量因果宣称。

结束后各自服务器CPU复算7×84预测、同种子冻结参照、插值、全20k抽样/20013账目与151平均算术/探针，生成固定9三页；仍需实际目视审核后正式结项。只下载NPZ、协议、逐图指标、日志与断点元数据，不需要大权重。

不访问最终500或封存MAP，不操作GPU0/1或其他任务，不自动开始第三种子、追加预算或模块搜索。不设置本地安排任务或通知，服务器独立运行，本地关机不影响训练；关机期间不保证监测。此前本地累计结果文件没有上传，服务器仅保存必要的新训练接续。


## 2026-10-20 服务器监督记录

有限服务器监督已启动，实时进度请读 /data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/standard_naf20k_parallel_v1_20261020/supervision/训练监督与接续.md 和同目录 latest.json。完整监督接续说明见 /data1/tw/xishu/PAM_Training/handoff/PAM_TRAINING_SUPERVISION_20261020.md。此记录不改变原训练、预算或终点；实际固定9审核仍需完成。
