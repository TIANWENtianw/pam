# E3-A 骨干网络对照结果

Seed 777 的三路训练与 Dev84 评价于 2026 年 11 月 7 日 20:37:47（香港时间）完成。**建议保留 NAFNet-B0 作为下一阶段骨干**。它在 9 个内容组的 Missing MSE 均低于两个替代模型，内容组等权的弱候选带误差和固定剖面误差也最低。

三路各完成 12000 次四卡 NCCL DDP 更新，使用有效全局 Batch 4、冻结 Train 6768、phase00 的原始 LQ8、直接 GT L1 和固定终点。逐步核对了 12000 个训练批次指纹，三路完全一致。训练记录含每路 6 个周期 checkpoint，三个 12000 步终点文件的 SHA-256 均复核通过。三个终点覆盖同一批 84 个 Patch 和 378 条固定剖面。

## Dev84 数值结果

图像指标采用未裁剪浮点输出，按 Patch → 来源 → 9 内容组等权汇总。弱候选带为原始灰度 63≤GT<130 的未采样像素。Profile MAE 包含所有固定剖面，并按剖面 → ROI → 内容组汇总。

| 骨干 | Raw PSNR (dB) ↑ | Raw SSIM ↑ | Missing MSE ↓ | Observed MSE ↓ | 弱带 Missing MAE ↓ | 全线 Profile MAE ↓ |
|---|---:|---:|---:|---:|---:|---:|
| NAFNet-B0 | **24.1065** | **0.654861** | **0.0054920** | **1.1992e-6** | **0.100547** | **0.041962** |
| Restormer-Small | 23.9201 | 0.651515 | 0.0058087 | 6.7001e-6 | 0.102500 | 0.042593 |
| MambaIRv2-S | 23.7784 | 0.637826 | 0.0058718 | 1.4515e-5 | 0.108759 | 0.044123 |

相对 B0，Restormer 的 Missing MSE、弱带 MAE 和 Profile MAE 分别增加 5.77%、1.94% 和 1.51%。Mamba 分别增加 6.92%、8.17% 和 5.15%。两个替代模型分别有 19/84 和 7/84 个 Patch 的 Missing MSE 优于 B0。事后按 B0 的 Missing MSE 选出误差最高的 21 个 Patch，再在同一子集比较，三路均值依次为 0.010521、0.011121、0.011223。

Restormer 的 Patch 中位 PSNR 和 SSIM 略高于 B0（25.6549 dB、0.692415 对 25.5582 dB、0.690749），Missing MSE 中位数略低（0.002764 对 0.002826）。组等权和固定困难子集的误差仍支持 B0。完整的 Patch 均值、中位数、9 组结果和样本排序见 architecture_comparison.csv 与 dev84_metrics.csv。

## 局部结构与错误亮响应

| 骨干 | 单峰有效 /223 ↑ | 双峰解析 /155 ↑ | 固定 GT 峰强误差 ↓ | 固定 GT 谷值误差 ↓ | 暗区错误亮像素率 ↓ | 超调像素率 ↓ |
|---|---:|---:|---:|---:|---:|---:|
| NAFNet-B0 | 180 | 36 | **0.08906** | 0.05538 | 0.452% | 0.255% |
| Restormer-Small | 180 | **37** | 0.08959 | **0.05031** | 0.528% | 0.349% |
| MambaIRv2-S | 173 | 25 | 0.10280 | 0.05981 | **0.357%** | **0.217%** |

在 B0 与 Restormer 都有效的 170 条单峰剖面上，Restormer 的峰位 MAE 为 1.017 px、FWHM MAE 为 1.523 px，B0 分别为 1.026 px、1.664 px。Restormer 改善了 185/378 条剖面的全线误差，193 条退化。数字峰谷结果支持局部宽度保真改善，血管连续性和解剖伪结构仍缺少人工核验。Mamba 的暗区错误亮响应更少，同时有效单峰和解析双峰也更少。

## 计算成本

| 骨干 | 参数量 | 已计 MACs/图 | 每卡峰值已分配显存 | 训练时长 | 单图延时 | 完整终点文件 |
|---|---:|---:|---:|---:|---:|---:|
| NAFNet-B0 | 17.11M | 15.88G | 0.82 GiB | 37.9 分钟 | 49.0 ms | 206.2 MB |
| Restormer-Small | 6.71M | 37.60G | 2.19 GiB | 27.9 分钟 | 47.8 ms | 80.9 MB |
| MambaIRv2-S | 0.768M | 72.79G | 13.69 GiB | 140.9 分钟 | 407.5 ms | 11.1 MB |

峰值取四卡中最高的 PyTorch 已分配显存。单图延时使用同一张 Dev84 输入、同卡及 FP16 autocast。统一计数器只计支持的算子，Mamba 融合 Selective Scan 的内部递推未计入。完整终点文件包含优化器与恢复状态。

Restormer 的训练较快，参数量较少，且局部宽度与暗谷误差有优势，可作为需要这些特性的备选。Mamba 的参数最少，实际显存、训练时间和单图延时最高，本轮质量指标不足以支持承担额外成本。

## 运行差异与证据边界

B0 首次正式启动的日志竞态在 0 次更新时修复。Restormer 的首次四卡试跑因 FP16 缩放溢出停在 0 次更新，复测采用相同批次回退并通过 20 步 Smoke Test 与恢复校验。Restormer 的全部正式成功更新使用损失缩放 16，B0 与 Mamba 为 2048。后续队列还修正了 MKL 线程层启动冲突。实际入口为 Conda 基础解释器，已核对 tw/.venv 的 Python 二进制与关键依赖来源一致。模型结果仅覆盖这一轮 Seed 777 和 Dev84，Seed 888 仍待复核。

证据位于本实验目录中的 E3_ARCH_SCREEN_REPORT.md（reports 子目录）、training_config.json、gpu_environment.json、training_log.csv、dev84_metrics.csv、structure_metrics.csv、architecture_comparison.csv、model_complexity.csv 与 checkpoint_manifest.json。
