# P2.0 停止报告

{
  "status": "P20_BLOCKED_GPU",
  "at": "2026-11-15T02:47:15.654854+08:00",
  "stage": "supervisor",
  "error": "P20_BLOCKED_GPU: four GPUs not safely idle",
  "traceback": "Traceback (most recent call last):\n  File \"/data1/tw/xishu/PAM_Training/experiments/P20_terminal_high_frequency_calibration_20261115/runtime/p20_run.py\", line 48, in <module>\n    try:main()\n        ^^^^^^\n  File \"/data1/tw/xishu/PAM_Training/experiments/P20_terminal_high_frequency_calibration_20261115/runtime/p20_run.py\", line 31, in main\n    run('loss_calibration',['calibrate'],True)\n  File \"/data1/tw/xishu/PAM_Training/experiments/P20_terminal_high_frequency_calibration_20261115/runtime/p20_run.py\", line 9, in run\n    ss=resource_gate();env['CUDA_VISIBLE_DEVICES']=','.join(g['uuid'] for g in sorted(ss['gpus'],key=lambda g:g['index']))\n       ^^^^^^^^^^^^^^^\n  File \"/data1/tw/xishu/PAM_Training/experiments/P20_terminal_high_frequency_calibration_20261115/runtime/p20_common.py\", line 98, in resource_gate\n    assert not ss['compute_apps'] and all(g['used_MiB']<=64 and g['utilization']<=1 for g in ss['gpus']),'P20_BLOCKED_GPU: four GPUs not safely idle'\nAssertionError: P20_BLOCKED_GPU: four GPUs not safely idle\n",
  "stopped": true
}

原错误日志保留，未自动重试、修改批量/LR/lambda或启动额外实验。
