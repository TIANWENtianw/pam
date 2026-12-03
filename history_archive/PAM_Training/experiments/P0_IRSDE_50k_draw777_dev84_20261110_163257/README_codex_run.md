# 50k 单点验证执行记录

完成。本次单点验证未发现 50k 相对 100k 的核心指标收益。使用 `/data1/tw/xishu/.venv/bin/python` 和物理 GPU 3。从原代码提取相同推理函数并调用原评价函数，输出目录在内存中定向到本次独立目录。仅本次模型权重做推理，正式训练更新数 0。

Raw 输出在 predictions_raw，逐 Patch 配对与 SHA 见 prediction_manifest.csv 和 prediction_hashes.csv。逐剖面原始输出在 metrics 子目录，比较见 metrics_comparison.csv、metrics_per_group.csv、metrics_pairwise_comparison.csv。运行配置、检查点、环境及 Dry Run 记录在相应 JSON。
