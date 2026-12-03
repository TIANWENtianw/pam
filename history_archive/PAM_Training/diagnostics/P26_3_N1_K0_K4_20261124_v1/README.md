# P26.3-N1 K0–K4 交付

[总报告](K0_K4_final_report.md) · [结构审查](architecture_audit.md) · [Native重建](rebuild_report.md) · [预检报告](smoke_report.md)

模块代码：[N1A](runtime/model_n1a.py)、[N1B](runtime/model_n1b.py)、[共享实现](runtime/model_n1_shared.py)。训练公共逻辑在runtime/n1_training_core.py，统一初始化在runtime/n1_training_setup.py。

protocol.json和config_hashes.json绑定8份未来pilot配置、两个seed的3600步父裁片/D4计划、native_manifest与活动源码。运行runtime/n1_validate_config.py只做检查，不能启动训练。1000步pilot未获本轮执行范围授权，未运行；正式3600步仍为pilot后的设计上限。

native_data是本轮新建训练版本，valid引用服务器原native文件，test仅元数据。历史资产未覆盖。所有逻辑文件的大小/SHA256见output_manifest.json。delivery_bundle.zip是这些文件与清单的容器，不自包含自身。
