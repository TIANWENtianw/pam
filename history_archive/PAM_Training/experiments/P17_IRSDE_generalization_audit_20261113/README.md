# P1.7 CPU 审计交付

状态：**P17_COMPLETE_PARTIAL_FINDINGS**。发现部分可核实机制与验证证据缺口，主要泛化根因尚未确定。未进行修复或新实验。

先读 [analysis_report.md](analysis_report.md)。建议只规划末步噪声和固定轨迹训练预算两个单变量实验，详见 [next_experiment_recommendations.md](next_experiment_recommendations.md)。

| 文件 | 内容 |
| --- | --- |
| p17_preflight.md/json、asset_inventory.csv、evidence_chain.json | 原资产、源码、入口、权重、预测与版本证据 |
| run_config_p17.json、task_book_text.txt/source.json | 分析前冻结阈值/估计方法及执行书来源 |
| data_pipeline_audit.csv、normalization_and_io_audit.md、train_inference_consistency.json | 实际数据/尺度/通道/空间和未执行配置字段 |
| input_distribution_per_sample.csv、input_distribution_by_source_group.csv、input_distribution_comparison.json | 全部6768张输入的尺度、moments、固定代理层比例、LQ误差 |
| irsde_objective_and_sde_audit.md、sde_schedule_config_audit.csv、implementation_risk_register.csv | 目标函数、SDE标量公式、风险分级 |
| training_curve_metrics.csv、training_dynamics_audit.md、training_log_summary.json | 112000条已有训练更新，无validation补造 |
| checkpoint_lineage.csv、compute_budget_comparison.json | 实际/候选权重、样本曝光、预算 |
| inference_sampler_audit.csv、inference_path_consistency.md、terminal_noise_analytic_evidence.json | 实际采样路径与末步噪声解析期望 |
| residual_distribution_per_sample.csv、residual_distribution_by_source_group.csv、residual_distribution_by_region.csv | Raw残差、预测范围、分位数、矩、代理层 |
| prediction_range_and_saturation.json、residual_diagnostic_summary.md | 像素微平均、组宏平均与解释边界 |
| sampling_phase_and_border_per_sample.csv、sampling_phase_and_border_by_source_group.csv | 固定相位和边缘带的描述性统计 |
| root_cause_matrix.csv、next_experiment_recommendations.md | 根因证据等级及最多2个未来单变量实验 |
| final_verification.json、analysis_status.json、analysis_code_manifest.json、run.log | 完整性核验、最终状态、代码SHA和日志 |
| source_snapshot/、deliverables_manifest.json | 小型源码/JSON副本，原始绝对路径在inventory，输出哈希在manifest |

by_region.csv同时包含pixel_micro和within_source_group。source_group=ALL为全体像素混合统计；by_source_group为每组内部混合统计；JSON的mean_of_within_group_statistics是组等权均值，分位数均值不是混合分位数。行中计数和比例分开，宏平均count为平均组计数，不能当总数。

所有near0/1与近零残差阈值、总体moment估计、常数N/A在run_config_p17.json冻结。GT代理层不能称人工血管标注。source_snapshot不是可直接运行的训练包；其内旧脚本仅供证据阅读，严禁借此启动本轮禁止的训练/推理。原checkpoint/预测/GT未下载或修改，临时数值缓冲在复核后删除。P17任务已停止。
