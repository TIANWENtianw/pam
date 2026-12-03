# IR-SDE DC 只读审计交付清单

**状态** 设计完成，等待用户审核。执行范围为冻结数据核验、源代码追踪、公式推导与最小消融协议。不涉及模型实例化、推理、训练、预测生成或可视化。历史数据、Checkpoint、配置和代码只读。

- 独立服务器目录 `/data1/tw/xishu/PAM_Training/handoff/reports/ir_sde_dc_design_20261110`。
- 环境为 `/data1/tw/xishu/.venv/bin/python`，数值线程上限 1、低优先级 CPU；CUDA_VISIBLE_DEVICES 为空。
- 核验时 GPU 0 只读快照 `0, GPU-c0e81bba-3f0b-d6fc-e619-5b2e97377660, NVIDIA GeForce RTX 3090, 15, 24110, 0`（索引、UUID、名称、已用 MiB、可用 MiB、利用率 %）。本轮 GPU 计算为 0。后续如获批启动前重新检查。
- 参考训练运行 `/data1/tw/xishu/PAM_Training/experiments/P1_4x4_IRSDE_seed777_formal_20261109_172219`。
- 历史轨迹诊断 `/data1/tw/xishu/PAM_Training/handoff/reports/ir_sde_failure_diagnosis_20261110`，50k 核验 `/data1/tw/xishu/PAM_Training/experiments/P0_IRSDE_50k_draw777_dev84_20261110_163257`。
- 归档 raw SHA-256 `2b5e191c496e60b293b279873cbe524f70e33cfd82ee535e5c3e8d65db8086f6`，冻结 Checkpoint SHA-256 `3d360a9aa36e5caec53db3237a229de69c6aa4a3f0db36d4635f43ddb3767db7`。

## 文件

- `README_codex_run.md`
- `observation_operator_definition.md`
- `observation_operator_audit.csv`
- `irsde_condition_dc_code_audit.csv`
- `dc_math_design.md`
- `dc_candidate_comparison.csv`
- `minimal_ablation_protocol.md`
- `final_recommendation.md`
- `observation_recompute_summary.json` 记录文件来源、逐对核验汇总和 GPU 状态。
- `dc_design_manifest.json` 记录交付文件校验值、状态及模型执行计数。
