# P1.9 交付说明

状态：**P19_COMPLETE**。阅读 [analysis_report.md](analysis_report.md) 和 [structure_error_summary.md](structure_error_summary.md)。本轮完成即停止。

| 文件 | 内容 |
| --- | --- |
| p19_preflight.md/json、asset_inventory.csv、frozen_sample_manifest_check.json、checkpoint_and_prediction_hashes.json | P1.8复用、权重/数据/backend/资源核验 |
| run_config_p19.json、structure_metric_config.json、seed_mapping.csv | 分析前参数、代码SHA与500个draw/sample种子 |
| multidraw_per_sample_metrics.csv、multidraw_per_source_group_metrics.csv、multidraw_draw_summary.csv、multidraw_bootstrap.json | 逐draw和跨draw来源组配对差值及预声明判据 |
| terminal_noise_identity_checks.json、rng_and_trajectory_receipts.json | 全部有效配对CPU恒等检查与随机流证据 |
| structure_detail_per_sample.csv、structure_detail_by_source_group.csv | 每个mask/GT梯度层的强度、梯度、高通和方向统计 |
| high_frequency_error_metrics.csv、gradient_alignment_metrics.csv、structure_comparison_bootstrap.json | 高频误差/能量、方向及来源组差值区间 |
| internal_validation_split.csv、internal_validation_split_summary.json、internal_validation_leakage_check.json、future_training_validation_protocol.md | 仅供未来从头训练的157/39组候选方案 |
| predictions/、receipts/、draw_completion/、GPU_inference_result.json | 仅四个新增draw的派生A0/A1/noise和运行状态 |
| historical_draw777_assets.csv | 历史draw777原始路径与SHA，完全复用，不重新推理 |
| source_preservation_verification.json、final_verification.json、research_decision.json、analysis_status.json、deliverables_manifest.json | 保全、复核、三个独立结论和最终状态 |
| runtime/*.log、run.log | 固定Python源代码（.log保存）和执行阶段日志 |

A0−A1误差正值有利A1；结构IR−B0误差正值为IR更差，方向cosine则越高越好。跨draw是指标在组内平均，不是图像ensemble。REF B0不重复当draw样本；MEAN_OF_VALID_DRAWS不是额外独立draw。GT梯度分层只是离线代理，不是血管标注。

像素数为0的层和未定义方向保留N/A；方向统计伴随GT eligible、pred-defined和coverage，能量分母0比值N/A。不同mask/stratum不混合。来源组bootstrap仅50个单位，非250组×draw或海量像素。

当前checkpoint训练过候选validation组，禁止追溯称独立验证。所有结果是已参与决策Fold1的探索性诊断，不替换OOF权重、不宣称泛化提升、不自动启动训练/其他fold/F1。原资产只读，所有文件可用manifest SHA核对，不输出图片或视频。


## 执行记录补充

四个新draw均在首次GPU运行中完成，新增推理400条/40000次forward，用时29.54分钟。首次CPU汇总因历史P1.8 identity中已有seed字段，与显式seed重复而停止；原始evaluate_failure.json、evaluation_stdout.log及recovery/副本保留，代表已恢复的历史错误，不是最终状态。

使用p19_cpu_metadata_correction.log仅修正收据元数据合并：先核验重复seed一致，再保留单一字段。原四份冻结runtime、run_config、指标/阈值、样本/seed及全部预测不变，修正前后源代码摘要见CPU_metadata_correction_receipt.json。随后CPU统计、结构分析、未来split和最终核验全部通过；未重跑GPU、未补抽draw、未训练。最终状态以analysis_status.json的P19_COMPLETE和final_verification.json的PASS为准。全部P1.9进程已退出，GPU进程检查见execution_completion_verification.json。
