# 结构监督的适用边界（2026-11-03）

clDice面向管状结构分割，使用分割掩膜与骨架的交叠；其拓扑论证对应二值分割条件。当前数据只有配对灰度GT，没有经过人工/专家审核的完整血管分割或骨架，因此不能直接把自动阈值和骨架分数称为血管真值。本阶段先建立固定灰度横截面与局部正亮度残差诊断。参见[clDice原始CVPR论文](https://openaccess.thecvf.com/content/CVPR2021/html/Shit_clDice_-_A_Novel_Topology-Preserving_Loss_Function_for_Tubular_Structure_CVPR_2021_paper.html)。

已有光声微血管分割工作采用SSIM和soft-clDice等约束，但其拓扑项针对合成血管标签域的分割循环，不等同于当前无完整分割标签的PAM灰度欠采样恢复。不能因同为血管任务，就把分割方法的保证直接迁移到当前模型。参见[Unsupervised Segmentation of 3D Microvascular Photoacoustic Images Using Deep Generative Learning](https://advanced.onlinelibrary.wiley.com/doi/10.1002/advs.202402195)。

本项目的profile约束原型仍是局部灰度/对比度误差的组合；差分、局部对比度和结构监督都有既有研究，不宣称发明了新的拓扑损失。待检验的项目内差异是：由核验过的GT局部结构定义目标、区分亮线/暗缝/低强度参考、将其用于首次HQ估计的配对机制，而非只在100步链的尾部增强频率。该差异目前没有新的训练效果证据。
