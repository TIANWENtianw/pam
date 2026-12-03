# 4×4 IR-SDE 评价协议审计

两次 4×4 B0 复用的评价和掩膜代码逐字节一致。任务书表中八项基线按显示精度逐项复核一致。

| 指标 | 8×8 777 | 8×8 888 | 4×4 777 | 4×4 888 |
|---|---:|---:|---:|---:|
| Raw PSNR (dB) | 24.106 | 24.096 | 30.023 | 29.992 |
| Raw SSIM | 0.65486 | 0.65461 | 0.87154 | 0.87081 |
| 4×4 未观测域 MSE | 0.005439 | 0.005468 | 0.001501 | 0.001511 |
| 未观测弱带 MAE | 0.09979 | 0.09999 | 0.04361 | 0.04391 |
| 8×8 缺失域 MSE | 0.005492 | 0.005521 | 0.001430 | 0.001439 |
| 固定剖面 MAE | 0.04196 | 0.04238 | 0.01859 | 0.01892 |
| 单峰有效率 | 79.66% | 79.63% | 91.92% | 89.20% |
| 双峰解析率 | 23.21% | 21.98% | 70.37% | 69.14% |

## 评价口径

模型间主域为同一个 M4 补集，每 Patch 61,440 像素。M4 在 phase=(0,0) 有 4,096 个观测位置。上一轮把相同布尔域写作 A/C，此处用 `4×4 未观测域`。原 8×8 缺失域仅作历史补充。
固定域 SHA-256（uint8 C-order）`8db00e5c41d8338dfb92d35842a66375cc922e062ae9ca0fdccd5621bc757d2c`。
原始预测保留 float32 未裁剪数值，离线评价用 float64、data_range=1。未观测弱带为原灰度 63≤GT<130；固定 81 ROI、223 单峰和 155 双峰；所有 378 行保留状态。Patch→来源→9 个内容组等权，线→ROI→组等权。几何使用共同有效行并列出总数。困难 21 Patch 沿用历史 8×8 Seed777 的冻结排序。
现有 B0 CSV 已覆盖域 MSE、弱带和结构项。新增域 MAE 与 GT<63 背景诊断需要对两模型统一扩展，B0 历史归档没有 Raw 数组。建议对已核验 B0 权重做只读重放并逐行核验旧指标，再从同一 Raw 数组计算新增项。GT<63 掩膜仅在离线评分使用，建议将预测 ≥130/255 预注册为高响应阈值，并保留原暗区诊断。
冻结评价入口中模型调用为 B0 FP16 单次 forward。建议仅改预测入口，IR-SDE 以 LQ4 为均值和条件，使用固定反向链生成 Raw 结果。ROI、掩膜、峰谷判据和分组实现原样复用。IR-SDE 推理接口只接收 LQ4、样本 ID 和固定噪声种子。固定推理 draw 777 作主表，draw 888 报告随机性敏感性，每个 Patch 的种子按历史固定名称派生规则生成。两次 draw 分别算分，推理结果保留为独立数组。

## 固定实现与输入摘要

- `/data1/tw/xishu/PAM_Training/experiments/P0_4x4_NAFNetB0_seed777_20261109_001647/scripts/eval_dev.py`  `acd1cbf0deba36f29a54d859fbf873fa99b313d289efcef3b9a64108a2ce6491`
- `/data1/tw/xishu/PAM_Training/experiments/P0_4x4_NAFNetB0_seed777_20261109_001647/scripts/domains.py`  `7131587ad2d0d4677851816a9bad73da1191492da25877447c43633ecacc7221`
- `/data1/tw/xishu/PAM_Training/experiments/P0_4x4_NAFNetB0_seed777_20261109_001647/scripts/summarize.py`  `f5dadcc9c2ca27ac71c29667070fc3a89d93e3d1ff5d9b22691447d2586943e8`
- `/data1/tw/xishu/PAM_NAFNet_DCR/metrics/image_metrics.py`  `71973b62608ed61579c9b4b9c90d483b25fb58fe452cc5676ddee89284c53180`
- `/data1/tw/xishu/PAM_NAFNet_DCR/vessel_evaluation/gt_annotations.json`  `9b6ec75dbcdf75f5568a45ddd29e883b7fec6a6ef70cfe09f942172b37b70011`
- `/data1/tw/xishu/PAM_NAFNet_DCR/experiments/e1_residual_feasibility_20261105/structure_metrics.py`  `9ea2d723d8895e0d419bf1037e560bae6f92ee098093cffc906be4d11e89d5ea`

- 冻结 Dev84 清单 `/data1/tw/xishu/PAM_Training/handoff/reports/S4_sampling_comparison/generated_stride4_phase00/dev84.csv`。
- 数值对照来源 `/data1/tw/xishu/PAM_Training/experiments/P0_4x4_NAFNetB0_seed888_20261109_031209/metrics_summary.json`。
