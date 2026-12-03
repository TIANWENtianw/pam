# DC-2 只读机制审计交付

状态为已完成，等待用户审核。服务器环境 `/data1/tw/xishu/.venv/bin/python`，CPU 单线程、低优先级，CUDA_VISIBLE_DEVICES 为空。读取归档 Raw、数据、日志和代码，未实例化模型、未执行推理或训练、未生成新预测或图像。原始工程和历史产物只读。本轮新产物仅在本目录内写入。

- 本地此前下载的 `DC_FINAL_REPORT.md` 和 `paired_metrics_by_group.csv` 与服务器原件 SHA-256 完全一致。
- 参考运行 `/data1/tw/xishu/PAM_Training/experiments/P1_4x4_IRSDE_DC_ablation_20261110`。正式基线 `/data1/tw/xishu/PAM_Training/experiments/P1_4x4_IRSDE_seed777_formal_20261109_172219`。
- 原目录未找到可用 Git HEAD，以实际文件 SHA-256、原运行收据与冻结配置为版本证据。归档没有 GPU 逐步 RNG 状态和中间状态快照，结论停在可核查范围。训练法向 FWHM 和候选权重的数值尚需 Train 独立标定。

## 主交付

- `dc2_code_path_audit.csv` 实际源路径、行号、哈希和证据等级。
- `dc2_formula_reconstruction.md` OU 边缘、桥接推导、当前反向核和噪声模型边界。
- `dc2_rng_and_identity_audit.md` 历史测试、随机调用顺序和可比性。
- `dc2_observed_error_diagnosis.md` 非零残差排查、未观测 MSE 分解和 A–G 分类。
- `group_direction_summary.csv` 9 个实际内容组和等权汇总的独立复算。
- `loss_candidate_matrix.csv` S0–S5 变量、风险和单变量对照。
- `loss_formula_design.md` 训练数据依据、结构监督公式和校准。
- `minimal_loss_ablation_plan.md` 首选续训对照、后续顺序和门槛。
- `final_recommendation.md` 12 项回答及唯一优先方案。

## 数值证据

- `evidence_manifest.json` 核验引用路径和本地/服务器哈希。
- `archive_residual_recheck.csv` 与 `archive_residual_summary.json` 逐 Patch 独立复算及理论末步方差。
- `archive_mechanism_checks.json` 种子重算、网格外变化和误差分解。
- `group_recompute_summary.json` 聚合与剖面有效数复算。
- `train_structure_evidence.json` Train 直方图、数字宽度、配对范围及哈希。
- `delivery_manifest.json` 本轮交付校验值。
