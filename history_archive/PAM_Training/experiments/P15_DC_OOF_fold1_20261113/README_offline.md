# P1.5 与 OOF 单折离线运行

完整流程在服务器后台运行，本机断网、关机或关闭 SSH 不会终止服务器进程。所有代码、配置、输入和日志均在此服务器目录，不需要本机文件或回调。

执行顺序：已通过的 CPU P1.5 → B0 四卡从头 12k → held-out 原始和 DC 预测 → IR 四卡从头 100k → 同一 held-out 原始和 DC 预测 → CPU 固定末端评价和逐项核验 → 停止。只运行 fold_1，不训练其余四折或 F1。

查看 pipeline_status.json 获取当前阶段和步数；pipeline.log 记录阶段推进；pipeline_stdout.log 是后台控制器输出。训练细节在 fold1_b0/training_stdout.log、fold1_ir/training_stdout.log，完整 checkpoint 和随机/优化器/sampler 状态在各自 checkpoints 下。原始资产不会被覆盖。

后台控制器使用独立 session、stdin=/dev/null、标准输出和错误均写服务器日志，pipeline.lock 防止重复调度。任一步失败即停止后续阶段，记录 pipeline_failure.json，并保留所有有效日志、预测与 checkpoint；不会自动改精度、预算或抢占其他用户作业。GPU 被占用时只等待原定四张卡，不自动换卡。

最终完成状态为 OOF_PILOT_COMPLETE，结果见 fold1_pilot_report.md、fold1_oof_summary.json 和 fold1_verification.json。单折结果不等于完整五折，也不能证明 F1 有效。

如果服务器本身重启或进程异常退出，不要直接重新运行完整 launcher。先检查失败阶段、最后有效 checkpoint、配置/源代码/数据哈希、sampler epoch/offset 和 RNG 收据，再按相同配置从该折 checkpoint 恢复；避免重跑已完成 B0 或覆盖预测。本机离线本身不需要任何恢复操作。
