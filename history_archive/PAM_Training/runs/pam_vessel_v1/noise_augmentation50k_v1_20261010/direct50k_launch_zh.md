# 用户授权直接50k：服务器独立运行记录

用户于北京时间2026年10月10日明确要求：“直接50k吧因为我会要关闭本地单机，没办法再即时连接”。已执行，50k控制器于00:37启动。健康核查时间：2026-10-10T00:38:47.969628+08:00。

## 已落实

此前未完成的20k控制器2889029及其两个确认归属本实验的子进程已停止，日志、已有断点、冻结协议和停止现场保留。该20k未完成筛选，不作为统计失败；更改依据是用户的明确预算授权。

新50k从原种子初始化重新开始，未使用20k中途权重，也未更改已跑步骤的学习率曲线。C0/C1相同初始化、数据顺序、D4、损失、batch4、FP32及5897953参数，cosine完整50k、每2000步保存断点和干净185主验证。唯一实验变量仍是候选每批两张干净、一张σ0.005、一张σ0.01观测噪声并重建插值。

当前种子12345：GPU2干净C0到720步，GPU3噪声C1到580步。已记录损失/梯度/学习率均有限，两组初始化哈希一致。16项50k预检全部通过，包括对照原更新一致、候选断点恢复逐位一致、含噪单/双视图指标核验。

服务器自动顺序接种子23456，共四个任务各50000步、合计200000更新。训练后自动加载各组干净主验证最佳权重，与冻结NAF50k匹配比较，评估干净输入与σ0.005/0.01两固定扰动，统一单视图及转置平均，保存逐图指标、来源配对结果、判定、CSV汇总和固定9张样例。干净50k端点另存，不用含噪成绩挑选权重。

原质量门槛及数据哈希逐项核对一致。只取消了20k先筛和等待用户即时确认的顺序要求。50k结束即停止，不自动扩大噪声搜索或训练预算。处理过的MAP及模拟高斯噪声仍不代表真实设备噪声或解剖恢复。

## 断开本地后

服务器以nohup与setsid启动，控制器PID 2897495，PPID=1、独立SID=2897495、无控制终端，标准输入来自/dev/null，日志重定向到服务器文件。关闭本地电脑或断开SSH不依赖本地继续调度。

Codex本地关闭期间不能保证定时检查或即时通知；训练、顺序调度和机器评估均在服务器独立执行。重新打开本聊天后可获取结果并复核固定样例。监测已更新为新50k目录，每30分钟，正常时安静；完成后输出报告并停止自动化。

服务器运行目录：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/noise_augmentation50k_v1_20261010`。

服务器代码目录：`/data1/tw/xishu/PAM_Training/experiments/pam_noise_augmentation50k_v1_20261010`。

主状态：`queue.json`；子状态：`stage50000/C0_s12345/status.json`等。最终结果：`stage50000/decision.json`和`stage50000/summary.csv`。旧20k在相邻`noise_augmentation_v1_20261010`目录，保留`superseded_for_direct50k.json`。

[冻结50k协议](C:/Users/admin/Desktop/xishuciayang/outputs/noise_augmentation50k_20261010/protocol.json) · [50k预检](C:/Users/admin/Desktop/xishuciayang/outputs/noise_augmentation50k_20261010/preflight.json) · [进程与断开核查](C:/Users/admin/Desktop/xishuciayang/outputs/noise_augmentation50k_20261010/launch_health.json)。500张最终测试未读取或评分，GPU0/1及其他任务未操作。
