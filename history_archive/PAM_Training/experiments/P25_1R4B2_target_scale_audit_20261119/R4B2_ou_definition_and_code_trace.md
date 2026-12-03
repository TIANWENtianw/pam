# R4B2 OU 目标与时间尺度

Stage A 判定为 PASS。936 张验证 patch、五个节点均由冻结 GT、B0 与噪声种子在 CPU 回放。保存的 GPU 输入 SHA 与 CPU 回放逐条比较。每节点匹配数和 FP64 参考误差见 `R4B2_validation_replay_summary.json`。重构与反算误差阈值分别取 2e-7、1e-6，作为本次 FP32 回放的绝对误差预算。

- `/data1/tw/xishu/PAM_Training/experiments/P25_1_residualprior_eps_dsm_pilot_20261118/runtime/p251_model_data.py:24–41` 读取 Train 冻结的有符号 FP32 残差。4296 个保存数组全部与 `float32(GT/255)−B0` 逐元素相等。LQ4 为同一原始 GT 的 stride4 相位零采样后重复，B0 为冻结 OOF12k。mask 为固定采样相位。
- `/data1/tw/xishu/PAM_Training/experiments/P25_1R4B_forward_diagnostic_20261119/p251r4b_forward.py` 的 `load_case`（99–109 行）、`stable_seed`/`noise`（112–119 行）从相同坐标定义读取 Validation。Gaussian 由 PCG64 按冻结样本 seed 生成 FP32 `(256,256)` 噪声。批次叠成 `[B,1,256,256]`，同一样本的噪声跨两组及五个 τ 复用。训练入口 `/data1/tw/xishu/PAM_Training/experiments/P25_1_residualprior_eps_dsm_pilot_20261118/runtime/train_p25_1_eps_dsm.py:39–40` 使用 `randn_like` 和独立连续时间抽样。
- `/data1/tw/xishu/PAM_Training/experiments/P25_1_residualprior_eps_dsm_pilot_20261118/runtime/p251_common.py:43–47` 从原 100 区间 cosine 时钟及 `max_sigma=50` 构建 DeviceSafeClock。`P24_1_score_parameterization_alignment_20261118/runtime/aligned_epsilon_dsm.py:5–28` 定义 FP64 积分时钟、`a=exp(-τ)`、`b=(50/255) sqrt(-expm1(-2τ))`，先将 a 和 b 转为输入 FP32 后做两次乘法及一次加法。训练 τ 从 `(0,H]` 均匀抽样。`p251_model_data.py:9–22` 广播时间为 `[B,1,1,1]`，模型嵌入使用 FP32 `100τ/H`，并对同一 epsilon 做全张量均方误差。构造与 loss 路径无 clamp、事后缩放或逐图归一化。
- `xτ/b−epsilon=(a/b)R`。每个样本/区域对照 MSE 为 `(a/b)^2 mean(R²)` 加 FP32 舍入误差，误差随 a/b 缩小。解析输入对照的正确性依赖 R 的大小，属于 R=0 假设下的对照。真实残差本身参与生成 xτ，反算恒等式是审计。
