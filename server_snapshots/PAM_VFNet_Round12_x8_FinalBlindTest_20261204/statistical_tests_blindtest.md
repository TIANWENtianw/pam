# 封存测试集配对统计

同一图像先对训练种子或扩散流平均。每一检验只使用两方法都有评分支持的配对。来源检验将逐图差值在每个来源内平均。逐图检验用于敏感性分析。双侧 Wilcoxon 符号秩检验去除零差，Holm 在每个域、每种分析单位内对预定的 77 项一起校正。小样本使用条件精确符号翻转，其他使用 SciPy 自动算法。未匹配支持不插补。

SciPy 1.12.0。报告 W、p、校正 p 和有效配对样本数。

## 实验室 24 张 · 来源

| 对比 | 指标 | 配对数 | 非零差数 | 中位差 | W | p | Holm p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 3 | 3 | -1.1451 | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 3 | 3 | -0.0207 | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 3 | 3 | +20.37 pp | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 3 | 3 | +6.28 pp | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 3 | 3 | +9.72 pp | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 3 | 3 | +17.06 pp | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 3 | 3 | +4.8929 | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | psnr | 3 | 3 | +0.5800 | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | ssim | 3 | 3 | +0.0396 | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | pair_separated | 3 | 3 | -2.22 pp | 1 | 0.5 | 1 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | intact_retained | 3 | 3 | +15.00 pp | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | direction_hit | 3 | 3 | +13.02 pp | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 3 | 3 | +11.80 pp | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 3 | 3 | +0.7194 | 2 | 0.75 | 1 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | psnr | 3 | 3 | -0.5729 | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | ssim | 3 | 3 | -0.0186 | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | pair_separated | 3 | 3 | +10.59 pp | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | intact_retained | 3 | 3 | +9.29 pp | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | direction_hit | 3 | 3 | +7.88 pp | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | contrast_2_ratio | 3 | 3 | +11.80 pp | 0 | 0.25 | 1 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | unsupported_skeleton_per_1k | 3 | 3 | +3.0727 | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 3 | 3 | -1.0375 | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 3 | 3 | -0.0216 | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 3 | 3 | +20.48 pp | 1 | 0.5 | 1 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 3 | 3 | +8.45 pp | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 3 | 3 | +8.50 pp | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 3 | 3 | +26.21 pp | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 3 | 3 | +4.8048 | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | psnr | 3 | 3 | +0.5637 | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | ssim | 3 | 3 | +0.0387 | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | pair_separated | 3 | 3 | -6.48 pp | 2 | 0.75 | 1 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | intact_retained | 3 | 3 | +15.01 pp | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | direction_hit | 3 | 3 | +13.89 pp | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 3 | 3 | +18.78 pp | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 3 | 3 | +0.6313 | 3 | 1 | 1 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | psnr | 3 | 3 | -0.7051 | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | ssim | 3 | 3 | -0.0234 | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | pair_separated | 3 | 3 | +12.04 pp | 3 | 1 | 1 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | intact_retained | 3 | 3 | +4.39 pp | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | direction_hit | 3 | 3 | +10.61 pp | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | contrast_2_ratio | 3 | 3 | +12.87 pp | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | unsupported_skeleton_per_1k | 3 | 3 | +3.6274 | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | psnr | 3 | 3 | +0.0599 | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | ssim | 3 | 3 | +0.0080 | 0 | 0.25 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | pair_separated | 3 | 3 | -4.40 pp | 3 | 1 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | intact_retained | 3 | 3 | +4.44 pp | 1 | 0.5 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | direction_hit | 3 | 3 | +0.17 pp | 2 | 0.75 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | contrast_2_ratio | 3 | 3 | +0.41 pp | 2 | 0.75 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | unsupported_skeleton_per_1k | 3 | 3 | -0.1300 | 0 | 0.25 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 3 | 3 | +0.3031 | 1 | 0.5 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 3 | 3 | +0.0224 | 0 | 0.25 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 3 | 3 | -0.81 pp | 3 | 1 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 3 | 3 | +5.29 pp | 0 | 0.25 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 3 | 3 | +2.64 pp | 1 | 0.5 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 3 | 3 | +11.38 pp | 0 | 0.25 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 3 | 3 | +0.3900 | 3 | 1 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | psnr | 3 | 3 | +1.8602 | 0 | 0.25 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | ssim | 3 | 3 | +0.0827 | 0 | 0.25 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | pair_separated | 3 | 3 | -12.11 pp | 0 | 0.25 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | intact_retained | 3 | 3 | +12.74 pp | 0 | 0.25 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | direction_hit | 3 | 3 | +6.04 pp | 0 | 0.25 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 3 | 3 | +3.95 pp | 0 | 0.25 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 3 | 3 | -3.5957 | 0 | 0.25 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 3 | 3 | -0.0795 | 1 | 0.5 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 3 | 3 | +0.0040 | 3 | 1 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 3 | 3 | +12.50 pp | 2 | 0.75 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 3 | 3 | +13.09 pp | 1 | 0.5 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 3 | 3 | +1.76 pp | 2 | 0.75 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 3 | 3 | +5.39 pp | 0 | 0.25 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 3 | 3 | +0.5706 | 2 | 0.75 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | psnr | 3 | 3 | +1.3999 | 0 | 0.25 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | ssim | 3 | 3 | +0.0556 | 0 | 0.25 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | pair_separated | 3 | 3 | -17.59 pp | 2 | 0.75 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | intact_retained | 3 | 3 | +20.08 pp | 0 | 0.25 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | direction_hit | 3 | 3 | +4.34 pp | 1 | 0.5 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 3 | 3 | +3.46 pp | 0 | 0.25 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 3 | 3 | -3.6029 | 0 | 0.25 | 1 |

## 实验室 24 张 · 逐图

| 对比 | 指标 | 配对数 | 非零差数 | 中位差 | W | p | Holm p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 24 | 24 | -1.2122 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 24 | 24 | -0.0207 | 5 | 1.192093e-06 | 6.198883e-05 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 12 | 11 | +14.81 pp | 9.5 | 0.03515625 | 1 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 24 | 19 | +3.24 pp | 28 | 0.005146027 | 0.1801109 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 24 | 23 | +10.58 pp | 14 | 2.622604e-05 | 0.00112772 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 24 | 24 | +17.04 pp | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 24 | 24 | +4.2298 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | psnr | 24 | 24 | +0.5363 | 8 | 2.980232e-06 | 0.0001400709 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | ssim | 24 | 24 | +0.0407 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | pair_separated | 12 | 8 | +0.00 pp | 15 | 0.7265625 | 1 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | intact_retained | 24 | 22 | +15.02 pp | 0 | 4.768372e-07 | 2.670288e-05 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | direction_hit | 24 | 23 | +10.66 pp | 2 | 7.152557e-07 | 3.862381e-05 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 24 | 24 | +11.66 pp | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 24 | 24 | +0.4681 | 115 | 0.3305051 | 1 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | psnr | 24 | 24 | -0.5132 | 1 | 2.384186e-07 | 1.430511e-05 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | ssim | 24 | 24 | -0.0209 | 2 | 3.576279e-07 | 2.074242e-05 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | pair_separated | 12 | 10 | +9.72 pp | 7 | 0.03320312 | 1 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | intact_retained | 24 | 19 | +7.50 pp | 5 | 3.814697e-05 | 0.001602173 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | direction_hit | 24 | 20 | +7.34 pp | 0 | 1.907349e-06 | 9.536743e-05 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | contrast_2_ratio | 24 | 24 | +12.57 pp | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | unsupported_skeleton_per_1k | 24 | 24 | +2.7679 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 24 | 24 | -1.1502 | 10 | 5.125999e-06 | 0.000235796 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 24 | 24 | -0.0214 | 5 | 1.192093e-06 | 6.198883e-05 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 12 | 11 | +21.11 pp | 12.5 | 0.07128906 | 1 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 24 | 19 | +9.89 pp | 45.5 | 0.04558563 | 1 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 24 | 23 | +9.14 pp | 39 | 0.00165987 | 0.05975533 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 24 | 24 | +16.65 pp | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 24 | 24 | +4.3165 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | psnr | 24 | 24 | +0.5923 | 20 | 4.422665e-05 | 0.001813293 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | ssim | 24 | 24 | +0.0395 | 2 | 3.576279e-07 | 2.074242e-05 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | pair_separated | 12 | 12 | -3.70 pp | 31 | 0.5546875 | 1 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | intact_retained | 24 | 22 | +12.25 pp | 22 | 0.0002555847 | 0.009712219 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | direction_hit | 24 | 23 | +10.95 pp | 25 | 0.0002148151 | 0.00837779 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 24 | 24 | +13.75 pp | 4 | 8.34465e-07 | 4.422665e-05 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 24 | 24 | +0.5952 | 122.5 | 0.4558743 | 1 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | psnr | 24 | 24 | -0.5271 | 13 | 1.049042e-05 | 0.0004615784 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | ssim | 24 | 24 | -0.0204 | 7 | 2.264977e-06 | 0.0001109838 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | pair_separated | 12 | 10 | +6.94 pp | 13 | 0.1582031 | 1 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | intact_retained | 24 | 16 | +3.08 pp | 25 | 0.02496338 | 0.7988281 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | direction_hit | 24 | 23 | +10.95 pp | 1 | 4.768372e-07 | 2.670288e-05 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | contrast_2_ratio | 24 | 24 | +13.51 pp | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | unsupported_skeleton_per_1k | 24 | 24 | +3.2533 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | psnr | 24 | 24 | +0.0805 | 83 | 0.05642664 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | ssim | 24 | 24 | +0.0088 | 1 | 2.384186e-07 | 1.430511e-05 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | pair_separated | 12 | 9 | +0.00 pp | 19.5 | 0.7578125 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | intact_retained | 24 | 21 | +1.09 pp | 86.5 | 0.3376598 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | direction_hit | 24 | 19 | +0.00 pp | 89 | 0.8287849 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | contrast_2_ratio | 24 | 24 | +0.37 pp | 136 | 0.7047565 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | unsupported_skeleton_per_1k | 24 | 24 | -0.0982 | 123.5 | 0.4558743 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 24 | 24 | +0.0624 | 104 | 0.1973784 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 24 | 24 | +0.0207 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 12 | 11 | +2.78 pp | 24 | 0.4511719 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 24 | 22 | +3.87 pp | 77.5 | 0.1206775 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 24 | 24 | +1.03 pp | 118 | 0.3747504 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 24 | 24 | +5.84 pp | 7 | 2.264977e-06 | 0.0001109838 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 24 | 24 | +0.1734 | 131 | 0.6033114 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | psnr | 24 | 24 | +1.8448 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | ssim | 24 | 24 | +0.0825 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | pair_separated | 12 | 12 | -16.67 pp | 15 | 0.06152344 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | intact_retained | 24 | 22 | +11.07 pp | 43.5 | 0.005928516 | 0.2015696 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | direction_hit | 24 | 23 | +4.51 pp | 79 | 0.07486916 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 24 | 24 | +4.31 pp | 71 | 0.02293205 | 0.7567577 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 24 | 24 | -2.9817 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 24 | 24 | +0.0313 | 125 | 0.4907986 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 24 | 24 | +0.0067 | 148 | 0.9664472 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 12 | 8 | +5.56 pp | 9 | 0.25 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 24 | 22 | +4.83 pp | 75 | 0.09841061 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 24 | 20 | +0.00 pp | 99 | 0.8408222 | 1 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 24 | 24 | +6.76 pp | 25 | 0.000107646 | 0.00430584 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 24 | 24 | -0.1560 | 141 | 0.8115357 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | psnr | 24 | 24 | +1.5492 | 10 | 5.125999e-06 | 0.000235796 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | ssim | 24 | 24 | +0.0641 | 0 | 1.192093e-07 | 9.179115e-06 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | pair_separated | 12 | 12 | -4.72 pp | 32 | 0.6088867 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | intact_retained | 24 | 23 | +12.65 pp | 31 | 0.0005517006 | 0.02041292 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | direction_hit | 24 | 24 | +3.01 pp | 102 | 0.1779802 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 24 | 24 | +2.12 pp | 100 | 0.1599853 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 24 | 24 | -2.9817 | 0 | 1.192093e-07 | 9.179115e-06 |

## 杜克 500 张 · 来源

| 对比 | 指标 | 配对数 | 非零差数 | 中位差 | W | p | Holm p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 35 | 35 | -0.7419 | 105 | 0.0003297168 | 0.003626885 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 35 | 35 | +0.0890 | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 35 | 35 | +21.94 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 35 | 35 | +14.13 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 35 | 35 | +18.43 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 35 | 35 | +19.80 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 35 | 35 | +5.3578 | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | psnr | 35 | 35 | +0.5665 | 2 | 1.74623e-10 | 4.48199e-09 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | ssim | 35 | 35 | +0.0417 | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | pair_separated | 35 | 35 | +4.56 pp | 98 | 0.0001920857 | 0.002497114 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | intact_retained | 35 | 35 | +11.76 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | direction_hit | 35 | 35 | +11.79 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 35 | 35 | +12.16 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 35 | 35 | +0.4392 | 141 | 0.003588518 | 0.03588518 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | psnr | 35 | 35 | -1.0434 | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | ssim | 35 | 35 | -0.0416 | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | pair_separated | 35 | 35 | +20.38 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | intact_retained | 35 | 35 | +7.66 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | direction_hit | 35 | 35 | +13.51 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | contrast_2_ratio | 35 | 35 | +13.43 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | unsupported_skeleton_per_1k | 35 | 35 | +6.3406 | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 35 | 35 | -0.2351 | 205 | 0.07261793 | 0.5809435 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 35 | 35 | +0.1115 | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 35 | 35 | +31.18 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 35 | 35 | +20.47 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 35 | 35 | +26.00 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 35 | 35 | +25.72 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 35 | 35 | +4.3801 | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | psnr | 35 | 35 | +1.0786 | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | ssim | 35 | 35 | +0.0684 | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | pair_separated | 35 | 35 | +10.43 pp | 24 | 4.435424e-08 | 7.096678e-07 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | intact_retained | 35 | 35 | +19.21 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | direction_hit | 35 | 35 | +17.05 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 35 | 35 | +18.47 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 35 | 35 | -0.0955 | 310 | 0.9419905 | 1 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | psnr | 35 | 35 | -1.0047 | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | ssim | 35 | 35 | -0.0320 | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | pair_separated | 35 | 35 | +12.43 pp | 1 | 1.164153e-10 | 4.48199e-09 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | intact_retained | 35 | 35 | +8.34 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | direction_hit | 35 | 35 | +11.54 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | contrast_2_ratio | 35 | 35 | +14.10 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | unsupported_skeleton_per_1k | 35 | 35 | +5.0248 | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | psnr | 35 | 35 | -0.1858 | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | ssim | 35 | 35 | -0.0007 | 215 | 0.1036913 | 0.7258389 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | pair_separated | 35 | 35 | -0.95 pp | 171 | 0.01740726 | 0.1566653 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | intact_retained | 35 | 35 | +0.48 pp | 252 | 0.3100774 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | direction_hit | 35 | 35 | +0.01 pp | 297 | 0.777118 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | contrast_2_ratio | 35 | 35 | +0.72 pp | 52 | 2.297515e-06 | 3.21652e-05 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | unsupported_skeleton_per_1k | 35 | 35 | -0.1025 | 262 | 0.3944658 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 35 | 35 | +0.8447 | 1 | 1.164153e-10 | 4.48199e-09 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 35 | 35 | +0.1463 | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 35 | 35 | +19.30 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 35 | 35 | +18.85 pp | 1 | 1.164153e-10 | 4.48199e-09 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 35 | 35 | +18.89 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 35 | 35 | +14.90 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 35 | 34 | +0.4176 | 94 | 0.0002683887 | 0.003220664 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | psnr | 35 | 35 | +1.9821 | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | ssim | 35 | 35 | +0.1035 | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | pair_separated | 35 | 35 | +1.19 pp | 264 | 0.4128334 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | intact_retained | 35 | 35 | +16.09 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | direction_hit | 35 | 35 | +10.30 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 35 | 35 | +9.02 pp | 9 | 1.920853e-09 | 3.26545e-08 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 35 | 35 | -4.2067 | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 35 | 35 | +1.1911 | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 35 | 35 | +0.1227 | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 35 | 35 | +16.57 pp | 3 | 2.910383e-10 | 5.238689e-09 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 35 | 35 | +20.01 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 35 | 35 | +13.16 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 35 | 35 | +13.44 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 35 | 35 | -1.1458 | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | psnr | 35 | 35 | +2.3038 | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | ssim | 35 | 35 | +0.0804 | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | pair_separated | 35 | 35 | -2.19 pp | 272 | 0.4910652 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | intact_retained | 35 | 35 | +20.24 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | direction_hit | 35 | 35 | +6.62 pp | 28 | 8.632196e-08 | 1.294829e-06 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 35 | 35 | +7.81 pp | 0 | 5.820766e-11 | 4.48199e-09 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 35 | 35 | -5.9271 | 0 | 5.820766e-11 | 4.48199e-09 |

## 杜克 500 张 · 逐图

| 对比 | 指标 | 配对数 | 非零差数 | 中位差 | W | p | Holm p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 500 | 500 | -0.8713 | 17336 | 1.330083e-44 | 2.660165e-43 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 500 | 500 | +0.0833 | 2851 | 2.3703e-76 | 1.114041e-74 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 398 | 366 | +22.22 pp | 1560 | 2.637207e-56 | 7.647899e-55 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 469 | 430 | +14.29 pp | 4305.5 | 1.000566e-59 | 3.20181e-58 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 475 | 468 | +20.71 pp | 343.5 | 1.916108e-77 | 9.388929e-76 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 481 | 481 | +19.59 pp | 77 | 2.591154e-80 | 1.476958e-78 |
| Ours-S0 · V12 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 500 | 480 | +5.5589 | 11 | 2.49878e-80 | 1.471269e-78 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | psnr | 500 | 500 | +0.5147 | 8133 | 9.095344e-64 | 3.365277e-62 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | ssim | 500 | 500 | +0.0421 | 5 | 1.303298e-83 | 9.738336e-82 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | pair_separated | 398 | 380 | +4.24 pp | 26338.5 | 4.204005e-06 | 3.363204e-05 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | intact_retained | 469 | 429 | +12.28 pp | 7700.5 | 1.527955e-50 | 3.819887e-49 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | direction_hit | 475 | 459 | +11.67 pp | 1978.5 | 2.08059e-71 | 8.738477e-70 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 481 | 481 | +12.00 pp | 1059 | 1.127254e-77 | 5.748996e-76 |
| Ours-S0 · V12 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 500 | 480 | +0.8668 | 32344.5 | 7.074804e-17 | 8.489764e-16 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | psnr | 500 | 500 | -1.0825 | 0 | 1.264719e-83 | 9.738336e-82 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | ssim | 500 | 500 | -0.0410 | 0 | 1.264719e-83 | 9.738336e-82 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | pair_separated | 398 | 366 | +18.89 pp | 1265.5 | 2.597412e-57 | 7.792235e-56 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | intact_retained | 469 | 415 | +6.67 pp | 10324.5 | 4.017e-41 | 7.230601e-40 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | direction_hit | 475 | 465 | +13.08 pp | 84 | 1.129069e-77 | 5.748996e-76 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | contrast_2_ratio | 481 | 481 | +13.61 pp | 116 | 3.304746e-80 | 1.850658e-78 |
| Ours-S0 · V12 相对 规则 S0 NAFNet 纯 L1 | unsupported_skeleton_per_1k | 500 | 480 | +5.9403 | 0 | 2.332877e-80 | 1.399726e-78 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 500 | 500 | -0.3844 | 34368 | 2.290209e-18 | 2.977271e-17 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 500 | 500 | +0.1091 | 103 | 2.347527e-83 | 1.525892e-81 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 398 | 382 | +30.56 pp | 3723 | 2.853485e-52 | 7.41906e-51 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 469 | 450 | +21.43 pp | 4106 | 4.975442e-64 | 1.890668e-62 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 475 | 469 | +25.89 pp | 1143 | 2.052235e-75 | 9.44028e-74 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 481 | 481 | +25.67 pp | 322 | 1.191201e-79 | 6.432485e-78 |
| Ours-S2 · V11 BgQuiet 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 500 | 482 | +4.6748 | 131.5 | 2.493676e-80 | 1.471269e-78 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | psnr | 500 | 500 | +0.9413 | 1339 | 3.628296e-80 | 1.995563e-78 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | ssim | 500 | 500 | +0.0654 | 0 | 1.264719e-83 | 9.738336e-82 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | pair_separated | 398 | 380 | +9.26 pp | 19040 | 1.174004e-15 | 1.174004e-14 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | intact_retained | 469 | 445 | +18.42 pp | 5394 | 1.124116e-59 | 3.484758e-58 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | direction_hit | 475 | 469 | +16.98 pp | 3202.5 | 6.587802e-70 | 2.700999e-68 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 481 | 481 | +17.26 pp | 1164 | 2.145304e-77 | 1.029746e-75 |
| Ours-S2 · V11 BgQuiet 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 500 | 481 | +0.1502 | 53289 | 0.1256137 | 0.753682 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | psnr | 500 | 500 | -1.0381 | 2 | 1.280012e-83 | 9.738336e-82 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | ssim | 500 | 500 | -0.0327 | 0 | 1.264719e-83 | 9.738336e-82 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | pair_separated | 398 | 350 | +11.11 pp | 3432 | 4.912437e-47 | 1.080736e-45 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | intact_retained | 469 | 427 | +7.50 pp | 9762 | 5.012894e-45 | 1.052708e-43 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | direction_hit | 475 | 463 | +11.36 pp | 951.5 | 6.345096e-75 | 2.855293e-73 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | contrast_2_ratio | 481 | 481 | +14.65 pp | 37 | 2.018673e-80 | 1.23139e-78 |
| Ours-S2 · V11 BgQuiet 相对 密行 S2 NAFNet 纯 L1 | unsupported_skeleton_per_1k | 500 | 481 | +5.3335 | 0 | 1.601297e-80 | 1.008817e-78 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | psnr | 500 | 500 | -0.1943 | 3614 | 1.836716e-74 | 7.89788e-73 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | ssim | 500 | 500 | -0.0007 | 47298 | 2.118432e-06 | 1.906589e-05 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | pair_separated | 398 | 301 | +0.00 pp | 18065.5 | 0.002034013 | 0.01423809 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | intact_retained | 469 | 341 | +0.00 pp | 28561.5 | 0.7443732 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | direction_hit | 475 | 396 | +0.00 pp | 38370.5 | 0.6824325 | 1 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | contrast_2_ratio | 481 | 481 | +0.67 pp | 28835 | 1.306234e-21 | 1.959352e-20 |
| Ours-S2 · V11 BgQuiet 相对 旧 S2 5% PatchGAN | unsupported_skeleton_per_1k | 500 | 477 | +0.0000 | 55225 | 0.5553194 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 500 | 500 | +0.5463 | 8939 | 5.989774e-62 | 2.036523e-60 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 500 | 500 | +0.1446 | 0 | 1.264719e-83 | 9.738336e-82 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 398 | 358 | +16.98 pp | 7770.5 | 1.739688e-35 | 2.957469e-34 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 469 | 442 | +18.18 pp | 6905.5 | 3.442571e-55 | 9.6392e-54 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 475 | 468 | +18.79 pp | 3849.5 | 4.882335e-68 | 1.952934e-66 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 481 | 481 | +14.31 pp | 716 | 1.366216e-78 | 7.240947e-77 |
| Ours-Fidelity · R9 S2 2% 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 500 | 480 | +0.4449 | 32825.5 | 2.664512e-16 | 2.930964e-15 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | psnr | 500 | 500 | +1.8878 | 0 | 1.264719e-83 | 9.738336e-82 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | ssim | 500 | 500 | +0.1006 | 0 | 1.264719e-83 | 9.738336e-82 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | pair_separated | 398 | 378 | +0.00 pp | 34989 | 0.6973928 | 1 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | intact_retained | 469 | 444 | +14.71 pp | 9796 | 1.61477e-48 | 3.71397e-47 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | direction_hit | 475 | 460 | +10.14 pp | 13127 | 1.988833e-44 | 3.778782e-43 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 481 | 481 | +6.39 pp | 12834 | 1.567411e-49 | 3.761787e-48 |
| Ours-Fidelity · R9 S2 2% 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 500 | 481 | -3.4613 | 1004.5 | 8.064626e-78 | 4.193605e-76 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | psnr | 500 | 500 | +0.9244 | 3487 | 8.938312e-75 | 3.932857e-73 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | ssim | 500 | 500 | +0.1195 | 27 | 1.487478e-83 | 9.817356e-82 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | pair_separated | 398 | 361 | +14.21 pp | 9652.5 | 4.032449e-31 | 6.451918e-30 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | intact_retained | 469 | 444 | +19.61 pp | 3092.5 | 1.1361e-65 | 4.430792e-64 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | direction_hit | 475 | 464 | +13.89 pp | 6127 | 1.74752e-61 | 5.766817e-60 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | contrast_2_ratio | 481 | 481 | +13.56 pp | 19 | 1.804053e-80 | 1.118513e-78 |
| Ours-CAS · V7.1 相对 2020 FD-UNet 拓扑复现 ×8 | unsupported_skeleton_per_1k | 500 | 478 | -1.0055 | 6841 | 1.831319e-62 | 6.592748e-61 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | psnr | 500 | 500 | +2.2571 | 1 | 1.272343e-83 | 9.738336e-82 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | ssim | 500 | 500 | +0.0772 | 0 | 1.264719e-83 | 9.738336e-82 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | pair_separated | 398 | 370 | +0.00 pp | 33720 | 0.7716246 | 1 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | intact_retained | 469 | 445 | +16.67 pp | 4445.5 | 3.489056e-62 | 1.221169e-60 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | direction_hit | 475 | 468 | +4.84 pp | 27769 | 2.06483e-20 | 2.890761e-19 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | contrast_2_ratio | 481 | 481 | +6.24 pp | 10653 | 2.944745e-54 | 7.950811e-53 |
| Ours-CAS · V7.1 相对 IR-SDE 722k + 规则 DC | unsupported_skeleton_per_1k | 500 | 483 | -5.2122 | 40 | 9.682929e-81 | 6.197074e-79 |

