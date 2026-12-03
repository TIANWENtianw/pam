# 首次HQ结构约束：两路匹配5k（2026-11-03）

用户在完成结构目标与训练草案后明确要求“启动新的训练”。本轮授权执行两路各5000，预检各13，共10026次优化更新上限；不自动追加。服务器独立控制器运行，本地关闭不影响任务，但没有本地监测/通知安排。

项目`/data1/tw/xishu/PAM_Training`；本轮run为`runs/pam_vessel_v1/early_profile5k_v1_20261103`，代码`experiments/pam_early_profile5k_v1_20261103`。协议SHA：`79205ac258caff14e8367b79a1b19c6b77cc554ffac4ca0a15e4ad9d6aeeb594f`。控制器PID2954945。

GPU2为control：原I2SB归一化位移MSE＋首次HQ的局部截面灰度MAE；GPU3为contrast：相同MSE＋首次HQ的0.5*(截面灰度MAE＋中心相对两侧对比度误差)。两臂guard均保留真实GT局部像素，不将GT置零。类别先类内平均，再当前存在类别等权。raw训练输出不clip。最终模型仍为I2SB100NFE，标准终点仍是posterior index0，不是直接GT最终模型或中间最优读出。

两路共同继承固定endpoint5k模型、AdamW动量、主采样器与全部随机状态；不重置输出头。来源`i2sb_endpoint5k_v1_20261102/endpoint/checkpoint_5000.pt`，文件SHA`9411dc265d591895298db55a630aab377dbc10db7df70aacff37d358868927db`，模型SHA`e7a92d5a561f9a3c2eaf36c6d18c2e3026e273cb92dd863190d330e5ac638923`。新共同5k余弦lr1e-6到5e-7。旧metadata里的output_head_reset=true为旧helper描述错误，本轮实际及新metadata均为false。

主训练仍是全6768对，开发84、固定26、固定15/sixROI不变。训练侧16结构目标来自13个训练来源；开发12目标只评估，绝不进入训练。每更新额外batch2从这13个训练裁片抽取，每臂10000次辅助裁片曝光；两臂共用预生成完全相同的主/辅助顺序。13裁片重复频繁，存在记忆风险，所以本轮为机制筛查，不能把局部标签当完整血管真值或把重复曝光当独立来源。冻结sampling_plan保存每一步两个顺序摘要。

一次训练侧定标已完成，使用13个训练名字加首名字补齐batch2、共七批。输出头辅助梯度范数匹配基础项0.25倍，control lambda=0.008658941918195336，contrast lambda=0.005689846273853395；没有开发集扫系数，也不是全网络梯度匹配。

控制器依次完成：零更新定标→两臂各13次完整断点恢复预检→release→重新从共同源初始化正式训练。两臂0步都将独立执行原84×777/888、与源模型预测逐像素一致后才正式更新。0步评估数分钟没有训练更新是正常情况，读取子目录evaluated_pairs而非误判卡死。

本次实际核查：两臂各13次完整恢复已通过，初始模型/优化器/调度器/采样器/随机状态完全一致；实测control .67475秒、contrast .68394秒/更新。主训练主体预计约57分钟，含0/1000/5000评估约1–1.5小时。最新核查两worker为2954986/2954989，均在0步888评估，无failure。只读到此快照时不要声称已经开始正式更新，须看最新journal/status。主与辅助全部5000批计划在本地独立重生核对通过，见launch_verification.json。

后续核查更新：两路source_replay.json均已通过原84×777/888逐像素一致性，已正式更新约600/5000（子status每100步记录，读取时control记录500、contrast记录600，journal已分别约597/604次）。损失/梯度有限，无failure，GPU2/3各约6788MiB。旧0步段落仅为历史快照，应以最新queue/status为准；按实测速率剩余训练与评估约1–1.5小时。未重复启动进程。

protocol中training_launched=false为冻结时快照；继承字段optimizer_updates_authorized_this_preparation=0指已经关闭的结构准备阶段。本次用户明确要求启动，两路各5000加预检26的10026上限为当前授权，见state=FROZEN_USER_AUTHORIZED_TRAINING、total_optimizer_update_ceiling、release和queue。已单列protocol_field_clarification.json，不改写冻结协议。

正式评估0/1000/5000，主终点5000；1000仅诊断，不替换失败的5000。保存完整0/1000/5000断点和滚动last、逐图指标和NPZ。逐次intent/completed日志记录每次optimizer执行，严禁重启重复执行。模型/优化器/调度器/主采样器与随机状态须精确恢复；辅助批次由冻结step计划直接索引，无隐藏可变辅助随机状态。

接续先读queue.json、release.json、preflight_control/contrast/result.json、两臂status/train.jsonl、source_replay.json、failure和controller.log。只处理本轮PID，不操作其他任务。SSH失败只代表暂时无法核查。不要重启旧run或自动恢复本轮，故障先保留现场和核对更新日志。

完成后下载冻结协议/输入/代码/定标/采样计划、两臂预检、0/1000/5000预测NPZ与指标/receipt、日志、断点metadata，不必下载巨大权重。独立重算84/26的裁片→来源→内容组等权、两draw平均逐图标量，并核对两个全采样摘要。用已冻结12结构窗口评分，比较绝对对比度误差、profile误差和guard亮误差；原GT/LQ统一尺度检查固定15与六ROI两draw，不能以锐化/亮度增加替代正确细支。

冻结门槛来自protocol.proposed_gates：26 SSIM至少高匹配对照.005、PSNR不降、缺失MSE不增；原84主指标保护；亮线和暗缝绝对对比度误差各降至少5%，对应profile误差不恶化、guard正亮误差不增加；还须固定视觉无新增错误连接。要宣称有竞争力必须保护722k强参考的26/84指标。不同窗口有相关性、全部是重复开发数据，不能据此证明真实解剖恢复或独立生物泛化。

5000完成后停止新增训练并给出独立报告；不因失败扫lambda、改门槛、延长到200k或自动追加种子。不读取500最终测试或封存源MAP。没有设置本地自动任务。
