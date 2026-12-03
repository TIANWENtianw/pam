# P23停止记录

{
  "status": "P23_BLOCKED",
  "at": "2026-11-17T15:49:49.156947+08:00",
  "error": "train_cf_fold_00 exited1; no automatic retries or hyperparameter changes",
  "traceback": "Traceback (most recent call last):\n  File \"/data1/tw/xishu/PAM_Training/experiments/P23_group_OOF_residual_preparation_20261117/runtime/p23_run.py\", line 37, in <module>\n    try:main()\n        ^^^^^^\n  File \"/data1/tw/xishu/PAM_Training/experiments/P23_group_OOF_residual_preparation_20261117/runtime/p23_run.py\", line 25, in main\n    run(f'train_cf_fold_{k:02d}',distributed('fold_train.py',k),True)\n  File \"/data1/tw/xishu/PAM_Training/experiments/P23_group_OOF_residual_preparation_20261117/runtime/p23_run.py\", line 13, in run\n    if rc:raise RuntimeError(f'{label} exited{rc}; no automatic retries or hyperparameter changes')\n          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\nRuntimeError: train_cf_fold_00 exited1; no automatic retries or hyperparameter changes\n",
  "formal_residual_updates": 0,
  "stopped": true
}

保留所有已完成折与日志，不自动重试，不启动ResidualPrior。
