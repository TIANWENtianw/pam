# PAM_NAFNet_DCR

独立标准NAFNet直接监督B0：单通道LQ→HQ、随机初始化、仅L1。与旧扩散实验项目PAM_Training区分。

当前唯一正式B0已成功更新2518次，在第2519次尝试因AMP缩放梯度溢出停止。尚未完成，未重启；latest/best为2000步，unsafe失败现场未经完整恢复验证。不要重新启动同配置训练或直接回滚覆盖日志。

先读[当前停训核查和继承说明](audit/B0_FORMAL_BLOCKER_REVIEW_20261104.md)及[机器状态](PROJECT_STATE.json)。阶段指标只作中期记录；正式结果需数值与弱细支、融合、错误连接的视觉复核。B0完成前不开发创新模块。

原工程审计：[B0_ENGINEERING_REPORT](audit/B0_ENGINEERING_REPORT.md)；推荐配置：[nafnet_b0_recommended.yaml](configs/nafnet_b0_recommended.yaml)。
