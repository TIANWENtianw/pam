# x8 后续实验：先定位瓶颈，再确定方法改进

日期：2026-09-23。当前数据为双轴步长 8，保留像素比例 1/64=1.5625%。

## 已有证据

同一 450 张验证集：600k SSS-PAM PSNR 21.0443 dB、SSIM 0.5159；线性插值 PSNR 21.9700 dB、SSIM 0.5568。插值使用 LQ 的 `[::8, ::8]` 采样网格，SciPy `map_coordinates(order=1, mode='nearest')`；没有从 GT 构造输入。

2026-09-23 另对已经导出的 5 张 PNG 做了输出端测量投影：仅将 `[::8, ::8]` 恢复为 LQ 的已知值。这 5 张的 LQ 测量值与 GT 对应像素完全一致。

| 样本 | 模型 PNG SSIM | 补回测量值后的 SSIM | 线性插值 SSIM |
|---|---:|---:|---:|
| p10 | 0.320874 | 0.322344 | 0.403055 |
| p25 | 0.339529 | 0.339798 | 0.403278 |
| p50 | 0.426250 | 0.426295 | 0.483917 |
| p75 | 0.607496 | 0.607625 | 0.600237 |
| p90 | 0.749449 | 0.749709 | 0.757447 |

这些样本按已有表现选取，不能代表全验证集。PNG 量化导致指标与原始浮点预测略有差异。结果只说明输出端投影对这 5 个样本收益很小，不能据此排除训练期或扩散中间过程约束的价值。当前测量投影假定无新增噪声的模拟采样，不直接适用于含额外测量噪声的情形。

## 实验顺序与决策

1. **E0：32 张训练图的小样本拟合。** 线性插值输入，Residual U-Net 输出修正量，MSE 监督。检查训练误差能否明显低于插值，输出是否确实恢复结构。此阶段在相同训练子集上评估，数值不能作为验证成绩。
2. **E1：全训练集、完整 450 张验证集。** 使用相同数据、采样网格和指标，先跑 20k 步，每 2k 步完整验证。20k 是诊断预算，不是假定充分收敛；结合训练/验证曲线决定是否继续。模型比较需另行报告参数量、训练成本与推理时间。
3. 若 E0 无法拟合，先核查优化、网络容量、配对和尺度，不能直接判定数据没有可学习性。若 E0 明显改善而 E1 无改善，优先检查划分与分布差异。若 E1 超过插值，进一步定位 SSS-PAM 的条件表示、监督目标和恢复过程。
4. **E2：输入表示消融。** 固定 SDE 骨干、预算和验证协议，对比当前最近邻块状 LQ 条件与线性插值条件。涉及条件均值变化时必须同步修改训练与推理，不能直接给旧权重换输入就当成公平比较。
5. **E3：训练目标消融。** 在验证实现后比较原目标与额外图像重建监督；SSIM 权重仅用训练/验证选择。图像监督应作用在清晰图估计上，不把任意噪声中间态直接当清晰图。该阶段一次只改变一个主要因素。
6. 在有效基础上研究采样信息如何调节恢复。固定约束、直接拼接 mask 都应作为对照。复杂/简单结构均保留，整体和分层结果同时报告；亮度不能直接替代血管直径标签。

## 运行

脚本是独立的单 GPU 诊断实验，依赖当前服务器已有 torch、numpy、Pillow、SciPy、scikit-image。输出目录必须不存在，以防覆盖。脚本不读取 test。

在服务器 `/data1/tw/xishu/PAM_Training` 下执行。当前四卡任务结束后再启动正式 GPU 实验。

```bash
cd /data1/tw/xishu/PAM_Training
CUDA_VISIBLE_DEVICES=0 /data1/tw/xishu/.venv/bin/python -u experiments/pilot_x8/train_residual_baseline.py \
  --data-root data/duke_ssspam_map_v1 \
  --output runs/pilot_residual_x8_overfit32_s12345 \
  --mode overfit --steps 2000 --eval-every 500 --batch-size 8
```

确认小样本确实可拟合后，启动完整训练：

```bash
CUDA_VISIBLE_DEVICES=0 /data1/tw/xishu/.venv/bin/python -u experiments/pilot_x8/train_residual_baseline.py \
  --data-root data/duke_ssspam_map_v1 \
  --output runs/pilot_residual_x8_train_s12345 \
  --mode train --steps 20000 --eval-every 2000 --batch-size 8
```

输出包含实际样本清单、配置、逐图验证指标、指标汇总和 `latest.pt`。只有 SSIM 超过起始插值且刷新纪录时，才生成/更新 `best_above_linear.pt`。当前脚本不实现断点续训；改变设置需使用新目录。

模型使用两次下采样的小型 U-Net，无归一化层、无数据增强，最后卷积零初始化。初始输出严格等于线性插值。训练只用 MSE，评估才裁剪到 [0,1]。这是检验可学习性的基础对照，MSE 优化不保证 SSIM 同步提高。

复现上面的五图检查：

```bash
/data1/tw/xishu/.venv/bin/python experiments/pilot_x8/projection_audit.py \
  --exports runs/pam_ssspam_duke_x8_700k_ddp/fullval_step600000_exports \
  --output /tmp/pam_x8_projection_audit.json
```

## 已完成的验证与尚未完成的工作

在服务器真实环境与真实训练数据上完成 CPU 冒烟检查：随机固定 2 张训练图、width=4、batch=1、2 步训练；初始网络输出与插值指标完全一致，反向传播和完整评估成功，保存检查点可重新读取，所有权重有限。此检查不代表正式 width=32 网络已训练或效果已验证。GPU 正式实验尚未启动。

Duke 数据源合理，但尚需用原始处理脚本核实完整划分、归一化及其与原文的对应关系。原始图像来源组不重叠不等于已确认动物级独立。实验室唯一 MEMS 图像保留作外部案例，在模型和参数冻结后再评估。

## 与论文创新的关系

插值残差网络、mask 输入、固定数据一致性、图像损失都是对照或已有方法，不能直接冠以新方法。

- IE-PAM 已使用测量 mask 和观测像素保留：https://pmc.ncbi.nlm.nih.gov/articles/PMC12365337/
- PDM 已结合噪声任务与图像损失：https://pubmed.ncbi.nlm.nih.gov/39538591/
- MeU-net 已研究血管注意力与血管专用损失：https://pmc.ncbi.nlm.nih.gov/articles/PMC11787619/

潜在研究问题是具体约束机制在什么采样条件下减少漏检、断裂与伪连接。需要固定约束、普通 mask 输入等消融，以及可靠的结构评估来支持。尚未建立方法创新或性能改善结论。
