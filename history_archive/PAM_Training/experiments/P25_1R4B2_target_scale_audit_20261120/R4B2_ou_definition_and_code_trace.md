# R4B2 OU 目标与时间尺度

Stage A 判定为 PASS。936 张验证 patch、五个节点均由冻结 GT、B0 与噪声种子在 CPU 回放，与保存的 GPU 输入 SHA 逐条比较。FP64 参考下的最大绝对前向重构误差为 1.29e-07，反算 epsilon 最大误差为 6.6e-07。重构与反算误差预算分别为 2e-7 和 1e-6。逐样本精确分位数存于两份重构 CSV。逐节点像素池化均值、标准差及误差数值按全量像素计算，池化分位数按跨 patch 轮换偏移的 stride127 抽样估计，并标明样本数。

- `/data1/tw/xishu/PAM_Training/experiments/P25_1_residualprior_eps_dsm_pilot_20261118/runtime/p251_model_data.py:24–41` 读取 Train 冻结的有符号 FP32 残差。4296 个保存数组全部与 `float32(GT/255)−B0` 逐元素相等。LQ4 为同一原始 GT 的 stride4 相位零采样后重复，B0 为冻结 OOF12k。mask 为固定采样相位。
- `/data1/tw/xishu/PAM_Training/experiments/P25_1R4B_forward_diagnostic_20261119/p251r4b_forward.py:108` 的 `load_case` 读取同坐标 Validation 和路由 B12k。该文件 `stable_seed`（120 行）和 `noise`（125 行）按冻结样本 seed 使用 PCG64 生成 FP32 `(256,256)` 噪声。批次叠成 `[B,1,256,256]`，同一样本的噪声跨两组及五个 τ 复用。训练入口 `/data1/tw/xishu/PAM_Training/experiments/P25_1_residualprior_eps_dsm_pilot_20261118/runtime/train_p25_1_eps_dsm.py:39–40` 使用 `randn_like` 和独立连续时间抽样。
- `/data1/tw/xishu/PAM_Training/experiments/P25_1_residualprior_eps_dsm_pilot_20261118/runtime/p251_common.py:43–47` 从原 100 区间 cosine 时钟及 `max_sigma=50` 构建 DeviceSafeClock。`P24_1_score_parameterization_alignment_20261118/runtime/aligned_epsilon_dsm.py:5–28` 定义 FP64 积分时钟、`a=exp(-τ)`、`b=(50/255) sqrt(-expm1(-2τ))`，先将 a 和 b 转为输入 FP32 后做两次乘法及一次加法。训练 τ 从 `(0,H]` 均匀抽样。`p251_model_data.py:9–22` 广播时间为 `[B,1,1,1]`，模型嵌入使用 FP32 `100τ/H`，并对同一 epsilon 做全张量均方误差。构造与 loss 路径无 clamp、事后缩放或逐图归一化。
- 时钟含 index0 的占位零值，实际诊断用 39、59、73、84、95 直接查表。历史账本中网络的 model_time 与查表的生成 τ 配对，所有 b 都为正。原始 `p22_residual.py:14–23` 拼接输入后才调用主干空间补齐和输出裁剪。当前 256×256 无额外补齐。
- `xτ/b−epsilon=(a/b)R`。每个样本/区域对照 MSE 为 `(a/b)^2 mean(R²)` 加 FP32 舍入误差。解析对照建立在 R=0 假设上，误差随残差能量及 a/b 变化。真实残差参与生成 xτ，由它精确反算 epsilon 是代数诊断。
