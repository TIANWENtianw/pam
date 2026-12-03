# E3 Stage 0 设计审查
2026-11-06。结论：**DESIGN_GO，仅限数据接口与方案可实现性**。H1/H2/H3均未验证；训练未授权，GPU运行准入未完成。当前没有 Stage0 硬阻断。不得把本结论当作 T4/D0/D1 有效或可立即训练的证明。

## 已核验事实与来源
S4 冻结清单现有 Train6768、Dev84 84，GT256×256 uint8，统一 float32/255。Train282来源/246内容组，Dev13来源/9内容组；patch、来源、内容组及GT文件/解码身份跨集无交集。当前原 Train/Dev 清单及8×8采样代码与 P0 哈希一致。复用S4全量核验，本轮仅检查全量元数据及21组真实配对，不重做P0/S4。
O4=GT[::4,::4]、O8=GT[::8,::8]，phase00；4096/1024点，新增3072。两路NN重复展开到256²。GT是冻结的JPEG/几何/强度处理参考；4×4无噪模拟不等于新物理采集或新真值。旧4500和valid额外20张不纳入。

历史 Dev：P75漏掉5715连通候选中的1827（31.97%）获新点支持；弱带2109/6754（31.23%）；1–2px数字片段命中约8.60%→28.75%，仍大量遗漏。固定剖面单峰支持217/223，双峰两侧138/155，峰谷联合131/155。这些是数字代理，不能称真实血管召回率。
真实读取覆盖12个Train内容组和全部9个Dev内容组，105张图；31项CPU测试通过。最初读入前检查因本脚本误用“无头像素哈希”失败，查清S4的shape/dtype前缀哈希后修正；不是原始数据变化。该次仅解码1张GT，未运行单元测试。会话共解码106张次，成功测试105张次。见CPU结果与执行记录。

## 实际复用入口与必须隔离的新接口
下列相对路径均以 /data1/tw/xishu/PAM_NAFNet_DCR 为根；逐文件完整路径、SHA256、只读快照见 evidence/E3_SOURCE_INDEX.csv 和 E3_ADDITIONAL_SOURCE_INDEX.csv。

|入口|核验结果|E3处理|
|---|---|---|
|models/nafnet_arch.py:106、models/__init__.py|单通道NAFNet，width32，enc[1,1,1,28]、middle1、dec[1,1,1,1]|唯一首选，保持原代码；未来隔离封装|
|data/dataset.py:6、data/sampling_operator.py|Pairs要求256²GT/LQ、32²raw_obs，固定stride8校验；字段也不同于S4|不能仅换LQ路径。新role-aware适配器读S4显式O4/O8，CPU参考已实现 scripts/e3_contract.py|
|engine/trainer.py:9/25|旧流程CUDA setup、L1/AdamW/cosine；按Dev最佳SSIM和patience早停|不可直接调用。未来新入口须固定成功更新终点、禁止bestDev选择|
|recovery/amp_retry_v1/amp_engine.py、common.py|有同批次溢出重试，但绑定旧B0配置/状态且含CUDA恢复|只参考事务逻辑，不直接导入旧setup，不算已通过E3运行准入|
|metrics/image_metrics.py:6/14|Raw、data_range1、Gaussian SSIM；Patch→source→内容组|复用纯数值部分；每组都按共同M8评估|
|vessel_evaluation/metrics.py、protocol.json、gt_annotations.json|81固定ROI、223单峰、155双峰，失败资格须保留|冻结坐标/规则；不重新挑线，解剖核验仍待人工|
|experiments/e1_residual_feasibility_20261105/e1_evaluate.py|固定暗区、全线Profile MAE及失败记录|复用定义，不执行旧推理；双尺度HF为本次新增评价定义，尚无结果|

历史B0为50k余弦计划中执行到22k早停、Dev选择12k最佳，并非固定12k训练方案。新T4必须配新B8，同初始参数、批次序列及12k固定终点，历史12k仅R8参考。
历史Raw同口径：B0 PSNR24.136204/SSIM0.653920/MissingMSE0.005463854，IR-SDE22.791637/0.579717/0.007607665（E1 evaluation_summary.json）。IR两随机种子先计算标量再平均，不平均图像。冻结基线见 B0_formal_50k_seed12345_20261104/segments/amp_retry_v1/final_results/history/irsde722k/inference_receipt.json；其权重路径 spatial_frequency_dp4_200k_v1_20261028/joint/checkpoint_20000.pt 对应累计722k，本轮未打开权重或预测数组。

## 唯一推荐网络与成本
NAFNet-B0，17,110,753参数；由源码逐层静态计算，并与原initialization.json独立收据一致，未实例化完整模型。输入/输出N×1×256×256。encoder输出(N,32,256,256)、(N,64,128,128)、(N,128,64,64)、(N,256,32,32)，middle(N,512,16,16)。padding到16倍数再裁回，本数据无额外padding。
NAFBlock含全局平均通道注意力，形式感受野为全图；不能标为纯局部固定窗口。静态卷积15.881 GMAC/256²图，不含归一化等算子。参数65.27MiB FP32；学生参数/梯度/Adam矩下界261.09MiB，蒸馏另加教师65.27MiB；不是峰值显存。特征尺度相同不保证语义对齐，因此首轮feature损失=0、无适配器/新增mask/rate通道。
未优先扩散教师：旧IR-SDE约76.60M参数、100步反演、随机输出且现有GT保真较弱，增加目标噪声和变量；并无证据证明它是更好教师。首轮同构直接监督最便于检验输入密度这一因素。

## 假设、风险与历史阴性证据
H1仅由T4对B8检验；H2由D0对B8检验；H3由D1对D0检验。新增观测不能在8×8推理时调用；同GT模拟4×4不增加标签信息。普通输出蒸馏在教师=GT时与GT监督重复，因此采用归一化混合，避免把损失整体放大误当知识增益。D1可能只是空间重加权；若要声称教师知识特异作用，还需条件性G1同权重GT控制。
D1默认不用训练内教师GT误差作可信度，改用无GT的转置一致性代理。它可能“稳定地犯错”，不能称校准置信度。含GT误差的备选必须5折Train来源/内容并集连通隔离OOF，额外60k教师更新；默认不启用。
已读历史：observation_condition2k_v1_20261105/EXPERIMENT_FINAL_REPORT.md明确未通过筛查；decoder_attention20k_v1_20261103和clean_fidelity2k_v1_20261104的independent_final_review.json均numeric_gate_pass=false；E1候选和同容量头各2k未过门槛（candidate SSIM0.653171、仅1/9组改善）。不能换名重跑条件编码、HQ端点/Hessian/梯度或残差头。E3首先测试新增输入观测，再测试冻结教师训练偏置，机制不同但有效性未知，不能宣称新颖性已成立。
E2服务器最新PREPARATION_STATUS为PREPARED_NOT_STARTED、user_hold=true、0更新；较早本地BLOCKED_PRELAUNCH状态已被工程准备记录更新，未产生训练证据，本轮未启动或替代E2。

## 结论与边界
数据支持全部Train构造4×4教师输入，Dev仍只用于评价，学生推理接口仅O8。Stage0所需审查、参考接口、最小CPU测试及六份交付已完成。未来生产训练器、固定终点/恢复事务、AMP和实际显存/吞吐仍需独立实现/准入，这些不属于已完成的GPU验证。
最小顺序为B8/T4配对24k候选更新；H1不通过立即停；之后依次D0、D1，每路12k，所有预算只是草案。预登记数值须训练前人工审核（任务书第6节明确要求），本轮不申请或释放训练。Dev反复用于历史研究，9内容组不是动物重复，后续结果也只是开发证据。
