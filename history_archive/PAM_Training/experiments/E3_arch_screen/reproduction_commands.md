# E3-A reproduction

Use the server Python and frozen training_config.json. The controller checks four idle 3090s and binds UUIDs per launch.

```bash
cd /data1/tw/xishu/PAM_Training/experiments/E3_arch_screen
MKL_THREADING_LAYER=GNU OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 /home/momi/anaconda3/bin/python -B scripts/controller.py
```

Actual torchrun commands and UUID lists are recorded in logs/*_torchrun.command.json. Each arm runs 10 smoke updates, restores that full state in a new four-rank process group, completes 20 smoke updates, discards the smoke weights and starts from the recorded fresh seed. Use a clean independent experiment directory for a new replay.

The active queue starts at Restormer-Small using --start Restormer-Small after the B0 endpoint. See reports/STARTUP_RACE_REPAIR.json, reports/RESTORMER_AMP_REPAIR.json, and gpu_environment.json for the launch and numeric recovery history.
