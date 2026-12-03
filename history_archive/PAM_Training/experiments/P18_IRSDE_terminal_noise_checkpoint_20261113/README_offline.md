# P1.8 本机离线说明

已核验后台监督进程独立session、stdin=/dev/null、日志保存在服务器。全部代码、冻结清单、配置、权重和输入均在服务器，不需要本地网络回调。

推理完成后自动执行CPU指标、来源组bootstrap、哈希复核和报告，并停止。不会扩容样本、追加draw、训练或启动其他Fold/F1。

重连后检查 analysis_status.json、final_verification.json、analysis_report.md、research_decision.json 和 deliverables_manifest.json。若资源冲突或身份/配对异常，流程会停止并写入failure JSON，不自动重跑或改用更多GPU。
