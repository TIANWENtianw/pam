# Route A OU 反解

历史代数评分 `/data1/tw/xishu/PAM_Training/experiments/P25_1R_reverse_instability_audit_20261119/stage2_forward_only_20261119/runtime/s2_metrics.py:5–9` 已使用 `r_hat=(x_tau−b*epsilon_hat)/a`。Route A `perturb` 与 `coefficients` 位于 `/data1/tw/xishu/PAM_Training/experiments/P24_1_score_parameterization_alignment_20261118/runtime/aligned_epsilon_dsm.py:14–23`，积分时钟在 `/data1/tw/xishu/PAM_Training/experiments/P25_0_full_model_interface_data_freeze_audit_20261118/runtime/route_a_integration.py:7–13`。R4C-D 的 `state_for` 使用该正向时钟。历史报告在 FP64 NumPy 中评分，本次以可微 PyTorch 包装复用同一代数式和原 `perturb` 的系数转 FP32 顺序，最后加原 FP32 B0 得到 image 域估计。未改变归一化、前向时间或网络，也未使用事后投影、clamp 或系数截断。

预测误差满足 `image_hat−image = (b/a)(epsilon−epsilon_hat)` 加 FP32 舍入误差。合成检查覆盖全部标定节点，最大 b/a=39.2152。反解是单时点训练诊断，使用当时 OU 状态；K16 另有轨迹与预算。
