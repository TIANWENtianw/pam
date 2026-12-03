# Stage C-B 配置草案，暂缓提交

待冻结真实 DDP 入口和完整验证协议后再提交启动指令。拟按 Scratch → Synthetic Pretrained 依次各用四卡，FP32、TF32 Off、global batch 4、local batch 1。每组 10 步预热和 50 步计时，总计最多 120 次临时更新，短 benchmark 上限 1800 秒及 2 GPU-hours。

验证候选复用 R4B 的 936×1×5 前向、原指标和原汇总规则，39 张 Monitor 单列。冻结前需写明输入临时模型、实际 rank 分工、后处理、输出及 Checkpoint I/O 采用每组一次或一个代表组。本文件不作为启动凭据。
