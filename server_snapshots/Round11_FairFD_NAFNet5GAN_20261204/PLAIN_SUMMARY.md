# V11 原版拓扑基线与 NAFNet 模块实验

按双域、两个种子的七项预设排名，推荐冻结 **V11 PAM-VFNet + BgQuiet + 5% GAN**。封存测试集像素读取数为 0。

## 对照差值与模块消融

| 域 | 比较 | 配对种子 | PSNR (dB) | SSIM | 双线分离率 | 细线保持率 | 2 px 对比／HQ | 假骨架／千像素 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 实验室 | V11 MDSA + 5% GAN 相对 2020 FD-UNet 拓扑复现 ×8 | 2 | -0.92 dB | -0.0093 | +41.32 pp | +8.66 pp | +18.37 pp | +4.9016 |
| 实验室 | V11 完整 PAM-VFNet + 5% GAN 相对 2020 FD-UNet 拓扑复现 ×8 | 2 | -0.90 dB | -0.0094 | +42.03 pp | +9.61 pp | +18.46 pp | +4.8910 |
| 实验室 | V11 PAM-VFNet + BgQuiet + 5% GAN 相对 2020 FD-UNet 拓扑复现 ×8 | 2 | -0.92 dB | -0.0087 | +42.17 pp | +8.10 pp | +18.45 pp | +4.8554 |
| 实验室 | V11 PAM-VFNet + BgQuiet + 5% GAN 相对 本地 IR-SDE 722k + 规则 ×8 DC | 均值差 | +0.69 dB | +0.0441 | +26.40 pp | +9.95 pp | +15.71 pp | +1.3830 |
| 实验室 | V11 PAM-VFNet + BgQuiet + 5% GAN 相对 本地 IR-SDE 722k 原输出 | 均值差 | +0.69 dB | +0.0441 | +26.21 pp | +9.95 pp | +15.70 pp | +1.4066 |
| 实验室 | V11 MDSA + 5% GAN 相对 旧 S2 5% PatchGAN (12k) | 2 | +0.03 dB | +0.0053 | +1.65 pp | -0.52 pp | -0.62 pp | -0.2013 |
| 实验室 | V11 完整 PAM-VFNet + 5% GAN 相对 旧 S2 5% PatchGAN (12k) | 2 | +0.05 dB | +0.0052 | +2.36 pp | +0.44 pp | -0.53 pp | -0.2119 |
| 实验室 | V11 PAM-VFNet + BgQuiet + 5% GAN 相对 旧 S2 5% PatchGAN (12k) | 2 | +0.03 dB | +0.0059 | +2.50 pp | -1.07 pp | -0.54 pp | -0.2475 |
| 实验室 | V11 完整 PAM-VFNet + 5% GAN 相对 V11 MDSA + 5% GAN | 2 | +0.02 dB | -0.0001 | +0.70 pp | +0.96 pp | +0.09 pp | -0.0106 |
| 实验室 | V11 PAM-VFNet + BgQuiet + 5% GAN 相对 V11 完整 PAM-VFNet + 5% GAN | 2 | -0.01 dB | +0.0007 | +0.14 pp | -1.51 pp | -0.01 pp | -0.0356 |
| 杜克 | V11 MDSA + 5% GAN 相对 2020 FD-UNet 拓扑复现 ×8 | 2 | -0.43 dB | +0.0749 | +28.26 pp | +15.44 pp | +20.47 pp | +4.8131 |
| 杜克 | V11 完整 PAM-VFNet + 5% GAN 相对 2020 FD-UNet 拓扑复现 ×8 | 2 | -0.41 dB | +0.0751 | +28.23 pp | +15.43 pp | +20.39 pp | +4.7797 |
| 杜克 | V11 PAM-VFNet + BgQuiet + 5% GAN 相对 2020 FD-UNet 拓扑复现 ×8 | 2 | -0.42 dB | +0.0757 | +28.14 pp | +15.53 pp | +20.52 pp | +4.7758 |
| 杜克 | V11 PAM-VFNet + BgQuiet + 5% GAN 相对 本地 IR-SDE 722k + 规则 ×8 DC | 均值差 | +0.98 dB | +0.0790 | +8.01 pp | +14.35 pp | +15.01 pp | -2.5887 |
| 杜克 | V11 PAM-VFNet + BgQuiet + 5% GAN 相对 本地 IR-SDE 722k 原输出 | 均值差 | +0.98 dB | +0.0791 | +7.97 pp | +14.35 pp | +15.01 pp | -2.5844 |
| 杜克 | V11 MDSA + 5% GAN 相对 旧 S2 5% PatchGAN (12k) | 2 | -0.20 dB | -0.0032 | -1.17 pp | +0.56 pp | +0.62 pp | -0.0061 |
| 杜克 | V11 完整 PAM-VFNet + 5% GAN 相对 旧 S2 5% PatchGAN (12k) | 2 | -0.19 dB | -0.0031 | -1.19 pp | +0.55 pp | +0.53 pp | -0.0396 |
| 杜克 | V11 PAM-VFNet + BgQuiet + 5% GAN 相对 旧 S2 5% PatchGAN (12k) | 2 | -0.20 dB | -0.0024 | -1.29 pp | +0.64 pp | +0.67 pp | -0.0434 |
| 杜克 | V11 完整 PAM-VFNet + 5% GAN 相对 V11 MDSA + 5% GAN | 2 | +0.01 dB | +0.0002 | -0.03 pp | -0.01 pp | -0.08 pp | -0.0335 |
| 杜克 | V11 PAM-VFNet + BgQuiet + 5% GAN 相对 V11 完整 PAM-VFNet + 5% GAN | 2 | -0.01 dB | +0.0006 | -0.09 pp | +0.10 pp | +0.13 pp | -0.0039 |

FD 使用审计过的 FDOriginal 拓扑及本轮指定的双线性输入，规则 8×8 单通道。它采用 BN、MSE 和直接输出。NAFNet 使用同等点数的 S2 交错采样。两者差值同时反映采样、骨干与输出约束。

旧第 4 列与 V11 的比较还涉及初始化检查点与学习率。完整组相对 MDSA 隔离了跳连门控，静默组相对完整组隔离了背景正则。锐度的定量代理为 2 px 横向对比，局部图供核查边缘和细分支。

## 冻结后外部单图

| 方法 | 种子 | 疑似针刺 | PSNR (dB) | SSIM | 双线分离率 | 细线保持率 | 2 px 对比／HQ | 假骨架／千像素 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2020 FD-UNet 拓扑复现 ×8 | 12345 | 0 | 26.13 dB | 0.6390 | — | 50.00% | 58.16% | 4.4379 |
| 2020 FD-UNet 拓扑复现 ×8 | 23456 | 0 | 26.97 dB | 0.8327 | — | 50.00% | 59.28% | 4.2992 |
| V11 MDSA + 5% GAN | 12345 | 0 | 26.78 dB | 0.8382 | — | 0.00% | 93.20% | 7.2347 |
| V11 MDSA + 5% GAN | 23456 | 0 | 26.52 dB | 0.8387 | — | 0.00% | 102.70% | 5.8709 |
| V11 完整 PAM-VFNet + 5% GAN | 12345 | 0 | 26.78 dB | 0.8384 | — | 0.00% | 93.07% | 7.2347 |
| V11 完整 PAM-VFNet + 5% GAN | 23456 | 0 | 26.53 dB | 0.8381 | — | 0.00% | 102.23% | 6.3563 |
| V11 PAM-VFNet + BgQuiet + 5% GAN | 12345 | 0 | 26.77 dB | 0.8385 | — | 0.00% | 93.23% | 7.1884 |
| V11 PAM-VFNet + BgQuiet + 5% GAN | 23456 | 0 | 26.48 dB | 0.8386 | — | 0.00% | 102.99% | 5.9172 |

针刺为阈值识别的疑似区域。外部样图与 SSS-PAM 截图中 GT 面板的对应关系尚未确认。

## 冻结权重

- 主权重，种子 12345。权重 /data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round11_FairFD_NAFNet5GAN_20261204/runs/V11_PAM_VFNet_BgQuiet_GAN005_s12345/stage2/final.pt。SHA-256 a02ff7837261bd141708922986a459d1bad3d002bdec3a84244b99b83362df7a。
- 复核权重，种子 23456。权重 /data1/tw/xishu/PAM_Training/experiments/PAM_VFNet_Round11_FairFD_NAFNet5GAN_20261204/runs/V11_PAM_VFNet_BgQuiet_GAN005_s23456/stage2/final.pt。SHA-256 fde7d3a042b0992d8c597a96bdceca5c0a3d6fe7905ef6bb74fb6d4d11ce998e。

[总表](TABLE1_r11_fair_nafnet_x8.md) · [配对差值](paired_changes.csv) · [针刺审计](needle_audit_summary.csv) · [冻结记录](selection.json)
