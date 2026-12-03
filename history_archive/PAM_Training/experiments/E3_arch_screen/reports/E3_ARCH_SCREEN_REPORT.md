# E3-A PAM 骨干网络对照

状态为 **SEED777_COMPLETE**。共完成 3/3 路固定终点评价。

Seed 777，四卡 NCCL DDP，冻结 Train 6768 与 Dev84，原始 LQ8，phase00，无在线 D4。用户批准统一有效全局 Batch 4。直接监督使用 Raw L1。三个架构从头训练，预定 12000 次成功更新。

|骨干|成功更新|状态|Raw PSNR|Raw SSIM|Missing MSE|Observed MSE|全线 Profile MAE|弱带 Missing MAE|
|---|---:|---|---:|---:|---:|---:|---:|---:|
|NAFNet-B0|12000|COMPLETE|24.10646|0.6548614|0.005491955|1.199215e-06|0.04196153|0.1005474|
|Restormer-Small|12000|COMPLETE|23.92012|0.6515153|0.005808722|6.700067e-06|0.04259335|0.1024998|
|MambaIRv2-S|12000|COMPLETE|23.77841|0.6378257|0.005871768|1.451483e-05|0.0441235|0.1087587|

已完成组中，最低 Missing MSE 为 NAFNet-B0，最低全线 Profile MAE 为 NAFNet-B0。 弱候选带最低 Missing MAE 为 NAFNet-B0。
峰位、宽度与双峰资格分别报告。组间比较使用 Patch→来源→内容组的等权均值。剖面按线→ROI→内容组聚合，失败资格保留。
三项误差同向领先的候选为 NAFNet-B0。请结合暗区、双峰和 9 组方向决定 Seed 888 复核。

暗区错误亮响应与局部超调为数字伪结构代理。解剖伪结构判断为 N/A，等待人工核验。弱带沿用原始灰度 [63,130)，仅统计未采样像素。最优与最差样本按 Missing MSE 排序，最差四分位包含 21 个 Patch。

单图延时使用同一张 Dev84 输入和相同 GPU 与 FP16 autocast。MACs 使用统一 PyTorch 计数器，融合 Selective Scan 的内部递推不计入覆盖范围。具体显存、速度和文件大小见 model_complexity.csv。

Seed 777 固定终点评价完成后交研究者审查。Seed 888 复核仍待选择候选。
