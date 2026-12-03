# P23 服务器独立准备流水线

独立session、stdin=/dev/null，不依赖本地连接。CPU冻结五折/路由并核验后，一次一个fold、四卡DDP训练B0，50000成功更新，保存12k/25k/50k；每折只对本折heldout生成OOF base和signed residual，并单独预测Validation供策略对照。五折结束后CPU汇总三节点OOF和三种Validation策略，生成分布、接口审计和决策报告，停止。

不重训P22全TrainB0，不增加P22 smoke更新，不训练ResidualPrior，不访问外层Fold2–5/F1/8x8。P22closeout仍有数值尺度警告，OOF数据完成不会覆盖该问题或自动开启正式残差训练。

状态analysis_status.json，日志run.log/current_job.json/job_timings.json和logs/*.log；各fold training_curve.csv和checkpoint receipt；最终p23_pretraining_decision.md及deliverables_manifest.json。资源或数值错误自动停止，不抢占他人进程，不自动改参数重试。
