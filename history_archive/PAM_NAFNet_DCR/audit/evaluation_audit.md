# 评估流程

审查日期：2026-11-04。证据为服务器代码与本轮逐文件核验；未启动训练，未读取最终500张或封存MAP。

旧评估为同84/同GT/LQ；target26是固定子集。每个IR-SDE检查点用777/888分别生成并保存原始float32 NPZ，先平均逐图指标，不能先平均预测。按裁片→来源→内容组平均，再等权组；还输出crop/source均值。

重要：旧metrics.py的PSNR/SSIM及missing MSE先clip预测到[0,1]，并非完全基于未截断raw预测。PSNR按逐图MSE取log，完美预测约定99；SSIM data_range=1，Gaussian sigma1.5，use_sample_covariance=False。Missing区域排除::8,::8。旧展示固定灰度[0,1]，误差[0,.2]，误差基于clip后的浮点预测，不基于PNG截图、不作逐图拉伸。

新B0必须保留两套明确命名指标：raw_*（原始输出、不clip）和legacy_clip_*（旧口径公平对比），同时输出越界比例。不能拿raw结果和旧clip表直接排序。保存原始浮点数组；PNG仅展示。B0不需要两随机反向采样。

linear由稀疏采样坐标插值，需在迁移评价器时逐图重放并核对旧数组/指标，不能替换成任意resize后沿用linear名。旧历史对比的独立CPU复核已归档，本轮审查了运行代码，没有重新生成这些模型的预测或编造B0指标。
