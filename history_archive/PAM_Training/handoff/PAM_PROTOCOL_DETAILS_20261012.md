# PAM项目：当前从这里继续

更新时间：2026-10-12T16:21:29.272541+08:00，新加坡时间。本文及CURRENT_STATE.json是快照，实时以run的JSON、日志及进程命令为准。

## 当前任务：已部署单轮20k锚点条件IR-SDE，禁止重复启动

- 服务器10.26.37.52，用户momi。凭据需交互提供，不写文件。
- 项目：`/data1/tw/xishu/PAM_Training`。
- 当前run：`runs/pam_vessel_v1/anchor_condition_irsde20k_seed23456_v1_20261012`。
- 当前冻结代码：`experiments/pam_anchor_condition_irsde20k_seed23456_v1_20261012/study.py`、`launch.py`、`self_check.py`。禁止修改。
- Python：`/data1/tw/xishu/.venv/bin/python`。
- 控制器PID 1242435，正式worker PID 1242470，均服务器后台独立执行。PID须连同命令核对，不能只按PID操作。
- GPU2单任务，GPU3已获用户授权且空闲备用，未安排GPU3任务。禁止触碰其他人的任务或GPU0/1。
- 固定seed23456，从原初始化独立训练20,000步；必要预检13次更新已通过，总新增上限20,013。禁止追加种子、长跑、搜索或重启旧run。
- 13次预检完整精确恢复：模型、优化器、调度器、采样器、Python/NumPy/TorchCPU/CUDA随机状态一致。初始模型SHA256 `ddc8b2a0ccb7617af944fe64441d05043752eb96ee9b293b1e9773193bdbd6b2`。
- 当前快照：`{"state": "training", "step": 400, "target_steps": 20000, "seed": 23456, "loss": 0.000991632929071784, "gradient_norm": 0.011337707750499249, "learning_rate": 3.9999967853297155e-05, "seconds_per_update": 0.30373735104665683, "batch_sequence_sha256": "245f9a3a835bf83914b6c55fdc731927a4e4767ad097d345304e04fcac23b5c3", "pid": 1242470, "gpu": 2, "updated_unix": 1791793272.905988}`。若step0/evaluating，表示两固定噪声的0步开发评估，不代表卡死，也不意味着已完成正式优化更新。
- 实测速率约0.342秒/更新，reverse约2.294秒/对。完整训练和四阶段评估暂估约2.33小时；估计18:35—19:00完成CPU复算，以实际为准。
- 当前protocol SHA256：`1200c2f9fe89bd7634de7b03f00a372d037eca841a84043a1d07dc8d75da01ca`。

先只读核查，不执行launch.py：

```bash
cd /data1/tw/xishu/PAM_Training
R=runs/pam_vessel_v1/anchor_condition_irsde20k_seed23456_v1_20261012
cat "$R/dispatch_receipt.json" "$R/launch_receipt.json" "$R/launch_status.json" "$R/preflight.json"
cat "$R/status.json" "$R/corrector_seed23456/status.json" 2>/dev/null
tail -n 8 "$R/worker.log"
ps -p 1242435,1242470 -o pid,ppid,etime,args
nvidia-smi -i 2,3 --query-gpu=index,memory.used,utilization.gpu --format=csv
```

训练顶层状态及评估子目录状态不同，评估0/5k/10k/20k的两个噪声时不要只凭步数判卡死。self_check阶段看self_check.log。失败文件或returncode非0时保留现场，不能仅加载模型权重重启；恢复必须核对所有优化和随机状态且不超预算。SSH失败不代表训练失败。

## 本轮完成后的固定决策

服务器一次性顺序：13更新预检→原初始化20k→0/5k/10k/20k各777/888开发84评估→CPU独立复算→停止。没有本地自动化、任务提醒或通知。不会自动开启第二种子或最终测试。

CPU输出 `server_review/independent_numeric_review.json`、`summaries.json`、`per_image.json`；独立核查8×84=672预测对、全2040训练和84验证条件、冻结输入代码、201训练采样记录、20k断点模型/优化器/调度器/RNG。复算不增加更新。`visual_review_pending`保留true，须直接检查两噪声各自固定9，统一灰度[0,1]、绝对误差[0,0.2]。检查严重伪桥接、广泛亮伪影、塌缩，并记录弱细支遗漏及密集区融合。CPU通过不能代替视觉。

主终点固定20k，不选中途最好。指标为逐图两噪声先平均→同来源裁片平均→同内容组来源平均→9组等权；不能先平均预测。

所有增量门槛必须同时满足：相对同一个seed23456固定10k锚点SSIM至少+0.01、missing MSE至少再下降5%、至少6/9组SSIM改善；绝对SSIM≥0.6508989461279863且missing MSE≤0.005803388129747776；两固定噪声各自固定9通过严重伪影门槛。当前锚点SSIM0.6402816711、missing MSE0.005789597137，因此有效SSIM门槛由绝对门槛主导，missing MSE门槛约0.005500117280，不能使用较弱锚点制造表面增益。

若未达门槛，停止细化路线，保留两种子全训练direct GT现有主线和失败证据；不继续长跑期待变好。若全部通过，只提出独立seed34567的锚点10k+细化20k配对确认，需另行授权，当前不部署。500最终测试及封存源MAP继续封存，只有用户明确授权且核对来源独立性后才可一次性测试。

## 条件、数据和解释边界

修正器训练2040对来自从未进入锚点训练的85来源/74组；锚点4728对/197来源/172组，开发84对/13来源/9组。保持原划分、原固定9，来源/内容组/解码GT哈希隔离。模型任务是256裁片模拟x8重建，GT[::8,::8]观测32×32并最近邻重复为LQ。禁止解码或评分500及封存源MAP，禁止重新挑样本。

本轮保持原ConditionalNAF 76,604,929参数、原GT目标及reverse-step L1、Lion/batch2/lr4e-5/700k余弦前缀/eta_min1e-7、T100 EM/max_sigma50/255/cosine/eps0.005，固定原初始化seed23456；唯一条件变化为mu=LQ换成固定10k锚点的原始float32输出。训练mu来自锚点unseen_conditions，验证mu来自其predictions_10000.npz，并冻结为当前valid_conditions。GT只作训练目标和评分，不进入mu。不增加模块、残差输出连接、投影、转置平均、增强、损失或系数搜索。

这是额外锚点模型、GT训练和计算的两阶段增量验证，非纯mu消融或相同算力比较。修正器2040训练与旧原IR6768训练不匹配，不能直接归因mu；同2040的原mu因果对照需另外授权，当前不增加40k对照。反复使用的84是开发验证，训练种子不是生物重复，不能据此统计泛化、完整论文复现或真实解剖恢复。

## 已完成的锚点复核及历史

旧seed12345来源隔离20k正式门槛失败，不能改报其10k。新seed23456锁定10k：SSIM0.6402816711，missing MSE0.005789597137，为线性0.9340665502倍（降低6.5933%）。数值和原固定9严重伪影门槛通过，9/9组SSIM高于线性；第5组missing MSE仍比线性高2.97%，弱細支遗漏和密集区融合明显。5k至10kSSIM下降约0.01177，不能将5k替换终点。

已完成422预测对第二次独立复算，差异≤3.95165e-9；原10k全部采样101记录点和2040缓存通过。复核为Codex直接看图，未冒称解剖专家审核。

- 锚点最终报告：`runs/pam_vessel_v1/anchor10k_confirm_seed23456_v1_20261012/codex_review_20261012/10k确认最终复核与20k分支.md`。
- 锚点最终复核：同目录`final_review_codex_20261012.json`和`independent_recomputation.json`、3页固定9对照。
- 当前启动复核：本run `independent_deployment_review.json`、`independent_startup_review.json`、`20k修正器启动与交接.md`。
- 原锚点详细交接保存为 `handoff/PAM_ANCHOR_HANDOFF_20261012.md`；旧状态保存为`handoff/ANCHOR_STATE_SNAPSHOT_20261012.json`。这些是历史，不可按它们重启。
- 其他历史证据和论文位置沿用上述旧详细交接索引；`handoff/reports/累计工作总结与研究主线.md`仅作历史，当前权威状态以本入口和实时run为准。
