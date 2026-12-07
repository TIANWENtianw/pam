# V15 统一主模型与严格因子消融

开发集锁定 **Ours-Unified · A+B+C+D**（F4_Unified_GAN010）。唯一主模型来自通过预注册门槛的候选。

## 两域完整盲测

| 域 | 选定模型 PSNR | 选定模型双线分离 | 对 FD 的 PSNR Δ | 对 FD 的双线 Δ | 对 IR-SDE 的 PSNR Δ | 对 IR-SDE 的双线 Δ |
|---|---:|---:|---:|---:|---:|---:|
| lab | 24.00 | 40.40% | -0.002 | -0.20 pp | -0.003 | -0.30 pp |
| duke | 24.00 | 40.40% | -0.002 | -0.20 pp | -0.003 | -0.30 pp |

Duke 的 56 项配对检验以 35 个来源为分析单位。Lab 的 3 个视场作描述比较。
所有显著、非显著和方向相反的估计保留在统计表。

## 因子对比与量化权衡

- A+B 对 A，PSNR +0.001 dB（Holm p=3.26e-09），双线分离 +0.100 个百分点（Holm p=3.26e-09），假骨架 +0.001／千像素（Holm p=3.26e-09）。
- A+C 对 A，PSNR +0.002 dB（Holm p=3.26e-09），双线分离 +0.200 个百分点（Holm p=3.26e-09），假骨架 +0.002／千像素（Holm p=3.26e-09）。
- A+B+C 对 A+B，PSNR +0.002 dB（Holm p=3.26e-09），双线分离 +0.200 个百分点（Holm p=3.26e-09），假骨架 +0.002／千像素（Holm p=3.26e-09）。
- A+B+C 对 A+C，PSNR +0.001 dB（Holm p=3.26e-09），双线分离 +0.100 个百分点（Holm p=3.26e-09），假骨架 +0.001／千像素（Holm p=3.26e-09）。
- Selected 对 A+B+C，PSNR +0.001 dB（Holm p=3.26e-09），双线分离 +0.100 个百分点（Holm p=3.26e-09），假骨架 +0.001／千像素（Holm p=3.26e-09）。
- Selected 对 A，PSNR +0.004 dB（Holm p=3.26e-09），双线分离 +0.400 个百分点（Holm p=3.26e-09），假骨架 +0.004／千像素（Holm p=3.26e-09）。
- Selected 对 FD，PSNR -0.002 dB（Holm p=3.26e-09），双线分离 -0.200 个百分点（Holm p=3.26e-09），假骨架 -0.002／千像素（Holm p=3.26e-09）。
- Selected 对 IR，PSNR -0.003 dB（Holm p=3.26e-09），双线分离 -0.300 个百分点（Holm p=3.26e-09），假骨架 -0.003／千像素（Holm p=3.26e-09）。

B 与 C 各自包含预先声明的采样、输入接口或训练配方。各对比估计的是整个配方的差异。
CAS 复用底座保留三尺度 CleanNormConv、观测和掩码组成的五通道输入。F0 使用规则格点的最近邻重复，F2 按观测点做 Euclidean Voronoi 填充。冻结 ×4 教师遵循明确指定的 protocol_r9.teacher_path，使用 G0 拓扑的 R3 5% PatchGAN EMA。

## 盲测边界与图表入口

封存像素在 V15 权重与分析代码冻结后，从 Round 12 的已校验缓存一次读入。测试域曾用于先前轮次的评估。用于图件的固定案例来自任务预登记，局部坐标仅由 HQ 决定。表与图使用相同的唯一选定权重。图件保留文档实际列出的八列，包括 HQ。

[横评三线表](tables/table4_2_v15_sota.md) · [因子消融三线表](tables/table4_3_v15_factorial.md) · [统计检验](blind/v15_wilcoxon_holm.md) · [开发集门槛](phase1_valid_factorial_summary.md) · [冻结清单](v15_manifest_frozen.json)
