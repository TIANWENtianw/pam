# P2.0 停止报告

{
  "status": "P20_BLOCKED_GPU",
  "at": "2026-11-15T02:43:01.766880+08:00",
  "stage": "preflight",
  "error": "P20_BLOCKED_GPU: four GPUs not safely idle",
  "traceback": "Traceback (most recent call last):\n  File \"/data1/tw/xishu/PAM_Training/experiments/P20_terminal_high_frequency_calibration_20261115/runtime/p20_preflight.py\", line 65, in <module>\n    try:main()\n        ^^^^^^\n  File \"/data1/tw/xishu/PAM_Training/experiments/P20_terminal_high_frequency_calibration_20261115/runtime/p20_preflight.py\", line 39, in main\n    ss=resource_gate();write('00_preflight/GPU_before.json',ss)\n       ^^^^^^^^^^^^^^^\n  File \"/data1/tw/xishu/PAM_Training/experiments/P20_terminal_high_frequency_calibration_20261115/runtime/p20_common.py\", line 96, in resource_gate\n    assert not ss['compute_apps'] and all(g['used_MiB']<1024 and g['utilization']==0 for g in ss['gpus']),'P20_BLOCKED_GPU: four GPUs not safely idle'\nAssertionError: P20_BLOCKED_GPU: four GPUs not safely idle\n",
  "stopped": true
}

原错误日志保留，未自动重试、修改批量/LR/lambda或启动额外实验。
