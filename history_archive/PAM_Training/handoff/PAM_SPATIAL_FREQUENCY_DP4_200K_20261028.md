> CANCELLED BY USER 2026-10-29: original200k stopped; latest full checkpoint23000. Read handoff/PAM_VESSEL_FIDELITY_20261029.md. Do not restart.

# PAM四卡单模型200k接续

用户2026-10-28明确选择四卡联合一个模型200k，先预检加速。GPU0/1/2/3联合同步平均梯度，非四个独立模型。全局新增200000更新，预检13，全局上限200013；各rank执行同一更新，不把复制更新算成四路不同模型。

run:/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/spatial_frequency_dp4_200k_v1_20261028
code:/data1/tw/xishu/PAM_Training/experiments/pam_spatial_frequency_dp4_200k_v1_20261028
source:/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/endpoint_frequency_match2k_v1_20261027/endpoint4/checkpoint_2000.pt
source cumulative702000，正式结束累计902000。模型/Lion来自已复核FFL2k固定终点。原reverse-step L1+0.025911004188529402×实际自由终点像素L1+0.14801230851354563×局部复数FFL。仍是原100步EM，末端4步截断梯度，HQ不作为推理条件。FP32，不新增模块/投影/TTA/参数平均；全局batch4，每卡1。新200k余弦lr4e-6到1e-7。

先13次全状态精确恢复预检，通过后从源完整状态重新加载正式训练；不得重复启动、修改冻结protocol/inputs/code、另加预算。四rank模型/优化器/调度/采样摘要必须一致；保存每rank独立随机状态。NCCL16MiB桶平均梯度，有独立CPU均值探针核验。

6768训练对，84开发/固定26/两套固定9/六ROI沿用原口径，不访问500最终测试及封存源MAP。开发777/888按原顺序batch2的随机流精确生成，四卡分担batch但跳过批次时消耗相同101档噪声；零步4图必须与源702k完全一致。

读取queue、preflight/result、time_estimate、training_release、joint/status、joint/train.jsonl及rank0..3_status和failure；评估状态不能误判停训。完整断点每1000滚动保存；2k/10k/20k/50k/100k/150k/200k固定评估并保留断点，主终点200k，不挑最好点。最后独立复算数值与视觉再下结论。

服务器进程独立于本地电脑，无本地安排任务，无自动重启/追加训练。故障保留现场，核验模型/Lion/调度/全局采样/四rank随机与物理更新日志后再决定预算内恢复，不盲目重跑。此为单次较大全局batch长训，不能当等曝光匹配消融或真实解剖恢复证明。


## 启动后独立复核完成

13次全局预检（四rank共52调用）精确恢复通过；正式源702k已重新加载，777/888零步4图在服务器和本地均逐像素匹配源。启动快照四卡共同完成至少20步，模型/损失/梯度/抽样正常，控制器2876991确认PPID1及独立session，torchrun2877102、四rank2877106–2877109。初期正式约5.3秒/更新，预检6.6秒；预计13–16天，首2k约3–4小时，均为估计。当前没有质量改善结论。详细启动报告在run/PAM_四卡单模型200k_启动与继承_20261028.md，独立复核在run/independent_launch_review.json。

冻结前ddp_probe_rank*_failure.json为每卡batch2的零优化器更新显存失败，已弃用该设置；正式为batch1。检查当前train_rank*及controller_failure，不要将旧测速失败误当当前故障。不允许重复启动或修改冻结代码。
