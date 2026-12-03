# GPU0停止记录

{
  "status": "P23_BLOCKED",
  "at": "2026-11-17T17:19:12.550911+08:00",
  "error": "RuntimeError('train_cf_fold_00_GPU0 exited1; no automatic retry or hyperparameter change')",
  "traceback": "Traceback (most recent call last):\n  File \"/data1/tw/xishu/PAM_Training/experiments/P23_group_OOF_residual_preparation_20261117/gpu0_resume_20261117_v2/runtime/gpu0_run.py\", line 34, in <module>\n    try:main()\n        ^^^^^^\n  File \"/data1/tw/xishu/PAM_Training/experiments/P23_group_OOF_residual_preparation_20261117/gpu0_resume_20261117_v2/runtime/gpu0_run.py\", line 23, in main\n    run(f'train_cf_fold_{k:02d}_GPU0',[PY,'-B',str(P/'runtime/fold_train_gpu0.py'),'--fold',str(k)],True)\n  File \"/data1/tw/xishu/PAM_Training/experiments/P23_group_OOF_residual_preparation_20261117/gpu0_resume_20261117_v2/runtime/gpu0_run.py\", line 13, in run\n    if rc:raise RuntimeError(f'{label} exited{rc}; no automatic retry or hyperparameter change')\n          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\nRuntimeError: train_cf_fold_00_GPU0 exited1; no automatic retry or hyperparameter change\n",
  "formal_residual_updates": 0,
  "stopped": true,
  "execution": "GPU0_SINGLE_CARD"
}

保留检查点与日志，不自动重试，不启动ResidualPrior。
