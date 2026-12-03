# P26.4.3 评价代码

在本目录执行以下合成测试。报告路径需为新文件。

```sh
python -B -m tests.run_tests --json outputs/new_unit_test_report.json
```

正式入口形式如下。当前草案会被入口拦截。

```sh
python -B -m src.run_evaluation path/to/input_manifest.json --out path/to/new_result_directory
```

入口 JSON 的 metric_spec、extractor、expert_labels 和 valid_HQ_assignment 分别引用对应文件的 path 和 sha256。文件均置于同一 bundle 的相对路径。methods 列表包含 method、整数 seed、prediction_receipt 和 predictions。每个方法以 blind_id、sample_id、grid_id 和 HQ SHA 绑定同一批 24 个 valid 图，同 seed 的 N0 提供配对对照。

标签清单逐张携带 HQ 路径、mask、reviewed、专家回执证据、crop_exit、uncertain、width_exclusion 和连通性核验状态。已明确复核为无相关情况的 crop_exit、uncertain 或 width_exclusion 可给 REVIEWED_NONE。实验室回收阶段将依据真实标签生成这些配置。

输入 HQ 是原生 PNG。恢复图可用同网格的单通道 PNG 或保持原数值的 NumPy 文件。NPZ 可通过数组键、索引与已核验样本 ID 读取。灰度指标使用统一强度契约，保持模型原始输出范围。每张源图的阈值、形态学参数和几何口径来自同一冻结配置。
