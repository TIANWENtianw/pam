# PAM_NAFNet_DCR

新标准NAFNet直接监督B0；旧扩散项目PAM_Training单独保留。

AMP修复与2518步安全恢复验证通过，现有唯一B0已续训。实时进度请读PROJECT_STATE.json指向的分段status，不要重新启动训练。原始脚本与checkpoint不覆盖。

先读[续训继承说明](handoff/PAM_B0_AMP_RECOVERY_CONTINUE_20261104.md)、[恢复验证](recovery/amp_retry_v1/ENGINEERING_REPORT.md)及[机器状态](PROJECT_STATE.json)。

B0完整数值、统一历史推理与血管结构视觉审核完成前，不开发创新模块。弱细支遗漏、密集融合、错误连接是必审内容，不能只看SSIM。
