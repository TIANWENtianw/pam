# PAM双GPU并行继承：增强版与同种子无增强对照

用户已认可清晰、背景干净、连续分支且适度稀疏的252训练/26开发GT，要求增强后训练；用户已明确取消项目预算限制，起步20k，并允许空闲GPU2/3。只做服务器任务，无本地自动化、通知或提醒；不访问封存500及源MAP。

当前安排是两组独立的单卡实验同时运行，不是同一模型双卡DDP：
- GPU3：/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/cleanbranch_d4_20k_v1_20261022
- GPU2：/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/cleanbranch_noaug_matched20k_v1_20261022
- 两者都seed12345、正式20k、各13次预检；全新相同初始化、原ConditionalNAF原Lion、raw GT L1、batch2、相同LR/调度/平均权重与开发评价。

双卡实测：总batch2，5步预热+30步计时，单卡约0.472秒/步，双卡DDP约0.631秒/步，反而慢约34%。GPU2/3无活动NVLink。DDP第一步全局loss差约1.86e-9，梯度相对L2差约8.36e-8，说明测的是同一全局批量。测试权重均丢弃；原GPU3训练仅暂停约59秒后恢复同一进程，无重启无回滚。证据：/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/cleanbranch_dual_gpu_probe_20261022/comparison.json及pause/resumed_receipt.json。测速另有35单卡+35双卡逻辑更新（物理optimizer共105次），只作探针，不计入正式20k轨迹。

GPU3增强数据是252父裁剪×8种D4=2016视图；先变换GT再按GT[::8,::8]重建observed及LQ，避免翻转输入采样相位错误。GPU2不做增强，读取原252张GT/LQ/observed，使用与增强组完全相同的2016采样别名，并把别名解析为原父图；这是匹配抽样，不是2016张独立或增强后的图片。已逐步复核20,000步共40,000个父图抽样完全一致，记录在GPU2 run/matched_parent_sampler_audit.json。两组仅训练样本是否D4变换不同，其他设置匹配，可用于本种子下增强对照。

各run先读protocol.json、PREPARED.json、launch_receipt.json、queue.json，再看preflight_12345/result.json和seed12345/status.json；核对controller_pid、worker_pid和对应GPU进程。CURRENT_STATE.json保留GPU3原控制器所有权，其training_active/new_optimizer_updates只代表主增强任务；不能据此判断GPU2结束。必须同时读注册表PAM_DUAL_GPU_RUN_REGISTRY_20261022.json内两组queue/status。不要重复启动，不要改已冻结代码或输入。

两组均0/2k/5k/10k/20k评估，2k只诊断，不因提升小提前停止。主终点20k平均权重（5000:100:20000，共151状态），raw为次要；每1000步保存滚动完整检查点。逐次优化intent/completed日志包含恢复重放；预检权重不会用于正式训练。若失败保留现场，看controller_failure.json和日志，不自动重试。

验证26不增强；同时原84回归。原固定9不变，另有26内9个不同来源的目标固定9。评价按裁剪→来源→内容组汇总，26开发GT只覆盖9来源/6内容组，仍是复用开发集而非独立测试。两组都完成后，独立复算数值，比较D4与无增强在同一26/84的平均终点，再实际逐张检查原固定9与目标固定9。单种子不证明跨种子可靠提升、解剖真值或方法创新。

基础候选与GT复筛证据仍在 /data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/moderate_sparse_vessel_qc_v3_20261022/clean_background_v1 。旧训练、旧筛选和当前两组的文件均保留。不因旧文档写了训练未授权/预算0而停止本轮，最新用户授权已撤销预算限制。两组20k完成后先审查结果，再规划下一阶段，不自动无限运行。
