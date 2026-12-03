# Seed 888 训练报告

运行入口为 /data1/tw/xishu/.venv/bin/python。有效全局 Batch 4，每卡 Batch 1。
PyTorch 2.6.0+cu124，CUDA 12.4，NCCL 2.21.5。
配置 SHA-256 为 d9af271c03d07ed07f92e91d3a4095fc189b196e7755f7e0578c6e81cb3a8afb。

|模型|正式成功更新|四卡 Smoke|10 步恢复|实际损失缩放|耗时 min|峰值已分配 GiB|Dev84|
|---|---:|---|---|---|---:|---:|---:|
|NAFNet-B0|12000|20|10|{'2048.0': 12000}|33.24|0.82|84|
|Restormer-Small|12000|20|10|{'16.0': 12000}|29.97|2.19|84|

NAFNet-B0 的实际命令收据为 logs/NAFNet-B0_formal_12000_torchrun.command.json。
Restormer-Small 的实际命令收据为 logs/Restormer-Small_formal_12000_torchrun.command.json。

NAFNet-B0 的 AMP 回退事件数为 0。

Restormer-Small 的 AMP 回退事件数为 0。

两路已配对且完全一致的批次指纹数为 12000。
