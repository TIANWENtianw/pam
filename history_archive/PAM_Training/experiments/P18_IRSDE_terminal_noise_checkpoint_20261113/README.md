# P1.8 机制诊断结果

状态：**P18_COMPLETE_DIAGNOSTIC**。先读 [analysis_report.md](analysis_report.md)。本轮已停止，没有更换原OOF权重，没有训练、其他fold或F1。

| 文件 | 作用 |
| --- | --- |
| p18_preflight.md/json、checkpoint_inventory.csv | CPU身份/权重/资源/预算核验 |
| p18_subset_manifest.csv、subset_selection_verification.json | 规定hash规则选出的最多100张、50组 |
| run_config_p18.json | GPU开始前冻结的协议、代码SHA、RNG、device、容差、指标 |
| experiment_A_pair_receipts.csv、experiment_A_metrics.csv、experiment_A_summary.json | 同一终态与均值的末步两分支 |
| experiment_B_checkpoint_metrics.csv、experiment_B_summary.json | 同轨迹预定checkpoint的原始A0对照 |
| experiment_A_metrics_by_source_group.csv、experiment_B_metrics_by_source_group.csv | 逐来源组指标与差值 |
| reference_B0_subset_metrics.csv | 同一子集已有B0 Raw的CPU参考，不是新推理 |
| replay_verification.json、randomness_pairing_verification.json、source_preservation_verification.json | 回放/随机轨迹/源文件保全 |
| bootstrap_resample_indices.csv、terminal_noise_verification_per_sample.csv | 组bootstrap抽样与解析noise核验 |
| predictions/、terminal_noise/、receipts/ | 必要派生Raw/noise数组与逐样本运行收据 |
| runtime/*.log、source_code_evidence.json、source_snapshot/ | 独立Python驱动及只读源代码快照（以.log保存）与原路径/SHA |
| research_decision.json、final_verification.json、analysis_status.json、run.log、deliverables_manifest.json | 决策、复核、停止状态、阶段日志和文件SHA |

误差delta定义为A0−A1或较早step−较晚step，正值有利后者。Bias是有符号量，PSNR/SSIM高为好，勿套用误差符号。RMSE在组内MSE池化后开根，再组等权。主域Raw未观测；没有DC主对照。所有结果都是已用于决策Fold1的事后诊断，不能据此回选checkpoint/宣称泛化改善。只提交后续建议，不自动执行。

输出不打zip，不生成图片、PDF、HTML或npz。runtime/*.log保留原始Python代码，由固定服务器venv解释器执行；不要在已有结果目录重跑覆盖。原始权重/预测/GT/LQ/训练代码与日志始终只读。
