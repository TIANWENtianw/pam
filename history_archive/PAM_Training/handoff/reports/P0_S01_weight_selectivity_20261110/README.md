# P0 审计交付

服务器 `tw` 环境，CPU 低优先级。阶段各使用一个数值线程。源数据、模型权重、配置和既有预测只读。无 GPU 计算、训练、推理、预测生成或绘图。

- `P0_FINAL_REPORT.md` 审计结论、原权重公式与统计。
- `weight_redesign.md` 背景保护和独立几何门候选，仅设计。
- `alpha_probe_recompute.csv` 32 个 Train 探针的梯度比复算。
- `train_patch_weight_stats.csv` 6,768 张 Train 的逐 Patch 分布。
- `train_patch_region_weights.csv`、`train_weight_region_stats.csv` 区域分母和权重分布。
- `train_source_weight_summary.csv` 来源组分布。分组统计是描述性的。
- `train_hessian_matched_selectivity.csv`、`train_hessian_selectivity_summary.csv` 按 GT 几何代理及匹配条件分析。
- `dev_patch_prediction_delta.csv`、`dev_group_prediction_delta.csv` 归档像素差分。
- `dev_profile_landmark_delta.csv`、`dev_group_profile_delta.csv` 冻结候选峰、半峰宽边缘和谷位。
- `dev_unobserved_decomposition_patch.csv`、`dev_unobserved_decomposition_group.csv` 区域误差变化的精确分解。
- 三份统计汇总 JSON、`delivery_manifest.json`、`scripts` 与 `logs` 为复核依据。

冻结输入运行 `/data1/tw/xishu/PAM_Training/experiments/P2_4x4_IRSDE_S0S1_seed777_gpu0_20261110`。源路径、指纹和数据范围见 `delivery_manifest.json`。当前没有人工解剖标签支持本轮的真血管分层，Train 强度与 Hessian、骨架区域均为候选代理，Dev 剖面是固定 GT 选择。
