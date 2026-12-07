# Stride-8 factorial comparisons with the frozen selected model

域内按来源等权。粗体和下划线分别标记第一与第二个不同数值。星号仅为 Duke 来源级 Holm 结果。Δ 为当前展示行减去前一行。A+B 与 A+C 属于平行分支，预注册因子对照及完整指标估计见统计文件。

### Lab (24 patches, 3 fields)

| Method | PSNR (dB) | SSIM | Thin retained (%) | Pair sep. (%) |
| --- | --- | --- | --- | --- |
| A · 1-channel NAFNet | 25.54 ± 0.01 | 0.7281 ± 0.0028 | 24.96 ± 2.72 | 25.65 ± 0.91 |
| A+B · Physical input | 26.53 ± 0.03 | **0.7605 ± 0.0008** | 28.81 ± 1.15 | 16.97 ± 2.45 |
| A+C · Causal acquisition | 26.25 ± 0.04 | 0.7419 ± 0.0015 | <u>36.19 ± 1.57</u> | **30.06 ± 3.38** |
| A+B+C | **26.61 ± 0.00** | <u>0.7516 ± 0.0003</u> | 34.10 ± 2.98 | 24.67 ± 1.25 |
| Ours-Unified · A+B+C+D | <u>26.56 ± 0.02</u> | 0.7477 ± 0.0003 | **37.16 ± 1.64** | <u>26.36 ± 3.59</u> |

### Duke (500 patches, 35 sources)

| Method | PSNR (dB) | SSIM | Thin retained (%) | Pair sep. (%) |
| --- | --- | --- | --- | --- |
| A · 1-channel NAFNet | 25.17 ± 0.00 | <u>0.6995 ± 0.0004</u> | 30.04 ± 0.16 | 24.37 ± 0.61 |
| A+B · Physical input | 25.24 ± 0.01 A+★★★ | **0.7011 ± 0.0005** A+★★★ | 30.64 ± 0.11 | 22.71 ± 0.39 |
| A+C · Causal acquisition | **26.09 ± 0.01** A+★★★ | 0.6955 ± 0.0002 A-★ | <u>46.16 ± 0.02</u> A+★★★ | **39.31 ± 0.33** A+★★★ |
| A+B+C | <u>26.08 ± 0.01</u> A+B+★★★ | 0.6951 ± 0.0006 A+B-★★★ | 45.00 ± 0.38 A+B+★★★ | 36.32 ± 0.29 A+B+★★★ A+C-★★★ |
| Ours-Unified · A+B+C+D | 26.03 ± 0.01 A+★★★ A+B+C-★★★ | 0.6929 ± 0.0006 A-★★★ A+B+C-★★★ | **47.81 ± 0.29** A+★★★ A+B+C+★★★ | <u>37.58 ± 0.30</u> A+★★★ A+B+C+★★★ |

### Lab (24 patches, 3 fields)

| Method | 2 px (% HQ) | Direction hit (%) | Unsupported / 1k | Max. obs. error |
| --- | --- | --- | --- | --- |
| A · 1-channel NAFNet | 24.66 ± 0.57 | 39.82 ± 1.95 | 7.37 ± 0.21 | <u>0.032959</u> |
| A+B · Physical input | 24.13 ± 0.17 | 40.17 ± 0.05 | <u>5.27 ± 0.04</u> | **0.000000** |
| A+C · Causal acquisition | <u>27.48 ± 0.52</u> | <u>41.83 ± 0.28</u> | 5.76 ± 0.26 | 0.081055 |
| A+B+C | 25.50 ± 0.20 | 38.75 ± 1.17 | **4.56 ± 0.10** | **0.000000** |
| Ours-Unified · A+B+C+D | **27.49 ± 0.33** | **42.91 ± 1.28** | 5.74 ± 0.14 | **0.000000** |

### Duke (500 patches, 35 sources)

| Method | 2 px (% HQ) | Direction hit (%) | Unsupported / 1k | Max. obs. error |
| --- | --- | --- | --- | --- |
| A · 1-channel NAFNet | 22.62 ± 0.08 | 41.75 ± 0.25 | 4.17 ± 0.04 | <u>0.047852</u> |
| A+B · Physical input | 22.76 ± 0.23 | 41.74 ± 0.02 | 4.03 ± 0.00 A+★★★ | **0.000000** |
| A+C · Causal acquisition | <u>32.17 ± 0.18</u> A+★★★ | <u>51.19 ± 0.10</u> A+★★★ | <u>3.47 ± 0.04</u> A+★★★ | 0.202148 |
| A+B+C | 31.47 ± 0.13 A+B+★★★ A+C-★★★ | 49.90 ± 0.08 A+B+★★★ A+C-★★★ | **3.38 ± 0.00** A+B+★★★ A+C+★★ | **0.000000** |
| Ours-Unified · A+B+C+D | **34.16 ± 0.10** A+★★★ A+B+C+★★★ | **53.99 ± 0.39** A+★★★ A+B+C+★★★ | 4.50 ± 0.07 A-★★★ A+B+C-★★★ | **0.000000** |

### Lab (24 patches, 3 fields)

| Method | Δ PSNR (dB) | Δ SSIM | Δ Thin retained (%) | Δ Pair sep. (%) | Δ 2 px (% HQ) | Δ Direction hit (%) | Δ Unsupported / 1k |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A · 1-channel NAFNet | — | — | — | — | — | — | — |
| A+B · Physical input | +0.983 | +0.0324 | +3.85 | -8.68 | -0.53 | +0.36 | -2.10 |
| A+C · Causal acquisition | -0.276 | -0.0187 | +7.39 | +13.09 | +3.35 | +1.65 | +0.49 |
| A+B+C | +0.363 | +0.0097 | -2.10 | -5.39 | -1.98 | -3.08 | -1.19 |
| Ours-Unified · A+B+C+D | -0.054 | -0.0038 | +3.06 | +1.69 | +1.99 | +4.16 | +1.17 |

### Duke (500 patches, 35 sources)

| Method | Δ PSNR (dB) | Δ SSIM | Δ Thin retained (%) | Δ Pair sep. (%) | Δ 2 px (% HQ) | Δ Direction hit (%) | Δ Unsupported / 1k |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A · 1-channel NAFNet | — | — | — | — | — | — | — |
| A+B · Physical input | +0.064 | +0.0016 | +0.60 | -1.66 | +0.14 | -0.01 | -0.14 |
| A+C · Causal acquisition | +0.857 | -0.0057 | +15.53 | +16.60 | +9.41 | +9.45 | -0.56 |
| A+B+C | -0.014 | -0.0003 | -1.17 | -2.99 | -0.70 | -1.28 | -0.09 |
| Ours-Unified · A+B+C+D | -0.050 | -0.0022 | +2.81 | +1.27 | +2.69 | +4.09 | +1.12 |
