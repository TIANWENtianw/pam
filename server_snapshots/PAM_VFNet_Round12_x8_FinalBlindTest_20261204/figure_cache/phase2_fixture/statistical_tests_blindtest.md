# 封存测试集配对统计

同一图像先对训练种子或扩散流平均。每一检验只使用两方法都有评分支持的配对。来源检验将逐图差值在每个来源内平均。逐图检验用于敏感性分析。双侧 Wilcoxon 符号秩检验去除零差，Holm 在每个域、每种分析单位内对预定的 77 项一起校正。小样本使用条件精确符号翻转，其他使用 SciPy 自动算法。未匹配支持不插补。

SciPy 1.12.0。报告 W、p、校正 p 和有效配对样本数。

## 实验室 24 张 · 来源

| 对比 | 指标 | 配对数 | 非零差数 | 中位差 | W | p | Holm p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 3 | 3 | -0.9745 | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 3 | 3 | -0.0092 | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 3 | 3 | +39.48 pp | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 3 | 3 | +7.03 pp | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 3 | 3 | +13.49 pp | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 3 | 3 | +19.13 pp | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 3 | 3 | +5.1631 | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | psnr | 3 | 3 | +0.6502 | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | ssim | 3 | 3 | +0.0427 | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | pair_separated | 3 | 3 | +25.30 pp | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | intact_retained | 3 | 3 | +11.56 pp | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | direction_hit | 3 | 3 | +13.59 pp | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 3 | 3 | +15.58 pp | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 3 | 3 | +1.5573 | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | psnr | 3 | 3 | -0.4460 | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | ssim | 3 | 3 | -0.0180 | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | pair_separated | 3 | 3 | +28.40 pp | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | intact_retained | 3 | 3 | +6.82 pp | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | direction_hit | 3 | 3 | +10.60 pp | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | contrast_2_ratio | 3 | 3 | +12.78 pp | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | unsupported_skeleton_per_1k | 3 | 3 | +3.8340 | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 3 | 3 | -0.9745 | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 3 | 3 | -0.0092 | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 3 | 3 | +39.48 pp | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 3 | 3 | +7.03 pp | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 3 | 3 | +13.49 pp | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 3 | 3 | +19.13 pp | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 3 | 3 | +5.1631 | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | psnr | 3 | 3 | +0.6502 | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | ssim | 3 | 3 | +0.0427 | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | pair_separated | 3 | 3 | +25.30 pp | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | intact_retained | 3 | 3 | +11.56 pp | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | direction_hit | 3 | 3 | +13.59 pp | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 3 | 3 | +15.58 pp | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 3 | 3 | +1.5573 | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | psnr | 3 | 3 | -0.6010 | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | ssim | 3 | 3 | -0.0213 | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | pair_separated | 3 | 3 | +19.00 pp | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | intact_retained | 3 | 3 | +0.62 pp | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | direction_hit | 3 | 3 | +6.50 pp | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | contrast_2_ratio | 3 | 3 | +10.57 pp | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | unsupported_skeleton_per_1k | 3 | 3 | +3.2388 | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | psnr | 3 | 3 | +0.0396 | 2 | 0.75 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | ssim | 3 | 3 | +0.0063 | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | pair_separated | 3 | 3 | +2.67 pp | 2 | 0.75 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | intact_retained | 3 | 3 | -0.06 pp | 2 | 0.75 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | direction_hit | 3 | 3 | -2.27 pp | 1 | 0.5 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | contrast_2_ratio | 3 | 3 | -1.08 pp | 2 | 0.75 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | unsupported_skeleton_per_1k | 3 | 3 | -0.2673 | 0 | 0.25 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 3 | 3 | +0.2122 | 0 | 0.25 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 3 | 3 | +0.0319 | 0 | 0.25 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 3 | 3 | +20.80 pp | 0 | 0.25 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 3 | 3 | +9.08 pp | 0 | 0.25 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 3 | 3 | +5.65 pp | 0 | 0.25 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 3 | 3 | +8.73 pp | 0 | 0.25 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 3 | 3 | +0.9014 | 0 | 0.25 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | psnr | 3 | 3 | +1.9152 | 0 | 0.25 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | ssim | 3 | 3 | +0.0847 | 0 | 0.25 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | pair_separated | 3 | 3 | +2.89 pp | 1 | 0.5 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | intact_retained | 3 | 3 | +11.54 pp | 0 | 0.25 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | direction_hit | 3 | 3 | +7.87 pp | 0 | 0.25 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 3 | 3 | +5.61 pp | 0 | 0.25 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 3 | 3 | -2.7260 | 0 | 0.25 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 3 | 3 | +0.0133 | 2 | 0.75 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 3 | 3 | +0.0091 | 0 | 0.25 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 3 | 3 | +31.48 pp | 0 | 0.25 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 3 | 3 | +12.53 pp | 0 | 0.25 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 3 | 3 | +8.33 pp | 0 | 0.25 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 3 | 3 | +11.19 pp | 0 | 0.25 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 3 | 3 | +0.8075 | 0 | 0.25 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | psnr | 3 | 3 | +1.6207 | 0 | 0.25 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | ssim | 3 | 3 | +0.0664 | 0 | 0.25 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | pair_separated | 3 | 3 | +14.83 pp | 0 | 0.25 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | intact_retained | 3 | 3 | +14.01 pp | 0 | 0.25 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | direction_hit | 3 | 3 | +12.75 pp | 0 | 0.25 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 3 | 3 | +9.48 pp | 0 | 0.25 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 3 | 3 | -3.5581 | 0 | 0.25 | 1 |

## 实验室 24 张 · 逐图

| 对比 | 指标 | 配对数 | 非零差数 | 中位差 | W | p | Holm p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 24 | 24 | -0.9917 | 1 | 2.384186e-07 | 1.430511e-05 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 24 | 24 | -0.0104 | 61 | 0.009575725 | 0.277696 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 13 | 13 | +53.33 pp | 2 | 0.0007324219 | 0.0300293 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 24 | 21 | +4.86 pp | 54 | 0.03191948 | 0.5107117 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 24 | 24 | +10.56 pp | 51 | 0.003504276 | 0.1156411 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 24 | 24 | +16.74 pp | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 24 | 24 | +4.3801 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | psnr | 24 | 24 | +0.7310 | 10 | 5.125999e-06 | 0.000266552 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | ssim | 24 | 24 | +0.0434 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | pair_separated | 13 | 13 | +27.78 pp | 13 | 0.02148438 | 0.4225421 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | intact_retained | 24 | 21 | +8.82 pp | 43 | 0.01012516 | 0.277696 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | direction_hit | 24 | 23 | +15.52 pp | 6 | 3.33786e-06 | 0.0001802444 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 24 | 24 | +12.05 pp | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 24 | 24 | +1.3233 | 60.5 | 0.009575725 | 0.277696 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | psnr | 24 | 24 | -0.4356 | 47 | 0.002245784 | 0.08121061 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | ssim | 24 | 24 | -0.0187 | 27 | 0.0001496077 | 0.006582737 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | pair_separated | 13 | 13 | +22.22 pp | 0 | 0.0002441406 | 0.01025391 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | intact_retained | 24 | 21 | +2.89 pp | 71 | 0.1280785 | 1 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | direction_hit | 24 | 24 | +8.77 pp | 57 | 0.006516099 | 0.2019991 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | contrast_2_ratio | 24 | 24 | +11.41 pp | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | unsupported_skeleton_per_1k | 24 | 24 | +3.5769 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 24 | 24 | -0.9917 | 1 | 2.384186e-07 | 1.430511e-05 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 24 | 24 | -0.0104 | 61 | 0.009575725 | 0.277696 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 13 | 13 | +53.33 pp | 2 | 0.0007324219 | 0.0300293 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 24 | 21 | +4.86 pp | 54 | 0.03191948 | 0.5107117 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 24 | 24 | +10.56 pp | 51 | 0.003504276 | 0.1156411 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 24 | 24 | +16.74 pp | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 24 | 24 | +4.3801 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | psnr | 24 | 24 | +0.7310 | 10 | 5.125999e-06 | 0.000266552 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | ssim | 24 | 24 | +0.0434 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | pair_separated | 13 | 13 | +27.78 pp | 13 | 0.02148438 | 0.4225421 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | intact_retained | 24 | 21 | +8.82 pp | 43 | 0.01012516 | 0.277696 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | direction_hit | 24 | 23 | +15.52 pp | 6 | 3.33786e-06 | 0.0001802444 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 24 | 24 | +12.05 pp | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 24 | 24 | +1.3233 | 60.5 | 0.009575725 | 0.277696 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | psnr | 24 | 24 | -0.6979 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | ssim | 24 | 24 | -0.0207 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | pair_separated | 13 | 12 | +9.26 pp | 3.5 | 0.002929688 | 0.1025391 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | intact_retained | 24 | 21 | +2.30 pp | 66 | 0.08879852 | 1 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | direction_hit | 24 | 21 | +6.12 pp | 15 | 0.0001306534 | 0.005972624 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | contrast_2_ratio | 24 | 24 | +10.43 pp | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | unsupported_skeleton_per_1k | 24 | 24 | +3.0048 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | psnr | 24 | 24 | +0.0508 | 125 | 0.4907986 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | ssim | 24 | 24 | +0.0061 | 26 | 0.0001270771 | 0.005972624 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | pair_separated | 13 | 10 | +3.33 pp | 18.5 | 0.3964844 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | intact_retained | 24 | 20 | -1.93 pp | 88 | 0.5397491 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | direction_hit | 24 | 22 | -1.48 pp | 92 | 0.2756267 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | contrast_2_ratio | 24 | 24 | -0.36 pp | 112 | 0.2896671 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | unsupported_skeleton_per_1k | 24 | 24 | -0.2138 | 73 | 0.02692771 | 0.4577711 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 24 | 24 | +0.2281 | 60 | 0.008714795 | 0.2614439 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 24 | 24 | +0.0277 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 13 | 10 | +12.04 pp | 3 | 0.009765625 | 0.277696 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 24 | 23 | +4.01 pp | 69 | 0.03543139 | 0.5107117 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 24 | 23 | +5.59 pp | 83 | 0.09798813 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 24 | 24 | +7.54 pp | 1 | 2.384186e-07 | 1.430511e-05 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 24 | 24 | +0.7050 | 70 | 0.0211271 | 0.4225421 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | psnr | 24 | 24 | +1.9297 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | ssim | 24 | 24 | +0.0815 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | pair_separated | 13 | 8 | +0.00 pp | 9.5 | 0.265625 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | intact_retained | 24 | 22 | +8.33 pp | 49 | 0.01032448 | 0.277696 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | direction_hit | 24 | 23 | +8.01 pp | 43.5 | 0.003070831 | 0.1044083 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 24 | 24 | +3.69 pp | 29 | 0.0002051592 | 0.008821845 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 24 | 24 | -2.2478 | 3 | 5.960464e-07 | 3.33786e-05 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 24 | 24 | +0.0205 | 150 | 1 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 24 | 24 | +0.0170 | 98 | 0.1433504 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 13 | 11 | +19.44 pp | 1 | 0.001953125 | 0.07421875 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 24 | 22 | +12.25 pp | 36 | 0.002194881 | 0.08121061 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 24 | 22 | +5.56 pp | 54.5 | 0.01895666 | 0.3980899 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 24 | 24 | +10.72 pp | 4 | 8.34465e-07 | 4.589558e-05 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 24 | 24 | +0.5085 | 95 | 0.1208402 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | psnr | 24 | 24 | +1.7014 | 11 | 6.556511e-06 | 0.0003278255 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | ssim | 24 | 24 | +0.0689 | 1 | 2.384186e-07 | 1.430511e-05 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | pair_separated | 13 | 12 | +16.67 pp | 21 | 0.1704102 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | intact_retained | 24 | 23 | +19.40 pp | 37.5 | 0.001458406 | 0.05687785 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | direction_hit | 24 | 23 | +8.49 pp | 21.5 | 0.0001277924 | 0.005972624 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 24 | 24 | +7.98 pp | 21 | 5.328655e-05 | 0.002557755 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 24 | 23 | -2.9586 | 9 | 7.867813e-06 | 0.0003855228 |

## 杜克 500 张 · 来源

| 对比 | 指标 | 配对数 | 非零差数 | 中位差 | W | p | Holm p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 2 | 2 | -0.5938 | 0 | 0.5 | 1 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 2 | 2 | +0.0591 | 1 | 1 | 1 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 2 | 2 | +23.55 pp | 0 | 0.5 | 1 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 2 | 2 | +12.73 pp | 0 | 0.5 | 1 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 2 | 2 | +20.98 pp | 0 | 0.5 | 1 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 2 | 2 | +20.49 pp | 0 | 0.5 | 1 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 2 | 2 | +4.7733 | 0 | 0.5 | 1 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | psnr | 2 | 2 | +0.8186 | 0 | 0.5 | 1 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | ssim | 2 | 2 | +0.0772 | 0 | 0.5 | 1 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | pair_separated | 2 | 2 | -1.14 pp | 1 | 1 | 1 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | intact_retained | 2 | 2 | +10.81 pp | 0 | 0.5 | 1 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | direction_hit | 2 | 2 | +10.09 pp | 0 | 0.5 | 1 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 2 | 2 | +14.30 pp | 0 | 0.5 | 1 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 2 | 2 | -3.5408 | 1 | 1 | 1 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | psnr | 2 | 2 | -0.7915 | 0 | 0.5 | 1 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | ssim | 2 | 2 | -0.0231 | 0 | 0.5 | 1 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | pair_separated | 2 | 2 | +18.72 pp | 0 | 0.5 | 1 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | intact_retained | 2 | 2 | +8.04 pp | 0 | 0.5 | 1 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | direction_hit | 2 | 2 | +12.59 pp | 0 | 0.5 | 1 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | contrast_2_ratio | 2 | 2 | +15.23 pp | 0 | 0.5 | 1 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | unsupported_skeleton_per_1k | 2 | 2 | +5.1467 | 0 | 0.5 | 1 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 2 | 2 | -0.5938 | 0 | 0.5 | 1 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 2 | 2 | +0.0591 | 1 | 1 | 1 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 2 | 2 | +23.55 pp | 0 | 0.5 | 1 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 2 | 2 | +12.73 pp | 0 | 0.5 | 1 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 2 | 2 | +20.98 pp | 0 | 0.5 | 1 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 2 | 2 | +20.49 pp | 0 | 0.5 | 1 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 2 | 2 | +4.7733 | 0 | 0.5 | 1 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | psnr | 2 | 2 | +0.8186 | 0 | 0.5 | 1 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | ssim | 2 | 2 | +0.0772 | 0 | 0.5 | 1 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | pair_separated | 2 | 2 | -1.14 pp | 1 | 1 | 1 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | intact_retained | 2 | 2 | +10.81 pp | 0 | 0.5 | 1 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | direction_hit | 2 | 2 | +10.09 pp | 0 | 0.5 | 1 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 2 | 2 | +14.30 pp | 0 | 0.5 | 1 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 2 | 2 | -3.5408 | 1 | 1 | 1 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | psnr | 2 | 2 | -1.0459 | 0 | 0.5 | 1 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | ssim | 2 | 2 | -0.0339 | 0 | 0.5 | 1 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | pair_separated | 2 | 2 | +9.52 pp | 0 | 0.5 | 1 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | intact_retained | 2 | 2 | +4.72 pp | 0 | 0.5 | 1 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | direction_hit | 2 | 2 | +10.87 pp | 0 | 0.5 | 1 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | contrast_2_ratio | 2 | 2 | +12.03 pp | 0 | 0.5 | 1 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | unsupported_skeleton_per_1k | 2 | 2 | +5.0337 | 0 | 0.5 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | psnr | 2 | 2 | -0.1777 | 0 | 0.5 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | ssim | 2 | 2 | -0.0022 | 0 | 0.5 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | pair_separated | 2 | 2 | -0.63 pp | 0 | 0.5 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | intact_retained | 2 | 2 | -0.97 pp | 1 | 1 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | direction_hit | 2 | 2 | -0.72 pp | 0 | 0.5 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | contrast_2_ratio | 2 | 2 | +0.94 pp | 1 | 1 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | unsupported_skeleton_per_1k | 2 | 2 | -0.1012 | 1 | 1 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 2 | 2 | +0.3543 | 1 | 1 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 2 | 2 | +0.0957 | 0 | 0.5 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 2 | 2 | +15.41 pp | 1 | 1 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 2 | 2 | +10.51 pp | 1 | 1 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 2 | 2 | +14.44 pp | 0 | 0.5 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 2 | 2 | +10.96 pp | 0 | 0.5 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 2 | 2 | +0.3408 | 1 | 1 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | psnr | 2 | 2 | +1.7667 | 0 | 0.5 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | ssim | 2 | 2 | +0.1138 | 0 | 0.5 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | pair_separated | 2 | 2 | -9.28 pp | 1 | 1 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | intact_retained | 2 | 2 | +8.59 pp | 0 | 0.5 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | direction_hit | 2 | 2 | +3.55 pp | 1 | 1 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 2 | 2 | +4.77 pp | 1 | 1 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 2 | 2 | -7.9733 | 0 | 0.5 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 2 | 2 | +0.4646 | 1 | 1 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 2 | 2 | +0.0662 | 1 | 1 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 2 | 2 | +23.49 pp | 0 | 0.5 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 2 | 2 | +15.59 pp | 0 | 0.5 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 2 | 2 | +12.78 pp | 0 | 0.5 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 2 | 2 | +11.93 pp | 0 | 0.5 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 2 | 2 | -0.6914 | 0 | 0.5 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | psnr | 2 | 2 | +1.8771 | 0 | 0.5 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | ssim | 2 | 2 | +0.0842 | 0 | 0.5 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | pair_separated | 2 | 2 | -1.20 pp | 1 | 1 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | intact_retained | 2 | 2 | +13.67 pp | 0 | 0.5 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | direction_hit | 2 | 2 | +1.89 pp | 1 | 1 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 2 | 2 | +5.74 pp | 1 | 1 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 2 | 2 | -9.0054 | 0 | 0.5 | 1 |

## 杜克 500 张 · 逐图

| 对比 | 指标 | 配对数 | 非零差数 | 中位差 | W | p | Holm p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 24 | 24 | -0.6732 | 9 | 3.933907e-06 | 0.0001927614 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 24 | 24 | +0.0043 | 110 | 0.2643429 | 1 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 21 | 19 | +17.04 pp | 33 | 0.01078415 | 0.3235245 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 24 | 22 | +8.33 pp | 61 | 0.03289413 | 0.8223534 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 24 | 24 | +11.65 pp | 5 | 1.192093e-06 | 6.556511e-05 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 24 | 24 | +8.37 pp | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 24 | 24 | +5.0099 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | psnr | 24 | 24 | +0.9938 | 6 | 1.66893e-06 | 8.511543e-05 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | ssim | 24 | 24 | +0.0838 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | pair_separated | 21 | 18 | +0.00 pp | 66 | 0.4107666 | 1 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | intact_retained | 24 | 18 | +6.25 pp | 35 | 0.02600098 | 0.7020264 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | direction_hit | 24 | 24 | +5.78 pp | 33 | 0.0003727674 | 0.01565623 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 24 | 24 | +6.18 pp | 17 | 2.467632e-05 | 0.001110435 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 24 | 24 | -6.0847 | 34 | 0.0004298687 | 0.01719475 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | psnr | 24 | 24 | -0.8087 | 2 | 3.576279e-07 | 2.074242e-05 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | ssim | 24 | 24 | -0.0263 | 5 | 1.192093e-06 | 6.556511e-05 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | pair_separated | 21 | 17 | +11.11 pp | 18 | 0.003631592 | 0.1234741 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | intact_retained | 24 | 20 | +5.62 pp | 55 | 0.06227112 | 1 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | direction_hit | 24 | 24 | +9.56 pp | 10 | 5.125999e-06 | 0.000240922 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | contrast_2_ratio | 24 | 24 | +8.01 pp | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | unsupported_skeleton_per_1k | 24 | 24 | +5.0504 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 24 | 24 | -0.6732 | 9 | 3.933907e-06 | 0.0001927614 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 24 | 24 | +0.0043 | 110 | 0.2643429 | 1 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 21 | 19 | +17.04 pp | 33 | 0.01078415 | 0.3235245 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 24 | 22 | +8.33 pp | 61 | 0.03289413 | 0.8223534 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 24 | 24 | +11.65 pp | 5 | 1.192093e-06 | 6.556511e-05 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 24 | 24 | +8.37 pp | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 24 | 24 | +5.0099 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | psnr | 24 | 24 | +0.9938 | 6 | 1.66893e-06 | 8.511543e-05 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | ssim | 24 | 24 | +0.0838 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | pair_separated | 21 | 18 | +0.00 pp | 66 | 0.4107666 | 1 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | intact_retained | 24 | 18 | +6.25 pp | 35 | 0.02600098 | 0.7020264 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | direction_hit | 24 | 24 | +5.78 pp | 33 | 0.0003727674 | 0.01565623 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 24 | 24 | +6.18 pp | 17 | 2.467632e-05 | 0.001110435 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 24 | 24 | -6.0847 | 34 | 0.0004298687 | 0.01719475 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | psnr | 24 | 24 | -0.9337 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | ssim | 24 | 24 | -0.0377 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | pair_separated | 21 | 17 | +8.64 pp | 15 | 0.001937866 | 0.07097769 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | intact_retained | 24 | 15 | +1.47 pp | 19.5 | 0.01885986 | 0.5280762 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | direction_hit | 24 | 21 | +8.40 pp | 0 | 9.536743e-07 | 5.340576e-05 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | contrast_2_ratio | 24 | 24 | +6.06 pp | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | unsupported_skeleton_per_1k | 24 | 24 | +5.1660 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | psnr | 24 | 24 | -0.1664 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | ssim | 24 | 24 | -0.0018 | 25 | 0.000107646 | 0.004628778 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | pair_separated | 21 | 14 | +0.00 pp | 39.5 | 0.4351807 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | intact_retained | 24 | 14 | +0.00 pp | 43 | 0.5726318 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | direction_hit | 24 | 19 | -0.38 pp | 52 | 0.08742905 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | contrast_2_ratio | 24 | 24 | +0.19 pp | 81 | 0.04906118 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | unsupported_skeleton_per_1k | 24 | 24 | +0.0636 | 144.5 | 0.8995701 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 24 | 24 | +0.0307 | 105 | 0.2076166 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 24 | 24 | +0.0375 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 21 | 17 | +8.15 pp | 40 | 0.08865356 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 24 | 21 | +7.29 pp | 69 | 0.1110582 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 24 | 22 | +5.33 pp | 35 | 0.001918316 | 0.07097769 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 24 | 24 | +4.42 pp | 5 | 1.192093e-06 | 6.556511e-05 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 24 | 24 | -0.1965 | 129.5 | 0.5838062 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | psnr | 24 | 24 | +1.8433 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | ssim | 24 | 24 | +0.1216 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | pair_separated | 21 | 18 | -14.81 pp | 41.5 | 0.05539703 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | intact_retained | 24 | 18 | +6.57 pp | 48 | 0.1058197 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | direction_hit | 24 | 21 | +0.92 pp | 85 | 0.3038158 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 24 | 24 | +0.69 pp | 95 | 0.1208402 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 24 | 24 | -10.0545 | 3 | 5.960464e-07 | 3.397465e-05 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 24 | 24 | -0.1849 | 143 | 0.8553357 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 24 | 24 | -0.0110 | 115 | 0.3305051 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 21 | 16 | +11.11 pp | 6.5 | 0.0004882812 | 0.01855469 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 24 | 19 | +10.42 pp | 26 | 0.003780365 | 0.124752 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 24 | 22 | +5.22 pp | 42 | 0.004684925 | 0.1499176 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 24 | 24 | +4.43 pp | 10 | 5.125999e-06 | 0.000240922 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 24 | 24 | -0.7165 | 56.5 | 0.005897641 | 0.1828269 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | psnr | 24 | 24 | +1.6291 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | ssim | 24 | 24 | +0.0836 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | pair_separated | 21 | 21 | -11.11 pp | 96 | 0.5167608 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | intact_retained | 24 | 17 | +3.54 pp | 17 | 0.003158569 | 0.1105499 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | direction_hit | 24 | 24 | -1.81 pp | 142 | 0.8333734 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 24 | 24 | +2.55 pp | 76 | 0.03398514 | 0.8223534 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 24 | 24 | -8.8468 | 0 | 1.192093e-07 | 9.179115e-06 |

