> 最新接续：现已增加GPU2同种子无增强20k对照，与GPU3增强20k并行。请先读 /data1/tw/xishu/PAM_Training/handoff/PAM_DUAL_GPU_PARALLEL_HANDOFF_20261022.md 。

# PAM回家继承：清晰分支血管D4增强，单种子首轮20k

用户已接受252训练/26开发候选作为训练来源，要求数据增强后开始训练；随后明确解除训练预算限制，并要求起步20,000步。旧预算用完不再是阻止新训练的理由。当前先执行可复核的单种子20k；不是无限循环。

权威run：/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/cleanbranch_d4_20k_v1_20261022
代码：/data1/tw/xishu/PAM_Training/experiments/pam_cleanbranch_d4_20k_v1_20261022
训练数据：/data1/tw/xishu/PAM_Training/data/pam_cleanbranch_d4_v1_20261022

先读run内protocol.json、USER_AUTHORIZATION.json、PREPARED.json、launch_receipt.json和queue.json，再读seed12345/status.json与preflight_12345/result.json。CURRENT_STATE.json已改为本轮控制器管理。只核查现有进程，不重复启动launch.py，不重复运行prepare.py，不自动重启失败任务。

252个父裁剪×8种D4=2016训练视图；父来源80、内容组66保持不变，不能把视图当新独立数据。主集1864视图，边界152视图。GT先无插值旋转/翻转，再固定GT[::8,::8]取样生成observed，8倍最近邻生成LQ；不能直接旋转/翻转旧LQ，否则采样格点可能错位。验证26张不增强、不更改灰度。全部原84作回归、旧固定9不变；另固定新26中的9个不同来源GT作目标视觉图册。

原ConditionalNAF76,604,929参数，seed12345全新初始化，GPU3；raw GT L1，原Lion(lr4e-5,beta.9/.99)，batch2，原cosine T_max700000保持可比。没有新增结构损失、投影、TTA或IR-SDE反向链。预检13次物理更新用于严格恢复/有限值/速度检查，正式20k重新初始化；优化执行intent/completed日志逐次持久化，预检重放也计数。

0/2k/5k/10k/20k评估；2k是诊断，不因提升小而提前停训。平均权重固定5000:100:20000共151状态，20k平均为主终点，raw为次要；滚动完整检查点每1000步。评价同时给出target26、主24、边界2、原84与旧82，按裁剪→来源→内容组等权汇总。只用缓存的旧同种子20k预测作同图工程参照；选择数据与增强同时变化，单种子不能归因增强单独有效或证明论文创新。

监督方法：看queue.json和seed12345/status.json；tail worker.log；核对controller_pid/worker_pid和GPU3进程。失败看controller_failure.json与preflight/worker失败文件，保留现场，不盲目重跑。训练完成应出现decision.json与complete_waiting_independent_numeric_and_fixed9_visual_review；需要独立复算数值、实际看原固定9及目标固定9，不能只看自动决策或只挑漂亮图。用户已取消项目预算限制，后续可以在空闲GPU2/3规划更长训练或对照，但先明确本轮结果，不自动无限追加。

只允许空闲GPU2/3，本轮固定3；不干扰别人任务。不访问封存500或源MAP。仅服务器任务，不设置本地自动化、通知或提醒。旧数据、旧实验和此前筛选版本完整保留。
