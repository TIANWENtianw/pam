# P1 Train6768 局部误差互补性分析

阅读 analysis_report.md 获取结论，analysis_status.json 获取最终状态。所有运算在服务器 CPU 上执行，原始资产只读。没有模型推理、训练或可视化。

CSV 中每行一个样本、来源组、区域或固定 patch；数值使用未裁剪 Raw 预测。delta= B0-IR，误差指标的正值有利 IR，PSNR/SSIM 的负值有利 IR。Bias 保留有符号含义，不据 delta Bias 判断胜负。常数、近零和低信号 patch 均保留。NA 表示该层没有像素，不作为零误差处理。

run_config.json 定义全部统计参数。主要可复核入口为 per_sample_metrics.csv、per_source_group_metrics.csv、bootstrap_ci.json 和 qa_verification.json。两份 patch CSV.gz 含全部 2,165,760 个固定 patch。source_preservation_verification.json 记录分析后源文件复核。

复现须在新的独立报告目录中部署代码并调整代码中的专用目录断言；先运行 p1_preflight.py，状态 PASS 后运行 p1_statistics.py，最后运行 p1_verify_report.py。不覆盖已完成目录。环境为 /data1/tw/xishu/.venv/bin/python；CUDA_VISIBLE_DEVICES 为空，OMP/OPENBLAS/MKL 线程各 1，4 个 CPU worker。没有任何步骤需要 torch 或加载模型。

临时数值 scratch 已移除，未保存误差图、winner mask 或 Oracle 图。全部结果只支持当前训练集内探索性解释，不能作为独立泛化证据或 F1 已通过的结论。
