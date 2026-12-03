# P0-R CPU-only 交付

已在服务器 `/data1/tw/xishu/.venv/bin/python` 完成。阶段使用单数值线程和低优先级，最多两个独立 CPU 统计进程并行。Train GT 逐 Patch 读取并核验文件哈希，未访问 Dev84 的 GT、LQ 或预测。文中 Dev84 数字均引用此前归档的统计与运行收据。没有加载 Checkpoint、运行模型、启动训练或 GPU、创建图片。原项目只读。

附件写作 `P0_FINAL_REPORT(2).md` 的历史内容对应服务器正式 `P0_FINAL_REPORT.md`。本机此前下载的正式文件与服务器 SHA-256 一致。文档列的四份 Markdown 历史来源均已校验。本轮 64/32/150 个来源组及同源 Patch、编码/解码 GT 哈希的跨组隔离已核实。

- `source_asset_inventory.csv` 和 `train_source_group_index.csv` 记录路径、哈希、相关行号和来源角色。无可用 Git HEAD 的文件以 SHA-256 定位。
- `loss_math_and_variable_audit.md` 原始 S1/S2 与待验证损失、变量、空集。
- `candidate_q_region_stats.csv`、`candidate_q_source_stats.csv` 和 `weak_structure_coverage.csv` 提供 Q0/Q1 分布、质量与 N_eff。
- `topology_matched_audit.csv`、`topology_matched_by_source.csv` 和 `q1_topology_profile_sites.csv` 提供匹配和候选剖面。重叠的诊断类别不共用区域质量分母，表中留空。
- `gradient_budget_review.md`、`gradient_probe_algebra.csv`、`q1_patch_budget.csv` 记录权重集中和梯度代数估计。没有新梯度实测。
- `route_decision_matrix.csv`、`minimal_next_experiment.md`、`P0_R_FINAL_REPORT.md` 交付路线与判定。
- `delivery_manifest.json` 汇总校验。独立统计脚本、过程日志和分阶段 CSV/JSON 用于复核。

Q2 未定义，因为 Q1 的极弱支持不足且无法用现有灰度代理可靠区分需要恢复的极弱结构与背景。未生成 Q2 的虚构统计。Q3 暂缓。最终决策为路线 C，等待后续授权。
