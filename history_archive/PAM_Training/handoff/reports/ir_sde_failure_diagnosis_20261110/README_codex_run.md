# 只读诊断执行记录

环境 `/data1/tw/xishu/.venv/bin/python`，PyTorch 2.6.0+cu124，CPU 单线程。源实验 `/data1/tw/xishu/PAM_Training/experiments/P1_4x4_IRSDE_seed777_formal_20261109_172219`。
P0-A 盘点检查点和逐步日志，P0-B/D 复算已归档预测并分组，P0-C 做代码与 CPU 标量调度核验，P0-E 核查可比性。原实验及数据保持只读。本轮预测数、优化器更新数和 CUDA 上下文创建数均为 0。

19 个未归档步数在 `checkpoint_prediction_availability.csv` 标明。相关推理子任务停在批准点。

## 交付文件

- `archived_prediction_recompute.json`
- `asset_inventory_and_environment.json`
- `checkpoint_inventory.csv`
- `checkpoint_inventory_notes.md`
- `checkpoint_metrics.csv`
- `checkpoint_metrics_by_group.csv`
- `checkpoint_metrics_summary.json`
- `checkpoint_prediction_availability.csv`
- `checkpoint_training_segments.csv`
- `checkpoint_trajectory_analysis.md`
- `code_audit.csv`
- `comparability_review.md`
- `difficult_group_metrics.csv`
- `difficult_sample_analysis.md`
- `final_diagnosis.md`
- `schedule_numeric_audit.json`
- `training_curve.csv`
- `training_log_summary.json`
- `worst_patch_delta.csv`

