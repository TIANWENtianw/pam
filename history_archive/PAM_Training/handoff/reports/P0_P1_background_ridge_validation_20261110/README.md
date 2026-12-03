# P0/P1 CPU 验证交付

本轮在服务器 `tw` 环境执行。每阶段单数值线程、低优先级，只读取冻结 Train GT、标定参数和上一轮审计文件。没有启动 GPU、推理、训练或新 Dev84 评价。

- `P0_P1_FINAL_REPORT.md` 数值报告、方法边界和阶段决策。
- `stage_gates.md` 结果判读与 P2 前置条件。
- `p0_summary.json`、`p0_train_patch_weights.csv`、`p0_pooled_region_weights.csv`、`p0_source_group_weights.csv` 权重覆盖、分布和集中度。
- `p1_summary.json`、`p1_fit_normal_widths.csv` 法向宽度及尺度标定。
- `p1_shape_matched.csv`、`p1_topology_diagnostic.csv` 形状和骨架拓扑匹配。
- `p1_gate_patch_summary.csv` 单尺度门响应与权重预算。
- `p1_holdout_profile_diagnostic.csv`、`p1_double_anchor_match.csv` 双峰与单峰剖面代理。
- `delivery_manifest.json` 交付哈希、输入路径和计数。

强度阈值、骨架、方向细脊、局部二值形状和 GT 法向剖面都是候选代理。原训练、已有对照和 Dev84 冻结评价脚本维持归档。
