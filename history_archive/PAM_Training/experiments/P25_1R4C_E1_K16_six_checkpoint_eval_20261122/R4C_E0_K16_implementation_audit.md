# K16 历史实现与接口审计

此前真实执行入口为 `/data1/tw/xishu/PAM_Training/experiments/P25_1_residualprior_eps_dsm_pilot_20261118/runtime_recovery_v2/p251_evaluate.py:13–33`，由原 P25.1 recovery v2 日志及启动回执确认。`runtime/p251_evaluate.py` 与 recovery v2 的 `k16` AST 一致。旧流程曾在 NumPy 的随机种子位宽处失败，恢复版修正种子兼容并保留实际 K16 前向调用。P25.0 的 `sample_k16` 是带 `SYNTHETIC_AUDIT_ONLY` 保护的接口自测。通用 IRSDE 原生 `reverse_sde` 逐物理区间调用一次估计，不能作为 K16 路径。E1 直接调用 recovery v2 原函数的可审计副本，逐步噪声适配器仅为两处 `randn_like` 供应配对张量；模型与公式沿用冻结代码。

六组均 CPU 试载 668 个 FP32 参数张量，共 76,606,081 参数。复核非 EMA `model` 字段，未加载历史优化器用于推理。输入 `[1,1,256,256]` 为 OU 残差状态与 LQ4、固定 M4、B0，`tau` FP64 后转原 FP32 model time。原输出保留 Raw=`B0+residual` 和投影 DC 两份，不作裁切。两份输出未观测像素逐位一致。观测一致性的比较以 Raw 为主，DC 是相同的硬投影对照。

CPU 合成 fixture 检查对同一历史随机流复用时输出完全一致，显式逐步键重复时输出也逐位相等。真实新权重的轨迹、耗时与 GPU 复现性仍由 Pilot 测量。历史较早的真实权重曾在第 1600 次前向后的末态触发尺度门槛，证据仍单列。
