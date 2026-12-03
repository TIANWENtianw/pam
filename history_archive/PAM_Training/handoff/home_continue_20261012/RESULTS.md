最新最终复核（2026-10-12T23:07:02.613516+08:00，香港时间）：直接GT调度对照已完成，SSIM0.645405503、missing MSE0.00586187201，相对匹配旧基线退步，1/9组SSIM改善，固定9已归档，停止追加。新增报告：/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/direct_gt_cosine20k_seed12345_v1_20261012/final_review/20k调度对照最终复核与下一步.md。当前无活跃训练。

最新任务（2026-10-12T20:52:29.240407+08:00，香港时间）：直接GT调度单因素20k已启动，GPU2，run runs/pam_vessel_v1/direct_gt_cosine20k_seed12345_v1_20261012。数值尚未出结果，不能据旧IR-SDE失败表判断新任务。接续以handoff/PAM_CONTINUE_HERE.md为准。

最新最终复核（2026-10-12T20:02:13.566823+08:00，香港时间）：672预测对与201批次记录独立复算一致，两噪声固定9已看完。数值失败，阶段关闭，未追加训练。最终报告：/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/anchor_condition_irsde20k_seed23456_v1_20261012/final_review/20k细化最终复核与主线收敛.md。

# PAM关键实验结果表
更新时间：2026-10-12T18:17:54.376252+08:00，新加坡时间。

当前：complete_waiting_cpu_and_visual_review，20000/20,000步；控制器：complete_waiting_two_noise_fixed9_review。CPU终点复算：已产出。两噪声固定9：已完成直接视觉复核，数值失败，阶段关闭。

| 实验 | 种子 | 训练对数 | 步数 | 终点属性 | SSIM | missing MSE | MSE/线性 | 状态 |
|---|---:|---:|---:|---|---:|---:|---:|---|
| 线性插值 | — | 0 | 0 | 固定基线 | 0.572307 | 0.006198271 | 1.0000 | 固定开发基线 |
| 原IR-SDE，全训练 | 12345 | 6768 | 20000 | 主终点 | 0.557635 | 0.008456292 | 1.3643 | 低于线性 |
| 原IR-SDE，严格质控子集 | 12345 | 1223 | 20000 | 主终点 | 0.547383 | 0.008841807 | 1.4265 | 质控B臂门槛未通过 |
| 同骨干直接GT，全训练 | 12345 | 6768 | 20000 | 主终点 | 0.650899 | 0.005803388 | 0.9363 | 数值及固定9通过 |
| 原IR-SDE，全训练 | 23456 | 6768 | 20000 | 主终点 | 0.545824 | 0.008558597 | 1.3808 | 机制对照，低于线性 |
| 同骨干直接GT，全训练 | 23456 | 6768 | 20000 | 主终点 | 0.647715 | 0.005714935 | 0.9220 | 数值及固定9通过 |
| 来源隔离直接GT锚点 | 12345 | 4728 | 10000 | 诊断点 | 0.651292 | 0.005719981 | 0.9228 | 仅曲线诊断，不替换20k |
| 来源隔离直接GT锚点 | 12345 | 4728 | 20000 | 主终点 | 0.645672 | 0.005916893 | 0.9546 | 20k数值门槛未通过 |
| 来源隔离直接GT锚点 | 23456 | 4728 | 5000 | 诊断点 | 0.652052 | 0.005558348 | 0.8968 | 仅曲线诊断，不替换10k |
| 来源隔离直接GT锚点 | 23456 | 4728 | 10000 | 主终点 | 0.640282 | 0.005789597 | 0.9341 | 10k数值及固定9通过 |
| 锚点条件IR-SDE修正器 | 23456 | 2040 | 5000 | 诊断点 | 0.526973 | 0.008964903 | 1.4464 | 阶段诊断，不判最终门槛 |
| 锚点条件IR-SDE修正器 | 23456 | 2040 | 10000 | 诊断点 | 0.551439 | 0.009011160 | 1.4538 | 阶段诊断，不判最终门槛 |
| 锚点条件IR-SDE修正器 | 23456 | 2040 | 20000 | 主终点 | 0.550583 | 0.008639207 | 1.3938 | 数值未通过，固定9已归档，停止细化 |

指标按裁片在来源内平均、来源在内容组内平均、内容组等权。IR-SDE先平均逐图777/888指标，不能先平均预测。missing MSE排除x8测量网格，不是分割或拓扑误差。

主线结论：两种子全训练直接GT是已有可靠基线。来源隔离23456固定10k锚点通过工程门槛，但细支/交叉/密集区风险仍在；当前修正器只用2040训练，与旧6768原IR数据及额外锚点计算不匹配，不能作纯mu或相同算力因果比较。

20k修正器必须同时满足：相对同一锚点SSIM至少+0.01、missing MSE至少再下降5%、至少6/9组SSIM改善，且SSIM≥0.6508989461279863及missing MSE≤0.005803388129747776，并通过两噪声各自固定9。有效missing MSE上限约0.005500117280。中途结果不替换固定20k。

结果源文件：
- 线性插值 seedNone 0步：`runs/pam_vessel_v1/direct_gt_match_v1_20261011/decision.json`
- 原IR-SDE，全训练 seed12345 20000步：`runs/pam_vessel_v1/source_clean_match_v1_20261011/decision_seed12345.json`
- 原IR-SDE，严格质控子集 seed12345 20000步：`runs/pam_vessel_v1/source_clean_match_v1_20261011/decision_seed12345.json`
- 同骨干直接GT，全训练 seed12345 20000步：`runs/pam_vessel_v1/direct_gt_match_v1_20261011/decision.json`
- 原IR-SDE，全训练 seed23456 20000步：`runs/pam_vessel_v1/mechanism_confirm_seed23456_v1_20261011/decision.json`
- 同骨干直接GT，全训练 seed23456 20000步：`runs/pam_vessel_v1/mechanism_confirm_seed23456_v1_20261011/decision.json`
- 来源隔离直接GT锚点 seed12345 10000步：`runs/pam_vessel_v1/heldout_anchor_v1_20261011/anchor_seed12345/eval_10000.json`
- 来源隔离直接GT锚点 seed12345 20000步：`runs/pam_vessel_v1/heldout_anchor_v1_20261011/anchor_seed12345/eval_20000.json`
- 来源隔离直接GT锚点 seed23456 5000步：`runs/pam_vessel_v1/anchor10k_confirm_seed23456_v1_20261012/anchor_seed23456/eval_5000.json`
- 来源隔离直接GT锚点 seed23456 10000步：`runs/pam_vessel_v1/anchor10k_confirm_seed23456_v1_20261012/anchor_seed23456/eval_10000.json`
- 锚点条件IR-SDE修正器 seed23456 5000步：`runs/pam_vessel_v1/anchor_condition_irsde20k_seed23456_v1_20261012/corrector_seed23456/eval_5000_777.json`
- 锚点条件IR-SDE修正器 seed23456 10000步：`runs/pam_vessel_v1/anchor_condition_irsde20k_seed23456_v1_20261012/corrector_seed23456/eval_10000_777.json`
- 锚点条件IR-SDE修正器 seed23456 20000步：`runs/pam_vessel_v1/anchor_condition_irsde20k_seed23456_v1_20261012/corrector_seed23456/eval_20000_777.json`
