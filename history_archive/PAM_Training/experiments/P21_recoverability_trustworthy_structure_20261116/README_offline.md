# P2.1 服务器独立执行

预检已通过。独立session、stdin=/dev/null、无本地回调；断开SSH或关闭本机不会中断。B仅一张空闲GPU：复用P20 monitor117张draw777，补齐819张，另1张固定重放探针。90分钟软上限，逐样本保存预测和收据，不训练/不DDP。

B后自动CPU配对统计→C E1只读复盘→D 4x4/8x8观测支持→E结构分层→F复用monitor三draw波动→报告/哈希/停止。无安全GPU则只完成CPU已有资产分析，标记PARTIAL_GPU_BUSY，不排队、不干扰别人、不自动重跑。

状态analysis_status.json；日志run.log、logs/current_job.json、logs/*_stdout.log；最终analysis_report.md和deliverables_manifest.json。禁止重复启动或覆盖原始输入。
