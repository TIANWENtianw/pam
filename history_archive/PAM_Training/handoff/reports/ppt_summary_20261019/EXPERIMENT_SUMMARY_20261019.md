# PAM服务器实验汇总：可逐项核验的主实验（2026-10-19）

**当前结论已发生变化：固定窗口参数平均20k已在两个训练种子上通过数值及实际固定9视觉复核，不能继续沿用10月15日“没有获得性能提升”的旧总括。** 最新10k新增种子确认的两种子SSIM均提高，但45678的missingMSE只降低1.8626%，未达到预定2%门槛，因此本轮整体数值门槛失败，实际视觉复核仍待补齐。

在本报告覆盖范围内，**已完成数值和视觉复核的预定主终点中，最高SSIM为seed23456的avg20k：0.6585634514067661**（PSNR 24.123542736967913 dB，missingMSE 0.00553638269728236）。这是可追溯的当前主结果，不代表所有数据、所有中间点或独立测试上的最优模型。

## 范围与统一口径

证据通过本轮只读SSH/SFTP获取，汇总阶段只读取已归档材料；不执行模型前向、不启动或追加训练、不访问封存500测试或源MAP。它覆盖证据账本34条记录、固定窗口平均20k与新增种子平均10k的归档结果，并补列历史探索目录索引；**34条记录既不是34次独立训练，也不是服务器全部历史**。同一模型可能在多个比较中复用，多个时间点也属于同一条训练轨迹。

- 统一主评价为84开发裁片、13来源、9检测内容组。先在来源内平均裁片指标，再在内容组内平均来源，最后等权平均9组。84不是84只动物；内容组不是生物重复。
- IR-SDE的draw777/888先分别计算逐图指标再平均，不能先平均预测。两个draw不是两个训练种子。
- 本报告模型名raw20k/raw10k表示未做参数平均的原始权重，并不表示该行正式指标使用未clip输出。正式PSNR/SSIM/MSE沿冻结输出clip至[0,1]规则；missingMSE仅计算256×256中64512个非测量像素。raw越界比例、raw误差另报，不与正式clip指标混算。
- 当前规则×8是双轴每8像素采样，共保留1024/65536=1/64；LQ为采样值重复8×8。旧零填充阶段、不同采样倍率、不同预处理结果不能混为同一复现口径。
- 本表“累计/阶段步数”为正式训练更新，不含预检。每轮全部优化器执行须看该轮协议/收据；不能把中间检查点步数逐行累加成项目总预算。
- 相同优化器更新数不等于相同前向次数、反向链开销或总算力。两种子为训练随机性复核；反复使用开发84不能证明独立数据泛化。
- 下表数值适度取舍小数位，完整精度和原始字段索引保留在源JSON。未将不同数据范围、冷/热启动、模型、调度和预算拼成单因素公平排行榜。

主账本服务器原路径：`/data1/tw/xishu/PAM_Training/handoff/writing/pam_thesis_package_20261016/evidence_ledger.json`。
本地证据根：`C:/Users/24377/Desktop/xishu/PAM_PPT_20261019/evidence/server/`。

## 一、已完整通过：固定窗口参数平均20k

设计：6768训练裁片，原ConditionalNAF全部76,604,929参数、直接GT raw L1、Lion、batch2、4e-5及700k余弦前缀不变；种子12345/23456分别从原初始化训练20k。每种子正式20,000+预检13次，合计40,026次执行。

每条轨迹在5000:100:20000固定151个时间点做均匀参数平均，FP64累加、FP32保存。raw对照和平均模型共享同一条轨迹，平均器不进入优化器；不是两个训练臂各20k，也不是151个预测模型集成。平均窗口事先固定，不依开发结果改窗。

|seed|模型/主终点|PSNR dB|SSIM|missingMSE|相对同seed raw的SSIM增量|missing降低|改善组数|
|---|---|---:|---:|---:|---:|---:|---:|
|12345|raw20k|23.892494|0.650898946|0.005803388130|—|—|—|
|12345|avg20k|24.090441|0.656097795|0.005567104061|+0.005198849|4.0715%|9/9|
|23456|raw20k|23.933699|0.647714601|0.005714934578|—|—|—|
|23456|avg20k|24.123543|0.658563451|0.005536382697|+0.010848851|3.1243%|9/9|

两种子均通过SSIM≥+0.003、missingMSE比≤0.98、至少6/9组SSIM改善的冻结门槛；同种子raw20k还精确重现既有历史direct20k参照。最终`final_review.json`明确记录：independent_metric_gate_pass=true、fixed9_visual_gate_pass=true、practical_gain_pass=true。两种子共6页固定9已实际审核。

旧`decision.json`保留早期numeric_complete_actual_visual_pending状态，属于历史阶段快照；已完成状态以`final_review.json`为准，不能误读为20k仍待视觉。

改进边界：这证明当前重复开发集上的可复核实用增益，尚不证明独立测试泛化、血管拓扑或真实解剖恢复。弱细支遗漏、密集/高亮区域融合仍在。方法借鉴已有SWA式轨迹参数平均，保留原Lion/700k前缀，不是原创架构，也不等于原SWA完整训练配方；没有据此证明到达更平坦的极小值。

精确服务器证据：
- `/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/weight_average20k_v1_20261016/protocol.json`
- `/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/weight_average20k_v1_20261016/review/summaries.json`
- `/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/weight_average20k_v1_20261016/review/independent_numeric_review.json`
- `/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/weight_average20k_v1_20261016/final_review.json`

## 二、最新确认：10k新增种子数值门槛整体失败，视觉待复核

设计：新种子34567/45678各从初始化训练10k，同6768/84、原骨干全参数、原GT L1/Lion/batch2/700k前缀；5000:100:10000固定51份参数平均。每种子10,000+13次预检，共20,026执行。10k来自上一轮探索曲线，已在新种子启动前冻结；新种子不是新的测试来源。

|seed|模型/主终点|PSNR dB|SSIM|missingMSE|相对同seed raw的SSIM增量|missing降低|改善组数/数值判定|
|---|---|---:|---:|---:|---:|---:|---|
|34567|raw10k|24.015794|0.650625621|0.005625189869|—|—|—|
|34567|avg10k|24.159450|0.658618868|0.005458403082|+0.007993248|2.9650%|9/9；通过|
|45678|raw10k|24.087559|0.649889123|0.005533368974|—|—|—|
|45678|avg10k|24.182246|0.660903763|0.005430303793|+0.011014640|1.8626%|9/9；失败|

34567满足单种子三项数值门槛；45678虽然SSIM提高0.011014640、9/9组SSIM改善，但missingMSE比为0.9813738823817247，未达到≤0.98。因此协议要求“两种子全部通过”的整体数值结论为失败。不能以平均改善、较高绝对SSIM或四舍五入替换预设门槛。

当前`decision.json`为numeric_complete_actual_visual_pending，numeric_gate_pass=false、fixed9_visual_gate_pass=null；尚无完整人工视觉最终判定。数值失败已不能由视觉通过改判成功，但仍须补齐固定9实际检查并归档。

avg10k的绝对SSIM可高于已审核avg20k；这不使它自动成为“完整通过的最佳主结果”。旧种子12345/23456在上一轮10k的平均SSIM为0.661653660/0.661692509，但那是20k实验的预定中间点，不能替代20k主终点。不同种子的跨轮数值仅作描述参照，不是同种子匹配因果对照。

精确服务器证据：
- `/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/weight_average10k_confirm_v1_20261019/protocol.json`
- `/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/weight_average10k_confirm_v1_20261019/decision.json`
- `/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/weight_average10k_confirm_v1_20261019/review/summaries.json`
- `/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/weight_average10k_confirm_v1_20261019/review/independent_numeric_review.json`

两项平均实验的CPU审计分别覆盖1176/840份当前预测，最大逐图指标差9.33e-9/8.49e-9；20k另核168份历史预测，均有168份插值基线。完整FP64累加器/计数与均值一致，并有逐张量固定探针；未归档全部151/51个完整模型快照，不能声称独立重构了全部完整快照。

## 三、证据账本34条主实验/参考记录：按实验族分表

表中角色“中间点”只用于学习曲线描述，不替代该实验预设主终点。源范围与结论按原冻结协议及复核记录保留；同一行在多个比较中被复用时不重复算训练。

### A. 零训练插值参照

同一84开发集上的双线性/最近邻参考；双线性SSIM 0.572306816，缺失MSE 0.006198270493。不是训练模型，边界延拓口径已冻结。

|记录ID|方法 / seed|训练裁片|累计/阶段步|角色|PSNR dB|SSIM|missingMSE|
|---|---|---:|---:|---|---:|---:|---:|
|baseline_linear|双线性插值 / NA|0|0/0|零训练参考|23.423478|0.572306816|0.006198270493|
|baseline_nearest|最近邻展开 / NA|0|0/0|零训练参考|19.652044|0.395008035|0.014640563869|

### B. 公开代码历史700k复现参照

旧IR-SDE700k同新84重评，SSIM 0.563720489。训练种子、原集合及调度本账本未从完整冻结记录核实，保留NA；它是复现历程的重要历史结果，但不是新20k的匹配因果基线。

|记录ID|方法 / seed|训练裁片|累计/阶段步|角色|PSNR dB|SSIM|missingMSE|
|---|---|---:|---:|---|---:|---:|---:|
|historical_IRSDE700k_noise_mean|旧公开代码IR-SDE700k（777/888指标均值） / NA|NA|700000/0|历史表现参考|22.853857|0.563720489|0.007080396419|

服务器run：

- `/data1/tw/xishu/PAM_Training/runs/pam_ssspam_duke_x8_700k_ddp`

### C. 两训练种子20k机制对照

同6768训练/282来源/246组，同原骨干及20k预算。两个种子direct相对IR-SDE的SSIM分别+0.093263522/+0.101891082，missingMSE降低31.37%/33.23%，各9/9组改善，并通过基本固定9门槛。机制对照同时改变随机状态、时间条件和反向链，不能称为纯损失消融。

|记录ID|方法 / seed|训练裁片|累计/阶段步|角色|PSNR dB|SSIM|missingMSE|
|---|---|---:|---:|---|---:|---:|---:|
|mechanism_12345_direct|直接GT / 12345|6768|20000/20000|主终点|23.892494|0.650898946|0.005803388130|
|mechanism_12345_irsde_A|原IR-SDE / 12345|6768|20000/20000|主终点|22.220601|0.557635424|0.008456292100|
|mechanism_23456_direct|直接GT / 23456|6768|20000/20000|主终点|23.933699|0.647714601|0.005714934578|
|mechanism_23456_irsde_A|原IR-SDE / 23456|6768|20000/20000|主终点|22.148349|0.545823519|0.008558597101|

服务器run：

- `/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/direct_gt_match_v1_20261011`
- `/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/source_clean_match_v1_20261011`
- `/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/mechanism_confirm_seed23456_v1_20261011`

### D. 来源/裁片质控1223对照

seed12345的A=6768/282来源/246组，B=1223/62来源/47组，各20k。B相对A SSIM−0.010252145，missingMSE约+4.56%，质控改善门槛失败。改变覆盖/多样性和曝光次数，不能归为单纯去高亮因果效果；A与机制对照复用同一训练，不是新增独立重复。

|记录ID|方法 / seed|训练裁片|累计/阶段步|角色|PSNR dB|SSIM|missingMSE|
|---|---|---:|---:|---|---:|---:|---:|
|source_QC_A|原IR-SDE 全范围A / 12345|6768|20000/20000|主终点|22.220601|0.557635424|0.008456292100|
|source_QC_B|原IR-SDE 来源与裁片质控B / 12345|1223|20000/20000|主终点|22.027352|0.547383279|0.008841806950|

服务器run：

- `/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/source_clean_match_v1_20261011`

### E. 裁片优先4466：direct与IR各100k

4466裁片/267来源/231组；已有旋转/D4/gain增强裁片经筛选，非native256原生切片重建。预设主终点100k。direct比IR的终点SSIM高0.048678777、missingMSE低15.92%，但两者missingMSE均差于线性，绝对质量门槛失败。不能挑20k替代100k。

|记录ID|方法 / seed|训练裁片|累计/阶段步|角色|PSNR dB|SSIM|missingMSE|
|---|---|---:|---:|---|---:|---:|---:|
|crop_first_direct_20000|直接GT / 12345|4466|20000/20000|中间点|23.767880|0.643888382|0.005955670702|
|crop_first_direct_50000|直接GT / 12345|4466|50000/50000|中间点|23.550720|0.629853370|0.006324344011|
|crop_first_direct_100000|直接GT / 12345|4466|100000/100000|主终点|23.449532|0.619295418|0.006521114480|
|crop_first_irsde_20000|原IR-SDE / 12345|4466|20000/20000|中间点|21.943844|0.535229301|0.008959119437|
|crop_first_irsde_50000|原IR-SDE / 12345|4466|50000/50000|中间点|22.367705|0.563552563|0.008319229602|
|crop_first_irsde_100000|原IR-SDE / 12345|4466|100000/100000|主终点|22.614278|0.570616642|0.007756100357|

服务器run：

- `/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/crop_first100k_match_v1_20261013`

### F. full6768梯度0.1匹配100k

full6768、seed12345，从初始化分别训练原L1与L1+0.1梯度L1，各100k。候选终点SSIM比同期基线低0.002563892，missingMSE约高0.67%，只有2/9组SSIM改善，候选失败。20k中间点即使较好也不改变100k主判定。

|记录ID|方法 / seed|训练裁片|累计/阶段步|角色|PSNR dB|SSIM|missingMSE|
|---|---|---:|---:|---|---:|---:|---:|
|gradient_direct_20000|直接GT / 12345|6768|20000/20000|中间点|23.892494|0.650898946|0.005803388130|
|gradient_direct_50000|直接GT / 12345|6768|50000/50000|中间点|23.737044|0.641855861|0.006004784838|
|gradient_direct_100000|直接GT / 12345|6768|100000/100000|主终点|23.493477|0.629580163|0.006425988524|
|gradient_gradient_20000|直接GT+0.1梯度L1 / 12345|6768|20000/20000|中间点|23.968907|0.652188772|0.005697767863|
|gradient_gradient_50000|直接GT+0.1梯度L1 / 12345|6768|50000/50000|中间点|23.733275|0.641633084|0.005984944705|
|gradient_gradient_100000|直接GT+0.1梯度L1 / 12345|6768|100000/100000|主终点|23.476621|0.627016270|0.006469201148|

服务器run：

- `/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/gradient_match100k_v1_20261014`

### G. 完整20k余弦调度

full6768、seed12345，冷启动20k完整余弦，与历史700k余弦前缀20k作调度比较。候选SSIM 0.645405503、missingMSE 0.005861872005，未通过改善门槛。

|记录ID|方法 / seed|训练裁片|累计/阶段步|角色|PSNR dB|SSIM|missingMSE|
|---|---|---:|---:|---|---:|---:|---:|
|cosine20k_candidate|直接GT完整20k余弦 / 12345|6768|20000/20000|主终点|23.831748|0.645405503|0.005861872005|

服务器run：

- `/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/direct_gt_cosine20k_seed12345_v1_20261012`

### H. 同direct20k断点后5k退火

full6768、seed12345，同20k完整状态热启，原700k调度续训与5k完整退火各新增5k/累计25k。退火相对同期SSIM+0.004260111、9/9组改善，missing只降1.2266%；相对源20k SSIM退化，联合门槛失败。

|记录ID|方法 / seed|训练裁片|累计/阶段步|角色|PSNR dB|SSIM|missingMSE|
|---|---|---:|---:|---|---:|---:|---:|
|anneal5k_prefix|直接GT 原调度续训 / 12345|6768|25000/5000|主终点|23.857130|0.644612697|0.005833633410|
|anneal5k_anneal|直接GT 5k完整退火续训 / 12345|6768|25000/5000|主终点|23.895969|0.648872808|0.005762077045|

服务器run：

- `/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/anneal5k_fork20k_v1_20261015`

### I. 相位模块10k延长确认

full6768、seed12345，同20k热启，累计30k。两臂仅ups/decoders/ending/adapter共5,750,289参数可训练，70,856,832冻结；含2192适配器参数。phase-zero为正式对照，两臂名义参数数相同但有效容量不等。10k是先前2k相同轨迹延长，不是独立重复；六项改善门槛均未通过，配置关闭。

|记录ID|方法 / seed|训练裁片|累计/阶段步|角色|PSNR dB|SSIM|missingMSE|
|---|---|---:|---:|---|---:|---:|---:|
|phase10k_control|相位零输入对照 / 12345|6768|30000/10000|主终点|23.641870|0.642670668|0.006190867713|
|phase10k_phase|采样相位适配器 / 12345|6768|30000/10000|主终点|23.645648|0.642638676|0.006183452858|

服务器run：

- `/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/phase_adapter10k_confirm_fork20k_v1_20261015`

### J. 自适应路径：冷启动完整50k

full6768、seed12345，两臂冷启动全参数训练，完整50k余弦；同2596模块，固定零偏移对照和自适应偏移候选。主终点50k候选SSIM略低于对照，六项改善门槛均未通过。10k是预定中间点，不替代50k；共同调度收益不能归为模块收益，学到偏移也不等于恢复提高。

|记录ID|方法 / seed|训练裁片|累计/阶段步|角色|PSNR dB|SSIM|missingMSE|
|---|---|---:|---:|---|---:|---:|---:|
|adaptive_control_10000|固定零偏移路径对照 / 12345|6768|10000/10000|中间点|24.114098|0.656262749|0.005491520200|
|adaptive_control_20000|固定零偏移路径对照 / 12345|6768|20000/20000|中间点|23.921573|0.649915958|0.005775580687|
|adaptive_control_35000|固定零偏移路径对照 / 12345|6768|35000/35000|中间点|23.773021|0.641510833|0.005922800957|
|adaptive_control_50000|固定零偏移路径对照 / 12345|6768|50000/50000|主终点|23.590158|0.634448844|0.006192361734|
|adaptive_adaptive_10000|自适应路径模块 / 12345|6768|10000/10000|中间点|24.101436|0.654981245|0.005526130809|
|adaptive_adaptive_20000|自适应路径模块 / 12345|6768|20000/20000|中间点|23.925858|0.650138228|0.005747517388|
|adaptive_adaptive_35000|自适应路径模块 / 12345|6768|35000/35000|中间点|23.753716|0.640227717|0.005903513073|
|adaptive_adaptive_50000|自适应路径模块 / 12345|6768|50000/50000|主终点|23.562166|0.633008154|0.006190179096|

服务器run：

- `/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/adaptive_path50k_v1_20261016`

## 四、账本之外的有据补充及历史探索分组

这里与上述34条记录分开，避免遗漏已做工作，也避免把目录存在等同于统一可比的终点。未重新核验的历史记录不补猜数值、训练状态、总更新或排名。

- **原IR-SDE独立GT辅助头2k及监督目标审计**：已归档历史报告记录累计22k、同IR源20k热启动；同期原目标SSIM0.559591696/missingMSE0.0082549333，辅助头0.559727013/0.0082422424，仅SSIM+0.000135317、missing降低0.1537%，未通过门槛，基本视觉门槛通过，候选关闭。训练范围full6768；该记录不在34条主账本内。可追溯报告：`/data1/tw/xishu/PAM_Training/handoff/reports/phase_adapter10k_review_20261015/previous_work_summary_20261015.md`；实际run为`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/irsde_gtaux2k_fork20k_v1_20261015`。
- **相位2k**：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/phase_adapter2k_fork20k_v1_20261015`是后续10k确认的前段；不能另当独立新种子或重复累加同一轨迹更新。
- **锚点/锚点条件化与残差诊断**：目录包括`heldout_anchor_v1_20261011`、`anchor10k_confirm_seed23456_v1_20261012`、`anchor_condition_irsde20k_seed23456_v1_20261012`、`anchor_residual_audit_v1_20261011`。本表保留目录索引，不把不同来源隔离、条件构建和终点混入主表统一排名。
- **旧4050/450紧凑模型及损失/结构探索**：旧阶段有MSE/L1/MSE+SSIM/DC、条带/结构条件及相应复核；与新6768/84大骨干不直接对比。旧objective README及后续复核可在本机`server_audit_20261008/snapshot/experiments/pam_objective_v1/README.md`和`pam_objective_followup_v1/README.md`追溯；本次目录清单范围仅为服务器`runs/pam_vessel_v1`，不覆盖其所有兄弟run根。
- **50k损失/噪声/混合/渐进路线**：存在`loss_schedule50k_v1_20261010`、`noise_augmentation50k_v1_20261010`、`mixed_reconstruction50k_v1_20261010`、`progressive_supervision50k_v1_20261010`等；仅作历史索引，不从目录名推断已完成、有效或统一预算。
- **频域/梯度/采样与转置对照**：包括`frequency_v1_20261008`、`gradient_v1_20261008`、`gradient_projection_v1/v2/v3_20261011`、`sampling_x4_v1_20261009`、`transpose_consistency_v1_20261009`及review目录；不同倍率/协议不可与双轴×8直接混比。
- **监督/观察/稳定性与泛化诊断**：包括`aux_stability_v1`、`observation_v1`、`observation_audit_v1_20261009`、`loss_mechanism_audit_v1_20261011`、`late_generalization_audit_v1_20261015`等，含零更新审计、准备材料和模型比较，不宜全数当训练任务。
- **decoder-only草案**：`decoder2k_fork20k_v1_20261015`有`DRAFT_NOT_STARTED.json`；不能当作已执行正式候选或相位模块的正式对照。

原IR目标审计的低t隐含GT图使用GT前向状态，仅作诊断；自由100步与已知GT状态的信息不同，不能把其raw误差与正式clip结果拼成性能榜，不能唯一归因误差累积。完整实验计数与项目累计预算需要逐run恢复执行账本，本报告不编造总量。

## 五、低SSIM的已证实部分、未证实解释及更新后的表述

**已有证据**：高达63/64位置非直接测量；固定9仍有细支遗漏、边缘钝化、密集融合和位置/连接偏差；full6768原L1从20k到100k训练missingMSE下降69.54%，开发missingMSE上升10.73%、SSIM下降0.02132。支持“继续拟合训练集不保证开发提升”，不能唯一归因过拟合、学习率或数据质量。

**现已取得的实际改进**：固定窗口平均20k在同轨迹和历史强参考上均复核通过，因此不能再概括为“所有方案都没有性能提升”。更准确的是：多个新结构/监督/调度候选未过门槛，固定窗口参数平均取得了重复开发84上的两种子可靠工程增益；独立泛化与论文方法新颖性仍未建立。

**尚未证明**：论文与当前数据/退化/预处理/预算/指标口径差异各自解释多少分数；IR自由链误差的唯一原因；延长训练是否必然改善；位置信息或平均机制是否适用于独立采集。原IR700k在同84上SSIM0.563720489，只能表明该历史模型在此评价域的表现，不能证明原论文本身失效。

**不要写成**：SSIM0.65等于65%正确率；图更锐等于更多真实血管；无严重伪影等于解剖正确；2k/10k某配置失败等于方法家族无效；两训练种子等于独立样本；当前参数平均是原创SWA架构；已使用封存500证明泛化。

## 六、适合一页PPT的8行总结

1. 公开代码历史IR-SDE700k：同新84重评SSIM **0.56372049**，作为复现历程参照，原训练条件未完全匹配。
2. 同骨干、同6768、各20k的两种子对照：direct SSIM **0.650899/0.647715**，IR **0.557635/0.545824**；两种子均支持direct优于IR。
3. 1223/4466数据政策、梯度100k、退火5k、相位10k、自适应路径50k均已形成有据负结果；不能挑中间点改判。
4. **固定窗口参数平均20k已完整通过**：seed12345/23456 SSIM **0.656098/0.658563**，missingMSE较各自raw降低 **4.07%/3.12%**，各9/9组SSIM改善。
5. 当前已完整复核的主终点最优：**seed23456 avg20k，SSIM0.65856345，PSNR24.12354 dB，missingMSE0.00553638**。
6. 新种子10k平均SSIM **0.658619/0.660904**；但45678 missing只降 **1.86%<2%**，故整体数值门槛失败，视觉待复核。
7. 细支遗漏、钝化与密集融合仍存在；×8为双轴1/64测量，processed MAP模拟恢复不等于RF或硬件验证。
8. 结果来自反复开发84、13来源9组；已有工程增益，不宣称独立泛化、真实拓扑恢复或原创架构，封存500未访问。

## 附录A：34条账本记录的精确溯源

`metric_source_artifact`和`protocol_source_artifact`是原账本保存的历史归档键，不自动等同本机可点击文件或服务器outputs目录。下列字段原样保留，结合主账本source_artifacts中的SHA256及原local_path追溯；不凭空补造文件路径。

### mechanism_12345_direct

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/direct_gt_match_v1_20261011`
- 指标归档键：`outputs/pam_mechanism_confirm_seed23456_v1_20261011/seed12345_independent_endpoint.json`
- 指标JSON字段：`/direct`
- 协议归档键：`outputs/pam_direct_gt_match_v1_20261011/evidence/protocol.json`
- 训练来源/内容组：282 / 246；训练策略：700k余弦前缀20k。
- 原判定：direct-over-IR-SDE paired numeric and basic fixed9 visual gates passed。

### mechanism_12345_irsde_A

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/source_clean_match_v1_20261011`
- 指标归档键：`outputs/pam_mechanism_confirm_seed23456_v1_20261011/seed12345_independent_endpoint.json`
- 指标JSON字段：`/irsde_A`
- 协议归档键：`outputs/pam_source_clean_match_v1_20261011/protocol.json`
- 训练来源/内容组：282 / 246；训练策略：700k余弦前缀20k。
- 原判定：paired reference; IR-SDE itself below linear SSIM。

### mechanism_23456_direct

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/mechanism_confirm_seed23456_v1_20261011`
- 指标归档键：`outputs/pam_mechanism_confirm_seed23456_v1_20261011/review/independent_endpoint_verification.json`
- 指标JSON字段：`/direct`
- 协议归档键：`outputs/pam_mechanism_confirm_seed23456_v1_20261011/evidence/protocol.json`
- 训练来源/内容组：282 / 246；训练策略：700k余弦前缀20k。
- 原判定：direct-over-IR-SDE paired numeric and basic fixed9 visual gates passed。

### mechanism_23456_irsde_A

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/mechanism_confirm_seed23456_v1_20261011`
- 指标归档键：`outputs/pam_mechanism_confirm_seed23456_v1_20261011/review/independent_endpoint_verification.json`
- 指标JSON字段：`/irsde_A`
- 协议归档键：`outputs/pam_mechanism_confirm_seed23456_v1_20261011/evidence/protocol.json`
- 训练来源/内容组：282 / 246；训练策略：700k余弦前缀20k。
- 原判定：paired reference; IR-SDE itself below linear SSIM。

### baseline_linear

- 服务器run：`NA`
- 指标归档键：`outputs/pam_mechanism_confirm_seed23456_v1_20261011/seed12345_independent_endpoint.json`
- 指标JSON字段：`/linear`
- 协议归档键：`NA`
- 训练来源/内容组：0 / 0；训练策略：NA。
- 原判定：独立重算参考。

### baseline_nearest

- 服务器run：`NA`
- 指标归档键：`outputs/pam_mechanism_confirm_seed23456_v1_20261011/seed12345_independent_endpoint.json`
- 指标JSON字段：`/nearest`
- 协议归档键：`NA`
- 训练来源/内容组：0 / 0；训练策略：NA。
- 原判定：独立重算参考。

### source_QC_A

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/source_clean_match_v1_20261011`
- 指标归档键：`outputs/pam_source_clean_match_v1_20261011/review/independent_stage1_verification.json`
- 指标JSON字段：`/finals/A/group_mean`
- 协议归档键：`outputs/pam_source_clean_match_v1_20261011/protocol.json`
- 训练来源/内容组：282 / 246；训练策略：700k余弦前缀20k。
- 原判定：质控B改善门槛未通过；停止追加种子。

### source_QC_B

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/source_clean_match_v1_20261011`
- 指标归档键：`outputs/pam_source_clean_match_v1_20261011/review/independent_stage1_verification.json`
- 指标JSON字段：`/finals/B/group_mean`
- 协议归档键：`outputs/pam_source_clean_match_v1_20261011/protocol.json`
- 训练来源/内容组：62 / 47；训练策略：700k余弦前缀20k。
- 原判定：质控B改善门槛未通过；停止追加种子。

### crop_first_direct_20000

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/crop_first100k_match_v1_20261013`
- 指标归档键：`outputs/pam_crop_first100k_review_20261014/local_summaries_and_diagnostics.json`
- 指标JSON字段：`/direct_20000/group_mean`
- 协议归档键：`outputs/pam_crop_first100k_review_20261014/run/protocol.json`
- 训练来源/内容组：267 / 231；训练策略：700k余弦前缀至20000。
- 原判定：100k绝对质量门槛未通过；direct优于IR-SDE配对门槛通过。

### crop_first_direct_50000

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/crop_first100k_match_v1_20261013`
- 指标归档键：`outputs/pam_crop_first100k_review_20261014/local_summaries_and_diagnostics.json`
- 指标JSON字段：`/direct_50000/group_mean`
- 协议归档键：`outputs/pam_crop_first100k_review_20261014/run/protocol.json`
- 训练来源/内容组：267 / 231；训练策略：700k余弦前缀至50000。
- 原判定：100k绝对质量门槛未通过；direct优于IR-SDE配对门槛通过。

### crop_first_direct_100000

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/crop_first100k_match_v1_20261013`
- 指标归档键：`outputs/pam_crop_first100k_review_20261014/local_summaries_and_diagnostics.json`
- 指标JSON字段：`/direct_100000/group_mean`
- 协议归档键：`outputs/pam_crop_first100k_review_20261014/run/protocol.json`
- 训练来源/内容组：267 / 231；训练策略：700k余弦前缀至100000。
- 原判定：100k绝对质量门槛未通过；direct优于IR-SDE配对门槛通过。

### crop_first_irsde_20000

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/crop_first100k_match_v1_20261013`
- 指标归档键：`outputs/pam_crop_first100k_review_20261014/local_summaries_and_diagnostics.json`
- 指标JSON字段：`/irsde_20000/group_mean`
- 协议归档键：`outputs/pam_crop_first100k_review_20261014/run/protocol.json`
- 训练来源/内容组：267 / 231；训练策略：700k余弦前缀至20000。
- 原判定：100k绝对质量门槛未通过；direct优于IR-SDE配对门槛通过。

### crop_first_irsde_50000

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/crop_first100k_match_v1_20261013`
- 指标归档键：`outputs/pam_crop_first100k_review_20261014/local_summaries_and_diagnostics.json`
- 指标JSON字段：`/irsde_50000/group_mean`
- 协议归档键：`outputs/pam_crop_first100k_review_20261014/run/protocol.json`
- 训练来源/内容组：267 / 231；训练策略：700k余弦前缀至50000。
- 原判定：100k绝对质量门槛未通过；direct优于IR-SDE配对门槛通过。

### crop_first_irsde_100000

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/crop_first100k_match_v1_20261013`
- 指标归档键：`outputs/pam_crop_first100k_review_20261014/local_summaries_and_diagnostics.json`
- 指标JSON字段：`/irsde_100000/group_mean`
- 协议归档键：`outputs/pam_crop_first100k_review_20261014/run/protocol.json`
- 训练来源/内容组：267 / 231；训练策略：700k余弦前缀至100000。
- 原判定：100k绝对质量门槛未通过；direct优于IR-SDE配对门槛通过。

### gradient_direct_20000

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/gradient_match100k_v1_20261014`
- 指标归档键：`outputs/pam_gradient_review_20261015/local_summaries_and_diagnostics.json`
- 指标JSON字段：`/direct_20000/group_mean`
- 协议归档键：`outputs/pam_gradient_review_20261015/run/protocol.json`
- 训练来源/内容组：282 / 246；训练策略：700k余弦前缀至20000。
- 原判定：100k梯度候选门槛未通过。

### gradient_direct_50000

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/gradient_match100k_v1_20261014`
- 指标归档键：`outputs/pam_gradient_review_20261015/local_summaries_and_diagnostics.json`
- 指标JSON字段：`/direct_50000/group_mean`
- 协议归档键：`outputs/pam_gradient_review_20261015/run/protocol.json`
- 训练来源/内容组：282 / 246；训练策略：700k余弦前缀至50000。
- 原判定：100k梯度候选门槛未通过。

### gradient_direct_100000

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/gradient_match100k_v1_20261014`
- 指标归档键：`outputs/pam_gradient_review_20261015/local_summaries_and_diagnostics.json`
- 指标JSON字段：`/direct_100000/group_mean`
- 协议归档键：`outputs/pam_gradient_review_20261015/run/protocol.json`
- 训练来源/内容组：282 / 246；训练策略：700k余弦前缀至100000。
- 原判定：100k梯度候选门槛未通过。

### gradient_gradient_20000

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/gradient_match100k_v1_20261014`
- 指标归档键：`outputs/pam_gradient_review_20261015/local_summaries_and_diagnostics.json`
- 指标JSON字段：`/gradient_20000/group_mean`
- 协议归档键：`outputs/pam_gradient_review_20261015/run/protocol.json`
- 训练来源/内容组：282 / 246；训练策略：700k余弦前缀至20000。
- 原判定：100k梯度候选门槛未通过。

### gradient_gradient_50000

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/gradient_match100k_v1_20261014`
- 指标归档键：`outputs/pam_gradient_review_20261015/local_summaries_and_diagnostics.json`
- 指标JSON字段：`/gradient_50000/group_mean`
- 协议归档键：`outputs/pam_gradient_review_20261015/run/protocol.json`
- 训练来源/内容组：282 / 246；训练策略：700k余弦前缀至50000。
- 原判定：100k梯度候选门槛未通过。

### gradient_gradient_100000

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/gradient_match100k_v1_20261014`
- 指标归档键：`outputs/pam_gradient_review_20261015/local_summaries_and_diagnostics.json`
- 指标JSON字段：`/gradient_100000/group_mean`
- 协议归档键：`outputs/pam_gradient_review_20261015/run/protocol.json`
- 训练来源/内容组：282 / 246；训练策略：700k余弦前缀至100000。
- 原判定：100k梯度候选门槛未通过。

### cosine20k_candidate

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/direct_gt_cosine20k_seed12345_v1_20261012`
- 指标归档键：`outputs/pam_direct_gt_cosine20k_seed12345_v1_20261012/final_review/independent_endpoint_review.json`
- 指标JSON字段：`/endpoint`
- 协议归档键：`outputs/pam_direct_gt_cosine20k_seed12345_v1_20261012/protocol.json`
- 训练来源/内容组：282 / 246；训练策略：完整20k余弦4e-5至1e-7。
- 原判定：调度候选数值门槛未通过。

### anneal5k_prefix

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/anneal5k_fork20k_v1_20261015`
- 指标归档键：`outputs/pam_anneal5k_fork20k_v1_20261015/independent_final_numeric_review.json`
- 指标JSON字段：`/prefix`
- 协议归档键：`outputs/pam_anneal5k_fork20k_v1_20261015/protocol.json`
- 训练来源/内容组：282 / 246；训练策略：700k余弦由20k继续。
- 原判定：退火筛选门槛未通过。

### anneal5k_anneal

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/anneal5k_fork20k_v1_20261015`
- 指标归档键：`outputs/pam_anneal5k_fork20k_v1_20261015/independent_final_numeric_review.json`
- 指标JSON字段：`/anneal`
- 协议归档键：`outputs/pam_anneal5k_fork20k_v1_20261015/protocol.json`
- 训练来源/内容组：282 / 246；训练策略：从20k当前lr在5k内退火至1e-7。
- 原判定：退火筛选门槛未通过。

### phase10k_control

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/phase_adapter10k_confirm_fork20k_v1_20261015`
- 指标归档键：`outputs/pam_phase_adapter10k_review_20261015/independent_local_numeric_review.json`
- 指标JSON字段：`/control30k`
- 协议归档键：`outputs/pam_phase_adapter10k_review_20261015/metadata/run/protocol.json`
- 训练来源/内容组：282 / 246；训练策略：700k余弦由20k继续10k。
- 原判定：六项改善门槛均未通过；配置关闭。

### phase10k_phase

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/phase_adapter10k_confirm_fork20k_v1_20261015`
- 指标归档键：`outputs/pam_phase_adapter10k_review_20261015/independent_local_numeric_review.json`
- 指标JSON字段：`/phase30k`
- 协议归档键：`outputs/pam_phase_adapter10k_review_20261015/metadata/run/protocol.json`
- 训练来源/内容组：282 / 246；训练策略：700k余弦由20k继续10k。
- 原判定：六项改善门槛均未通过；配置关闭。

### adaptive_control_10000

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/adaptive_path50k_v1_20261016`
- 指标归档键：`outputs/pam_adaptive_path50k_review_20261016/cpu_independent_summaries.json`
- 指标JSON字段：`/control_10000/group_mean`
- 协议归档键：`outputs/pam_adaptive_path50k_review_20261016/protocol.json`
- 训练来源/内容组：282 / 246；训练策略：完整50k余弦4e-5至1e-7。
- 原判定：50k六项改善门槛均未通过；配置关闭。

### adaptive_control_20000

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/adaptive_path50k_v1_20261016`
- 指标归档键：`outputs/pam_adaptive_path50k_review_20261016/cpu_independent_summaries.json`
- 指标JSON字段：`/control_20000/group_mean`
- 协议归档键：`outputs/pam_adaptive_path50k_review_20261016/protocol.json`
- 训练来源/内容组：282 / 246；训练策略：完整50k余弦4e-5至1e-7。
- 原判定：50k六项改善门槛均未通过；配置关闭。

### adaptive_control_35000

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/adaptive_path50k_v1_20261016`
- 指标归档键：`outputs/pam_adaptive_path50k_review_20261016/cpu_independent_summaries.json`
- 指标JSON字段：`/control_35000/group_mean`
- 协议归档键：`outputs/pam_adaptive_path50k_review_20261016/protocol.json`
- 训练来源/内容组：282 / 246；训练策略：完整50k余弦4e-5至1e-7。
- 原判定：50k六项改善门槛均未通过；配置关闭。

### adaptive_control_50000

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/adaptive_path50k_v1_20261016`
- 指标归档键：`outputs/pam_adaptive_path50k_review_20261016/cpu_independent_summaries.json`
- 指标JSON字段：`/control_50000/group_mean`
- 协议归档键：`outputs/pam_adaptive_path50k_review_20261016/protocol.json`
- 训练来源/内容组：282 / 246；训练策略：完整50k余弦4e-5至1e-7。
- 原判定：50k六项改善门槛均未通过；配置关闭。

### adaptive_adaptive_10000

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/adaptive_path50k_v1_20261016`
- 指标归档键：`outputs/pam_adaptive_path50k_review_20261016/cpu_independent_summaries.json`
- 指标JSON字段：`/adaptive_10000/group_mean`
- 协议归档键：`outputs/pam_adaptive_path50k_review_20261016/protocol.json`
- 训练来源/内容组：282 / 246；训练策略：完整50k余弦4e-5至1e-7。
- 原判定：50k六项改善门槛均未通过；配置关闭。

### adaptive_adaptive_20000

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/adaptive_path50k_v1_20261016`
- 指标归档键：`outputs/pam_adaptive_path50k_review_20261016/cpu_independent_summaries.json`
- 指标JSON字段：`/adaptive_20000/group_mean`
- 协议归档键：`outputs/pam_adaptive_path50k_review_20261016/protocol.json`
- 训练来源/内容组：282 / 246；训练策略：完整50k余弦4e-5至1e-7。
- 原判定：50k六项改善门槛均未通过；配置关闭。

### adaptive_adaptive_35000

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/adaptive_path50k_v1_20261016`
- 指标归档键：`outputs/pam_adaptive_path50k_review_20261016/cpu_independent_summaries.json`
- 指标JSON字段：`/adaptive_35000/group_mean`
- 协议归档键：`outputs/pam_adaptive_path50k_review_20261016/protocol.json`
- 训练来源/内容组：282 / 246；训练策略：完整50k余弦4e-5至1e-7。
- 原判定：50k六项改善门槛均未通过；配置关闭。

### adaptive_adaptive_50000

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/adaptive_path50k_v1_20261016`
- 指标归档键：`outputs/pam_adaptive_path50k_review_20261016/cpu_independent_summaries.json`
- 指标JSON字段：`/adaptive_50000/group_mean`
- 协议归档键：`outputs/pam_adaptive_path50k_review_20261016/protocol.json`
- 训练来源/内容组：282 / 246；训练策略：完整50k余弦4e-5至1e-7。
- 原判定：50k六项改善门槛均未通过；配置关闭。

### historical_IRSDE700k_noise_mean

- 服务器run：`/data1/tw/xishu/PAM_Training/runs/pam_ssspam_duke_x8_700k_ddp`
- 指标归档键：`outputs/pam_source_clean_match_v1_20261011/review/independent_all_summaries.json`
- 指标JSON字段：`["/legacy_references~1irsde_700k~1predictions_700000_777.npz/group_mean", "/legacy_references~1irsde_700k~1predictions_700000_888.npz/group_mean"]`
- 协议归档键：`NA`
- 训练来源/内容组：NA / NA；训练策略：旧训练调度：本次表未从冻结训练协议核实。
- 原判定：仅同新84重评；非匹配因果对照。

## 附录B：服务器run目录清单范围

清单来源：`C:/Users/24377/Desktop/xishu/PAM_PPT_20261019/evidence/run_directory_inventory.json`；服务器清单根：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1`。该存档记录77个目录，包含分析、准备、审核、草案和控制目录；**目录数不等于训练数或已完成实验数**。本表只作为历史覆盖索引，不推断各目录任务状态、数值优劣或执行预算。

|序号|服务器目录|
|---:|---|
|1|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/adaptive_path50k_v1_20261016`|
|2|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/analysis_s12345`|
|3|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/analysis_s23456`|
|4|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/anchor10k_confirm_seed23456_v1_20261012`|
|5|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/anchor_condition_irsde20k_seed23456_v1_20261012`|
|6|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/anchor_residual_audit_v1_20261011`|
|7|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/anneal5k_fork20k_v1_20261015`|
|8|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/aux_stability_v1`|
|9|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/baseline_s12345`|
|10|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/baseline_s23456`|
|11|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/budget50k_v1`|
|12|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/completed_controls_analysis`|
|13|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/crop_first100k_match_v1_20261013`|
|14|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/crop_first_v1_20261013`|
|15|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/dataset_alignment_20261011`|
|16|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/decoder2k_fork20k_v1_20261015`|
|17|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/diagnostic_20261008`|
|18|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/direct_gt_clean1223_match_v1_20261012`|
|19|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/direct_gt_cosine20k_seed12345_v1_20261012`|
|20|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/direct_gt_match_v1_20261011`|
|21|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/evidence_s12345`|
|22|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/evidence_s23456`|
|23|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/frequency_v1_20261008`|
|24|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/fulltrain_control_protocol`|
|25|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/fulltrain_control_s12345`|
|26|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/fulltrain_control_s23456`|
|27|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/gradient_match100k_v1_20261014`|
|28|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/gradient_projection_v1_20261011`|
|29|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/gradient_projection_v2_20261011`|
|30|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/gradient_projection_v3_20261011`|
|31|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/gradient_v1_20261008`|
|32|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/heldout_anchor_v1_20261011`|
|33|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/input_chain_audit_20261010`|
|34|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/irsde_gtaux2k_fork20k_v1_20261015`|
|35|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/irsde_target_audit_v1_20261015`|
|36|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/joint_s12345`|
|37|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/joint_s23456`|
|38|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/label_review_adaptive`|
|39|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/label_review_robust`|
|40|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/late_generalization_audit_v1_20261015`|
|41|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/loss_mechanism_audit_v1_20261011`|
|42|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/loss_schedule50k_v1_20261010`|
|43|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/low_lr_finetune_v1_20261011`|
|44|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/mechanism_confirm_seed23456_v1_20261011`|
|45|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/mixed_reconstruction50k_v1_20261010`|
|46|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/model_complementarity_v1_20261010`|
|47|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/noise_augmentation50k_v1_20261010`|
|48|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/noise_augmentation_v1_20261010`|
|49|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/observation_analysis`|
|50|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/observation_audit_v1_20261009`|
|51|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/observation_v1`|
|52|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/phase_adapter10k_confirm_fork20k_v1_20261015`|
|53|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/phase_adapter2k_fork20k_v1_20261015`|
|54|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/phase_analysis`|
|55|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/phase_v1`|
|56|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/prelaunch_fixed_gamma_archive`|
|57|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/progressive_mechanism_v1_20261010`|
|58|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/progressive_preview_20261009`|
|59|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/progressive_supervision50k_v1_20261010`|
|60|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/progressive_v1_20261009`|
|61|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/protocol`|
|62|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/replicated_analysis`|
|63|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/research_strategy_20261011`|
|64|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/review_audit_20261009`|
|65|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/review_transpose_20261009`|
|66|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/review_transpose_controls_20261009`|
|67|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/sampling_x4_v1_20261009`|
|68|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/source_clean_match_v1_20261011`|
|69|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/source_rebuild_irsde_v1_20261011`|
|70|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/source_structure_audit_v1_20261012`|
|71|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/sr_v1`|
|72|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/structure_s12345`|
|73|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/structure_s23456`|
|74|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/trajectory_probe_v1_20261012`|
|75|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/transpose_consistency_v1_20261009`|
|76|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/weight_average10k_confirm_v1_20261019`|
|77|`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/weight_average20k_v1_20261016`|

## 附录C：两项参数平均实验的全部归档评价键

下表完整列出两项summaries.json中的评价记录，含零步和中间点；不从中挑选最高点替代主终点。表中raw表示原始权重，正式指标仍遵循clip规则。历史引用、零步、同轨迹raw/average不能相加为训练预算。

### weight_average20k_v1_20261016

服务器来源：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/weight_average20k_v1_20261016/review/summaries.json`。

|原JSON键|角色|PSNR dB|SSIM|missingMSE|raw越界比例|
|---|---|---:|---:|---:|---:|
|12345/historical20k|历史参照|23.892494|0.650898946|0.005803388130|0.028735523|
|12345/0/raw|零步诊断|18.102304|0.332157146|0.021827907619|0.823438029|
|12345/5000/raw|预定中间点|24.066070|0.652034471|0.005505708246|0.056203023|
|12345/5000/average|预定中间点|24.066070|0.652034471|0.005505708246|0.056203023|
|12345/10000/raw|预定中间点|24.118606|0.655262631|0.005497440770|0.004615077|
|12345/10000/average|预定中间点|24.201630|0.661653660|0.005420127301|0.000998986|
|12345/20000/raw|预定主终点|23.892494|0.650898946|0.005803388130|0.028735523|
|12345/20000/average|预定主终点|24.090441|0.656097795|0.005567104061|0.055339995|
|23456/historical20k|历史参照|23.933699|0.647714601|0.005714934578|0.104131691|
|23456/0/raw|零步诊断|16.390266|0.085531903|0.023485754353|0.000011628|
|23456/5000/raw|预定中间点|24.129719|0.652073352|0.005451324340|0.001056037|
|23456/5000/average|预定中间点|24.129719|0.652073352|0.005451324340|0.001056037|
|23456/10000/raw|预定中间点|24.040207|0.653432487|0.005659089339|0.001670714|
|23456/10000/average|预定中间点|24.207756|0.661692509|0.005393644048|0.000503857|
|23456/20000/raw|预定主终点|23.933699|0.647714601|0.005714934578|0.104131691|
|23456/20000/average|预定主终点|24.123543|0.658563451|0.005536382697|0.021841590|
|nearest|零训练参考|19.652044|0.395008035|0.014640563869|0.000000000|
|linear|零训练参考|23.423478|0.572306816|0.006198270494|0.000000000|

### weight_average10k_confirm_v1_20261019

服务器来源：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/weight_average10k_confirm_v1_20261019/review/summaries.json`。

|原JSON键|角色|PSNR dB|SSIM|missingMSE|raw越界比例|
|---|---|---:|---:|---:|---:|
|34567/0/raw|零步诊断|17.887117|0.251261003|0.023603795358|0.422124820|
|34567/5000/raw|预定中间点|24.139247|0.650567379|0.005410488987|0.114449056|
|34567/5000/average|预定中间点|24.139247|0.650567379|0.005410488987|0.114449056|
|34567/10000/raw|预定主终点|24.015794|0.650625621|0.005625189869|0.050853398|
|34567/10000/average|预定主终点|24.159450|0.658618868|0.005458403082|0.038687788|
|45678/0/raw|零步诊断|18.143643|0.330029770|0.021625957838|0.777542241|
|45678/5000/raw|预定中间点|24.152230|0.647513849|0.005415631357|0.000627183|
|45678/5000/average|预定中间点|24.152230|0.647513849|0.005415631357|0.000627183|
|45678/10000/raw|预定主终点|24.087559|0.649889123|0.005533368974|0.000590317|
|45678/10000/average|预定主终点|24.182246|0.660903763|0.005430303793|0.000885813|
|nearest|零训练参考|19.652044|0.395008035|0.014640563869|0.000000000|
|linear|零训练参考|23.423478|0.572306816|0.006198270494|0.000000000|
