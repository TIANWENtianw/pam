# PAM当前接续入口

快照：2026-10-15T22:15:05.923055+08:00，不是实时状态。最新运行`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/phase_adapter2k_fork20k_v1_20261015`两臂各2k训练已完成、含预检4026执行已用完，原控制器和worker已退出。没有新的训练启动。

原queue仍保留`failed_preserve_scene`：这只是CPU初始化优化器哈希重建漏字段，不是训练失败。补充CPU复核已修复，冻结代码、协议、失败现场和权重未覆盖。正式结果见`/data1/tw/xishu/PAM_Training/handoff/reports/phase_adapter_home_review_20261015/final_review.json`及`复核结论与2k预算说明.md`。

Phase22k SSIM0.648497795；Control22k0.648183479；原20k0.650898946。相位对control仅+0.000314316，missingMSE反增0.0212%；相对原20k SSIM下降0.002401152、missingMSE增0.4171%。9/9组相对control微升，0/9组胜原20k。冻结数值门槛未通过，固定9无严重新增伪影但弱细支/圆滑/融合仍在，本轮短筛关闭。

服务器完整断点和本地336预测独立复核均完成。相位模块5个张量均更新，冻结权重/buffer/历史动量完全不变。2k只回答早期信号，不能证明充分训练或否定整个方向，不许把短筛负结果写成方法无效。不能自动延长、重跑launch/worker、换模块或重启历史任务；任何更长确认先另定有限协议与预算。

仅允许处理本实验；GPU0/1和其他任务不动，最终500/封存MAP不访问；无本地自动化、通知或云任务。先读CURRENT_STATE.json和本轮最终报告，旧20261013与18:45运行快照为历史。

---

以下18:45交接内容为原始历史快照，运行状态已由上面的收束结果替代；冻结协议与设计说明保留。

# PAM方法候选短筛与硕士工作边界

快照：2026-10-15T18:45:46.935088+08:00；项目`/data1/tw/xishu/PAM_Training`。这是实际服务器快照，不是实时进度。

用户最新目标是硕士论文，需要一定方法创新和可靠性能提升，且要节省时间。上一轮IR辅助GT头已完成独立数值/固定9复核且失败关闭。此前4026次已用完；本轮依据用户新的“继续下一步工作训练”请求，选择一个单独短筛预算，**两路各2000正式+13预检，总上限4026**，不复用旧余额，不自动延长。

## 现在在做什么

本轮`phase_adapter2k_fork20k_v1_20261015`，控制器PID 1366415，队列快照`worker_running`。

|分支|状态快照|阶段步数|worker PID|物理GPU|
|---|---|---:|---:|---:|
|control|training|400|1366468|2|
|phase|training|400|1366469|3|

预检两臂均通过13次执行中的完整断点恢复比较；预检后已重新加载同一原20k源断点。两臂阶段0共168个原始预测均与原20k归档逐数组完全一致，控制器已双重放行，正式训练已经开始。按最近状态观察到至少826次新增执行；日志有采样间隔，不能据此宣称实时精确余额。仅正式更新耗时的预检估计约3.2分钟（两卡并行）；加上断点IO与CPU复核会更久，以真实queue为准。服务器任务独立于本地SSH和本地关机。

## 方法候选与单一对照

既有LQ是`GT[::8,::8]`后每像素重复8×8，真实测量只占1/64。当前候选将每个位置相对采样网格的已知相位显式送入重建特征，不读取GT生成输入：

`P=[sin(2πy/8),cos(2πy/8),sin(2πx/8),cos(2πx/8)]`

在原网络最后ending卷积前的64维特征F处，使用秩16的小模块：`F'=F+Wout(SiLU(Wf(F)+Wp(P)))`。Wf为64→16、Wp为4→16、Wout为16→64的1×1卷积，总新增2192参数，Wout权重和偏置零初始化。初始输出严格等于原模型。

control和phase使用相同原20k核心权重、相同新模块参数初值与名义参数数量、同一损失/调度/抽样/RNG。control的P为0，phase使用真实网格相位；这是唯一成对改动。需要准确表述：control中Wp输入为0，因此其数据梯度为0，不能声称有效函数容量完全一样。

两臂都只更新ups、decoders、ending和phase_adapter，共5,750,289个参数；其余70,856,832个参数冻结，总数76,607,121。保留源断点完整核心Lion动量与原参数顺序，新模块加同样的空动量组；两组共同延续原700k余弦至累计22k。GT raw L1不变，无新增梯度损失、采样点硬一致性投影、TTA、EMA或在线增强。冻结权重、buffer及其优化器动量检查精确不变。此成对试验不能单独估计冻结范围的作用。

动机来自固定训练564缓存的零更新描述诊断：64个相位桶中，非测量位置误差最高/最低约4.397，近测量位置MSE 0.00222343、远位置0.00518701。按裁片→来源→246组等权，覆盖282训练来源。只用训练缓存，不按开发结果选相位、rank或系数，没有新增模型推理。相位相关误差并不证明唯一原因，也不保证加入P有效。

## 预先冻结的成败标准

唯一主终点新增2k、累计22k；只评估0和2k，不挑中间点改判。phase必须同时相对同期control和原全6768直接GT20k达到：SSIM至少+0.003、缺失MSE至少下降2%、各有至少6/9内容组SSIM改善，原始状态有限，固定9无严重新增伪影。它们是工程筛查幅度，不是统计显著性。原20k参考SSIM0.650898946、missingMSE0.0058033881；不能只赢一个退化对照就称提升。

结束后控制器只自动执行CPU收束：重算两臂两端共336预测、21条抽样/LR记录、终点冻结状态、阶段0精确复现，导出同尺度3页固定9及相位桶描述。随后停止并等待独立数值与实际看图，不自动启动新训练。

失败：关闭这个候选，不换rank/相位编码/损失/冻结层反复搜。通过：也只说明该短筛有信号；先独立复核，再单独确定确认预算和必要消融，不自动加种子。创新和独立泛化目前均未建立，不能承诺这次一定提高性能或足以通过硕士答辩。

## 文献与创新边界

本次采用nature-academic-search的multi-source-search流程。学术MCP未挂载，用其OpenAlex只读后备检索并经arXiv/论文官方页面核验。CVF两页面读取403、PMC页面验证码，未把不可读页面当全文证据。以下是相关技术定位，检索不是完整查新。

|已有工作|与本候选的关系|
|---|---|
|[LIIF，2021](https://arxiv.org/abs/2012.09161)|坐标与局部深特征联合解码已有先例，不能声称发明坐标条件化。|
|[Meta-SR，2019](https://arxiv.org/abs/1903.00875)|尺度/位置条件的上采样已有研究。|
|[Spatial Feature Transform，2018](https://arxiv.org/abs/1804.02815)|空间条件特征变换已有研究，本模块不是这一思想的首次提出。|
|[PAM INR，2024预印本](https://arxiv.org/abs/2410.19786)|AR-PAM已有坐标神经表示；其PSF/反卷积设置不同，不能据场景差异直接声称首创。|

本项目可检验的贡献候选是：面向固定稀疏测量网格，将采样相对位置条件化到轻量重建特征，配套参数数目匹配的相位消融，并检查是否在质量与成本上超过强基线。是否有足够创新性必须结合更完整文献对比、结果和导师要求；不能用普通微调或更漂亮的图替代证据。

## 以前做完的事及不要重复的事

5280候选/110页筛选与4466合并训练已经做完；4466匹配100k、完整6768梯度0.1匹配100k、5k退火、IR独立GT辅助头2k均已失败关闭。各自原主终点与负结果保留，详见`/data1/tw/xishu/PAM_Training/handoff/reports/resume_latest_review_20261015/最新结果与接续_20261015.md`。旧紧凑模型还做过MSE/L1/SSIM/DC；来源隔离锚点及条件IR-SDE也已运行，不能再把旧方案当没做。新的decoder-only草案因硕士方法要求被本候选替代，服务器只有复制元数据及DRAFT_NOT_STARTED.json，新增更新0，不启动它。

原84/13来源/9内容组和fixed9保持原样。重复开发不是独立测试，内容组不是动物，处理后MAP模拟×8不等于RF/真实硬件恢复。最终500和封存源MAP继续不访问。仅空闲GPU2/3，不碰GPU0/1和其他任务。没有本地自动化、通知或云任务。

## 回家怎么接

先读`/data1/tw/xishu/PAM_Training/handoff/PAM_CONTINUE_HERE.md`和`CURRENT_STATE.json`，再读本文件，核查真实`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/phase_adapter2k_fork20k_v1_20261015/queue.json`、`control/status.json`、`phase/status.json`及对应PID；状态文件是快照，不能以旧training判断还活着。不要重跑launch.py或worker。

- 仍运行：查看已有日志，不开第二任务。server进程不依赖本地开机。
- 已完成：读`server_review/independent_numeric_review.json`、`decision.json`，独立复算336预测，并实际查看`server_review/fixed9_page1..3.png`（灰度[0,1]、误差[0,0.2]）；另存人工final_review，保留原queue/decision。
- 失败：先读`controller_failure.json`、`failure_control.json`/`failure_phase.json`、相关日志及已花更新数；保留现场，不自动重启或重复预检，不超4026执行上限。
- 数值/视觉任一失败：关闭本候选。全通过：整理论文级确认方案，未经单独有限预算不自动训练或打开测试。

源断点：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/gradient_match100k_v1_20261014/direct_seed12345/checkpoint_20000.pt`，SHA256 `56210bdcabfa400ec45b3094010bdee4f01901c74ee2853a2b879ec5c49b11df`。核心模型SHA `7cad16476959c03909a6499592cd69149f48ac2c3f676dcd9c3522c32cca587e`。

本轮协议SHA256 `a86f1a0a9d45eb6d5cd5956306be469c4dbfde2d2f453e4345febcae8d36442a`。代码`/data1/tw/xishu/PAM_Training/experiments/pam_phase_adapter2k_fork20k_v1_20261015`，入场/冻结证据`preparation_receipt.json`、`frozen_inputs.json`、`frozen_code.json`、`cpu_semantic_check.json`。预检`preflight_control/result.json`及`preflight_phase/result.json`；源点放行`release.json`、`zero_eval_release.json`；训练日志`worker_control.log`、`worker_phase.log`，控制器`controller.log`，CPU结果`postreview.log`。

发给家里Codex的文字：

> 连接momi@10.26.37.52（密码另行提供），先读/data1/tw/xishu/PAM_Training/handoff/PAM_HOME_HANDOFF_20261015.md，以及PAM_CONTINUE_HERE.md与CURRENT_STATE.json。当前目标是硕士论文的一项有可靠增益的方法，不能把工程微调当已验证创新。先核查phase_adapter2k_fork20k_v1_20261015的真实队列/进程，禁止重复启动。任务结束后完成独立数值与固定9实际视觉复核，再按冻结分支处理；本轮新增上限4026，不能自动续训/调系数/加种子，不读最终500或封存源MAP，仅空闲GPU2/3，不设本地自动化或通知。保留所有旧失败主终点。
