# Seed 777 与 Seed 888 配置差异

已逐项比对两路实际运行配置、完整日志、12000 步 checkpoint 和冻结文件哈希。

|项目|Seed 777 实际运行|Seed 888|判定|
|---|---|---|---|
|模型|B0、Restormer、Mamba|B0、Restormer|文档限定的两路复核|
|模型初始化和采样器 seed|777|888|唯一研究变量|
|运行入口|Conda 基础解释器|/data1/tw/xishu/.venv/bin/python|用户指定，复核核心依赖来源|
|B0 AMP|成功更新 scale 2048|初始 2048，复用其实际归档 worker|保持|
|Restormer AMP|首批溢出后 12000 个成功更新均为 16|从稳定 scale 16 开始，保留原同批回退|复现实测成功路径|
|工作目录|E3_arch_screen|E3_arch_screen_seed888|独立产物|
|world_size|4|4|保持|
|local_batch|1|1|保持|
|global_batch|4|4|保持|
|accumulate|1|1|保持|
|data_root|"/data1/tw/xishu/PAM_Training/handoff/reports/S4_sampling_comparison/generated_stride4_phase00"|"/data1/tw/xishu/PAM_Training/handoff/reports/S4_sampling_comparison/generated_stride4_phase00"|保持|
|train_rows|6768|6768|保持|
|dev_rows|84|84|保持|
|phase_yx|[0, 0]|[0, 0]|保持|
|stride|8|8|保持|
|augmentation|"none"|"none"|保持|
|LQ|"read frozen lq8_path; check O8/GT and expansion in memory"|"read frozen lq8_path; check O8/GT and expansion in memory"|保持|
|updates|12000|12000|保持|
|checkpoint_every|2000|2000|保持|
|smoke_updates|20|20|保持|
|loss|"mean L1 raw prediction vs GT"|"mean L1 raw prediction vs GT"|保持|
|optimizer|"AdamW"|"AdamW"|保持|
|lr|0.0002|0.0002|保持|
|betas|[0.9, 0.9]|[0.9, 0.9]|保持|
|weight_decay|0.0|0.0|保持|
|min_lr|1e-06|1e-06|保持|
|scheduler|"CosineAnnealingLR(T_max=12000)"|"CosineAnnealingLR(T_max=12000)"|保持|
|grad_norm_clip|1.0|1.0|保持|
|amp_growth_interval|65536|65536|保持|
|activation_checkpointing|false|false|保持|
|eval|"fixed step12000, full Dev84 once, raw un-clipped; no best-Dev selection"|"fixed step12000, full Dev84 once, raw un-clipped; no best-Dev selection"|保持|

NAFNet 与 Restormer 的模型构造参数均逐字段相同。两路均从头初始化。EMA 未在原运行中使用。
eval_dev.py 与 Seed 777 完全同字节，SHA-256 0abd232ab2a62e936bcaf78243271535036aa9e25282bae0ea9a0c8430f1e670。
固定困难子集使用 Seed 777 B0 的 Missing MSE 排序末 21 个样本，跨模型、跨 seed 共用。
