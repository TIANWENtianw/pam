# P1.6 Fold1 CPU 分析交付

状态：**P16_COMPLETE_WEAK_COMPLEMENTARITY**。建议：暂缓五折 OOF 和 F1，先审查 IR-SDE。

先读 [analysis_report.md](analysis_report.md)。完整服务器目录为 `/data1/tw/xishu/PAM_Training/experiments/P16_Fold1_local_complementarity_20261113`。

| 文件 | 内容 |
| --- | --- |
| p16_preflight.md/json、p16_preflight_per_sample.csv | 全部原资产配对、尺度、SHA-256、DC 校验 |
| run_config_p16.json、task_book_text.txt/source.json | 分析前冻结协议、执行书来源与范围 |
| per_sample_metrics_recomputed.csv、per_source_group_metrics_recomputed.csv、global_metrics_recomputed.json、metrics_gate.json | 整体复算及与 P1.5 数值一致性 |
| region_stratified_metrics.csv、region_stratified_by_source_group.csv、region_stratified_summary.json | 强度三层、对比度三层、交叉九层；像素和来源组聚合 |
| patch_metrics_16x16.csv.gz、patch_metrics_32x32.csv.gz | 一行一个物理 patch，包含 raw/dc × full/observed/unobserved 指标 |
| patch_summary_by_source_group.csv、patch_complementarity_summary.json | 逐组 patch 胜率、改善分布、收益/损失、特殊 patch 计数 |
| pixel_complementarity.json、pixel_correlations_by_source_group.json | 像素胜率、残差符号、精确相关性、高误差重叠 |
| oracle_upper_bound.json | GT 参与的不可部署理论互补空间 |
| source_group_bootstrap.json、bootstrap_resampling.npz | seed20261113，5,000 次来源组成对重采样与原始抽样索引 |
| final_verification.json、research_decision.json、analysis_status.json | 结果复核、研究决策和最终状态 |
| p16_*.py、analysis_code_manifest.json、run.log | CPU 实现、代码 SHA-256 和阶段日志 |
| deliverables_manifest.json | 交付文件大小及 SHA-256 |

差值统一 B0−IR，误差差值正值才有利 IR。主分析 Raw 未观测位置；DC 为辅助。GT 强度/局部对比度是离线代理，不是人工血管标注。masked PSNR/SSIM 留空=N/A，常数误差相关性 N/A。patch_bin 为 0/1/2；patch 行列从 0 开始；无 patch 静默排除。

region 的 `any_region_pixel` patch 数是网格内存在该域分层像素；`mean_label` 是按整个 patch 的 GT 均值及局部 std 均值分类，两种计数不能混用。region 文件的像素数和组覆盖限定实际 mask 区域。macro 区域像素数留空，像素总数见同层 pixel_micro 行；组覆盖见 source_groups。Oracle 相对改善既有每组比值的平均，也可由宏 MAE 比值计算，报告已说明口径。

原始预测与权重仍位于 P1.5 目录，没有复制到本交付包或改写。所有分析只使用 CPU，无训练/推理/其他折/F1/图片。临时数值缓冲在通过复核后清理；完整数据 CSV、统计和代码保留。重运行请在新目录中审计路径常量；本目录有防覆盖 gate，不应直接重复执行。SSH 断开不影响已启动的服务器进程。
