# PAM直接GT D4：完整20k状态续至累计50k

用户2026-10-25明确要求改进直接GT平滑、弱细支遗漏、密集融合，同时提高PSNR/SSIM，并请求检验更长训练；既有GPU0/1授权继续。新任务从已复核D4 raw20k真实完整断点分叉。GPU0 prefix沿用原700k解析余弦，GPU1 anneal从源实际LR在新增30k内余弦降至1e-7；两路累计50k、各新增30k，总新增执行上限60026（含各13次物理预检）。不重新初始化、不混用平均权重与raw动量。原四路均完成并已独立复核，不得重启旧控制器。

项目/data1/tw/xishu/PAM_Training，新run runs/pam_vessel_v1/direct_d4_extend50k_v1_20261025，代码experiments/pam_direct_d4_extend50k_v1_20261025/study.py、prepare.py、launch.py、dispatch_once.py。先读protocol/frozen_inputs/frozen_code/PREPARED、launch_receipt、queue、release、preflight_prefix/anneal/result.json、各arm_seed12345/status.json和日志/failure。不重复启动；评估中status可能短时停在上一训练步，读子目录evaluated_pairs。只操作本轮GPU0/1和已拥有PID，不动GPU2/3或其他任务。

原6768训练、原84主开发验证、固定26次验证、原fixed9/target9不变。只继承原ConditionalNAF76604929的raw D4模型、Lion、两个Generator、Python/NumPy/CPUtorch/CUDA随机状态；不重置样本顺序。新增训练仍为D4和GT L1，无新损失、模块、投影、TTA或锐化。旧151平均器不续，新固定40k:100:50k共101FP64平均仅次终点，50k raw是主终点，不挑中间最优。

正式0新步评估必须逐数组复现原D4raw20k的84个预测，再开始新增优化。13次预检使用20001:1:20005的非空平均器，5次原轨迹+4次精确恢复重放+4次速度；预检后重新加载原完整源。逐物理更新intent/completed日记必须顺序，不能盲目重跑或预算外恢复。每1k覆盖rolling完整状态，20k/30k/40k/50k里程碑保留。故障保留现场，查model/Lion/customscheduler/两Generator/所有RNG后才考虑预算内恢复，无自动重启。

当前必须超过源raw20k原84PSNR24.300639/SSIM.661598861和源average20k原84PSNR24.277946/SSIM.661093809；source_reference含完整MSE/来源组和固定26。Prefix需同时赢源raw与源avg；anneal需额外赢同期prefix。原84PSNR至少+.05dB、SSIM至少+.003、missingMSE降2%、对sourceRaw至少6/9组SSIM改善；固定26PSNR/SSIM至少不低于两源。仅胜一个退化对照不能算提升。完成后独立重算逐图与来源→内容组均值、两Generator全序列、自定义解析LR和101平均语义。数值与视觉都通过才能采用，不承诺长训一定改善。

visual_plan.json冻结原15张中的6个96×96局部ROI，只辅助观察弱支、暗间隙、交叉/伪连接。下载source20k/prefix50k/anneal50k原预测，在灰度[0,1]和误差[0,.2]统一显示；未来不得看终点后移动ROI，不用已QA失败骨架代理作解剖标注，不把粗糙/变锐视作真实血管。必须同时检查两套固定9全图和局部；记录weakbranch/融合/伪连接改善或退化。若未通过如实归档，不自动延长、加种子或新模块。

禁止读/解码/评分最终500测试和封存源MAP。单训练种子、反复开发验证不是独立测试，不证明真实解剖或毕业设计创新。历史无D4 100k已过拟合，梯度0.1及B细节模块失败，不能重复包装。当前新D4延长尚未验证，原IR-SDE700k无收益路线已结题，不恢复它。

服务器detached进程独立运行，本地关闭不影响训练；没有本地安排任务/提醒，关闭期间无法保证监测或通知。完成后下载协议/预检/decision/summary、0新步及30k40k50k逐图与预测、日志/物理计数、平均探针和断点元数据；无需下传巨大权重。写中文结果报告后停止新增任务。SSH凭据只交互输入，不保存到文件、配置或日志。


## 正式启动独立复核

两路13次恢复预检已通过，worker2839100(GPU0 prefix)/2839101(GPU1 anneal)，controller2839038。两路新增0步的names/GT/LQ/原始预测与source逐数组完全一致，本地独立复核再次确认；截至记录累计20200步，各新增200，数值及全局采样摘要正常。正式速度约.56秒/更新，预计约5–6小时含I/O与评估，不保证具体完成时刻。报告和证据见/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/direct_d4_extend50k_v1_20261025/launch_review。无本地自动化，不自动增加预算。


## 2026-10-25终点独立复核完成

两路累计50k于香港时间05:59完成，60026新增更新用完，无失败。连接恢复后独立复算12NPZ+两源、全50k序列和真实终点CPU权重验证通过。raw50k主终点两路均未过冻结质量门槛。anneal原84 PSNR24.328895/SSIM.665102，但missingMSE对源raw+.72675%。prefix平均次终点原84PSNR24.358231/SSIM.666349，固定26PSNR26.882642/SSIM.737413，可保留分数参考，不能改主终点。raw及average共24页固定图/6ROI检查均未清楚解决弱支遗漏/密集融合。完整报告和证据见/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/direct_d4_extend50k_v1_20261025/reviews/independent50k_20261025。不重启旧控制器、不自动加步数或预算，不读最终500。下一候选仅提议同GT/D4下前5kx4后15kx8、最终固定x8验证的匹配20k课程，尚未冻结或启动。单种子和开发验证不证明泛化或解剖恢复。
