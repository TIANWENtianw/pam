# P0-R 结构辅助损失审计与路线决策

**路线 C，NO-GO。** 保留基础 L1 的加法目标通过数学核验。Q1 对极弱细脊的增权不足、复杂结构的配对证据不足，且权重及归档梯度代数均显示集中风险。当前没有推荐进入训练的候选。通过这些前置门后，优先考虑在 B0 做严格单变量试验。

## 冻结证据

服务器原件与本机四份已下载报告的 SHA-256 一致。历史 S1 弱带 MAE 降 0.275%，未观测 MSE/MAE 与固定剖面 MAE 上升。历史 Dev84 未观测低信号占 90.85%，其误差增量抵消弱带和亮候选收益。上一轮 S2 的 246/246 来源组暗区外低信号降权；Hessian 校准尺度 1.774 px 时，140/147 组弱带分叉响应下降。S3 诊断正增权质量仅为 S2 的 42.48%。这些为归档统计，本轮没有读 Dev84 图像、预测或重评。

Train 核验 6,768 张、246 来源组。64 拟合、32 梯度探针、150 独立结构来源组划分沿用原档。检查 source_id 和原始/解码 GT 哈希，三集合无跨组重复。证据见 `source_asset_inventory.csv` 与 `train_source_group_index.csv`。

## 十项核查

1. **S1/S2 公式。** 与历史实际代码一致。S1 用 sum(w|e|)/sum(w)，再以 1+α 归一联合项。S2 仅做过 CPU 候选核验，在非暗区对 h=w−1 重新定中心，再以 α/[(1+α)mean(w)] 缩放。证据等级高。[损失变量审计](/data1/tw/xishu/PAM_Training/handoff/reports/P0_R_structure_aux_cpu_route_decision_20261111/loss_math_and_variable_audit.md)
2. **Q1 是否保持原项。** L=L0+λ·Σq|e|/(Σq+ε)，各像素相对系数 1+λNq/(Σq+ε)≥1。空候选辅助项为零，λ=0 恢复基线。参数更新仍受梯度夹角和共享表示影响。公式确定，优化结果未知。[损失变量审计](/data1/tw/xishu/PAM_Training/handoff/reports/P0_R_structure_aux_cpu_route_decision_20261111/loss_math_and_variable_audit.md)
3. **覆盖、质量、N_eff。** Q0 常数是数学对照，支持和 N_eff 均为全部有效像素。Q1 全 Train mean=0.04086、P05/P50=0、P95=0.28225、P99=0.37825、max=0.47762，非零 22.96%。暗区外低信号共 2.021 亿像素，16.12% 非零，N_eff=2,032 万（10.06%），占总 q 质量 16.98%。在 246 组中，非零占比 P05/P50/P95 为 8.95%/15.66%/25.57%，质量份额为 6.13%/17.75%/51.71%。暗区占 Train 29.34%，仅获 Q1 总质量 0.0211%。Train 数值证据高。[区域统计](/data1/tw/xishu/PAM_Training/handoff/reports/P0_R_structure_aux_cpu_route_decision_20261111/candidate_q_region_stats.csv) · [来源统计](/data1/tw/xishu/PAM_Training/handoff/reports/P0_R_structure_aux_cpu_route_decision_20261111/candidate_q_source_stats.csv)
4. **极弱细脊。** 2–14、15–62 和 63–129 三个代理带的 Q1 非零覆盖为 5.78%、53.62%、69.18%。对应的来源组中位 4.88%、50.28%、72.63%。2–14 中有 62.79% 与高置信暗区重叠。Q1 不硬清零整个暗区，仍有约 32.4 万个重叠候选像素获得少量支持。这里“未获增权”只影响辅助项，原 L1 仍参与。统计确定，解剖真实性未知。[弱结构覆盖](/data1/tw/xishu/PAM_Training/handoff/reports/P0_R_structure_aux_cpu_route_decision_20261111/weak_structure_coverage.csv)
5. **复杂结构。** 匹配同 Patch 的灰度与两项原对比后，弱带线状比团块的 q 均值高 0.00506，125/141 组正向。2–14 差约 −0.000003。弱带分叉 88/147 组下降，交叉 11/51 组下降且 33 组持平。Hessian 历史分叉下降为 140/147，但门响应与 q 量纲不同。等 Patch 质量后的方向见配对表，仍没有等梯度预算的性能证据。弱带有 521 条双峰候选，锚峰、GT 较弱峰、谷位分别只有 57/25/55 组（85/26/92 个位置）获得匹配。较弱峰支持尤不足。结果为数值代理，置信度为描述性。[拓扑匹配](/data1/tw/xishu/PAM_Training/handoff/reports/P0_R_structure_aux_cpu_route_decision_20261111/topology_matched_audit.csv)
6. **α 与 λ。** 原 α=0.753101123551 可复算。用 32 个归档探针的原 L1/原 w 加权梯度范数和夹角，可代数估计同状态下 Q1 的量级，范数比中位 5.98、最大 22.18。没有新梯度实测，不能确定 λ 或把 α 移用到 Q1、B0、Q2/Q3。代数证据可核查，泛化未知。[梯度预算](/data1/tw/xishu/PAM_Training/handoff/reports/P0_R_structure_aux_cpu_route_decision_20261111/gradient_budget_review.md)
7. **作用空间。** IR-SDE 的 e_t=mθ−m_* 是真实的一步反向均值残差。B0 的 e=pred.float()−GT 是归一化干净图像残差。两者都可写 L1 加非负辅助项，但梯度量级须分别核验。[代码路径](/data1/tw/xishu/PAM_Training/handoff/reports/P0_R_structure_aux_cpu_route_decision_20261111/source_asset_inventory.csv)
8. **候选判定。** Q1 Patch 的 N_eff 最小 207.8、中位 11,050.7，峰值像素的 Nq_max/Σq 可达 830.31。前 5% Patch 占总 q 质量 8.51%，前 5% 来源组占 19.73%（Q0 因组尺寸差异已占 17.38%）。主要问题是局部权重集中与极弱支持不足，不能据此锁定短预算训练。Q2 不造新阈值和公式，Q3 暂缓。判定为 NO-GO。[预算数据](/data1/tw/xishu/PAM_Training/handoff/reports/P0_R_structure_aux_cpu_route_decision_20261111/q1_patch_budget.csv)
9. **骨干优先级。** 同冻结评价、同物理 RTX 3090，B0 两个独立种子都优于 IR100k，历史单 Patch 模型耗时约 **0.057 s 对 4.535 s**，约 80 倍差距。B0 条件性优先，当前路线仍为停止。原正式训练规模不同，不将历史墙钟视为等步或等成本。证据来自运行收据。[路线矩阵](/data1/tw/xishu/PAM_Training/handoff/reports/P0_R_structure_aux_cpu_route_decision_20261111/route_decision_matrix.csv)
10. **下一次最小对照。** 仅在独立覆盖和梯度门通过后，匹配 A0/A1 的 B0 权重或固定初始化、训练顺序、优化器、LR、有效 Batch、成功更新数、评价版本。唯一差异为一个已通过的辅助项。Dev84 用原未观测、弱带、峰谷、FWHM、双峰、背景及过冲口径。弱带收益伴随系统性未观测/背景退化则停止。原四卡吞吐下，5k 步/臂的示例预算约 29–32 分钟墙钟，新增项开销和单卡资源待测。[未来蓝图](/data1/tw/xishu/PAM_Training/handoff/reports/P0_R_structure_aux_cpu_route_decision_20261111/minimal_next_experiment.md)

## 归档骨干比较

| 4×4 同协议 | 未观测 MSE | 未观测 MAE | 弱带 MAE | 固定剖面 MAE |
|---|---:|---:|---:|---:|
| B0 Seed777 | 0.00150097 | 0.01925463 | 0.04361464 | 0.01859204 |
| B0 Seed888 | 0.00151109 | 0.01931094 | 0.04391024 | 0.01891915 |
| IR-SDE 12k draw777 | 0.00250635 | 0.02729776 | 0.05713814 | 0.02606620 |
| IR-SDE 50k draw777 | 0.00226942 | 0.02566362 | 0.05511860 | 0.02389646 |
| IR-SDE 100k draw777 | 0.00216216 | 0.02480746 | 0.05271901 | 0.02359582 |

IR-SDE 只有一组独立训练，draw888 是同权重的采样变化。4×4 配对来自 GT 合成稀疏采样，数值代理与历史性能均限当前设置。没有训练、推理、GPU 或可视化产物。
