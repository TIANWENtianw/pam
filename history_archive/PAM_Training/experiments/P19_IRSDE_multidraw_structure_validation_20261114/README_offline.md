# P1.9 服务器离线续跑

服务器独立session，stdin=/dev/null，全部代码与输入资产位于服务器，不依赖本地回调。断开SSH或关闭本机不影响运行。GPU阶段后自动进入CPU统计、结构分析、未来split及报告，然后停止。

状态见 analysis_status.json；日志 run.log、GPU_stdout.log、evaluation_stdout.log；正常完成状态 P19_COMPLETE。禁止通过重复启动重跑历史777或覆盖现有输出。
