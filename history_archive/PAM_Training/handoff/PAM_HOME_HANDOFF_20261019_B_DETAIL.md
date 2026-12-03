# PAM回家接续继承文档：B细节分支20k

这份文档让另一台电脑上的Codex无需原聊天记录即可接续。以下进度是2026-10-19T18:47:29.766399+08:00的快照；训练会继续推进，必须以服务器实时文件和进程为准。

## 1. 先明确当前任务和授权

用户需要硕士论文所需的可检验方法创新及可靠性能提升，目前在执行其提供的《PAM稀疏采样恢复下一阶段实验方案》中的B：多尺度上下文与高分辨率细节分支。阶段0已经完成，A密度均衡采样、C血管加权损失暂缓。

用户本轮明确授权原话：**“授权B，上限20013次”**。授权仅覆盖一个seed23456：正式20000次优化更新，预检最多13次。13次预检已全部使用并通过；旧20k/10k训练预算均已关闭，不能合并复用。

- 仅允许空闲物理GPU2/3。本轮GPU2检查时被其他任务占用，已选GPU3；现在GPU3正跑本任务，不是空闲卡。
- 不访问封存500测试，不访问封存来源MAP，不操作GPU0/1或其他用户进程。
- 不扩大预算，不自动第二种子，不自动组合模块、转A/C或进入最终测试。
- 仅安排服务器进程，不设置本地自动化、通知或定时任务。
- 继承后先核查是否已有更新/新run，不得重复启动本轮控制器。

## 2. 连接和必读入口

SSH地址`10.26.37.52`，用户名`momi`；密码由用户另行提供，不写入文档。项目根目录`/data1/tw/xishu/PAM_Training`。

先读以下文件，按服务器最新内容更新判断：

1. `/data1/tw/xishu/PAM_Training/handoff/PAM_CONTINUE_HERE.md`
2. `/data1/tw/xishu/PAM_Training/handoff/CURRENT_STATE.json`
3. `/data1/tw/xishu/PAM_Training/handoff/PAM_B_DETAIL20K_20261019.md`（服务器控制器更新的进度与接续说明）
4. 本文`/data1/tw/xishu/PAM_Training/handoff/PAM_HOME_HANDOFF_20261019_B_DETAIL.md`（固定的详细背景与交付要求）
5. `/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/detail_multiscale20k_B_v1_20261019/protocol.json`、`queue.json`、`budget.json`、`seed23456/status.json`

本轮run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/detail_multiscale20k_B_v1_20261019`。

代码目录：`/data1/tw/xishu/PAM_Training/experiments/pam_detail_multiscale20k_B_v1_20261019`。

服务器Python：`/data1/tw/xishu/.venv/bin/python`。不依赖系统`python`或本地电脑持续连接。

## 3. 写本文时的运行状态

| 项目 | 快照 |
|---|---|
| 控制器状态 | train_running |
| seed / 物理GPU | 23456 / GPU3 |
| 已记录正式训练步 | 500 / 20000（每100步刷新一次） |
| 该训练日志时间 | 2026-10-19T18:46:38.579127+08:00 |
| loss / 梯度范数 | 0.04474874 / 0.85972857 |
| 预算保留总数 | 591 / 20013 |
| 其中预检 / 正式 | 13 / 578 |
| 尚余可保留预算 | 19422 |
| 控制器PID | 887217；启动于2026-10-19 18:38:44服务器显示时间 |
| 训练worker PID | 890570；启动于2026-10-19 18:41:03服务器显示时间 |

已实际核对PID命令为本轮`controller.py`与`study.py --mode train`。PID后续可能结束或被系统复用，务必同时核对命令行和启动时间。最近一次GPU3核查为98%利用率、约10023MiB显存；这是瞬时读数。

预算在每次optimizer.step之前先持久化保留，因此budget可以领先每100步刷新的训练status，队列又是另一时刻快照；小幅不同不代表重复训练。**预算保留量是保守扣账，不是额外授权**。失败或执行不确定的保留步骤仍扣减，不得重置budget或换run名称绕过上限。

目前没有B的20k主终点结果；训练loss下降不能证明SSIM改善。不要从本文推断最终成功。

## 4. 已完成的准备和预检

- 精确冻结6768训练裁片、84开发裁片（13来源、9内容组）、固定9清单及旧model_config。
- 训练/开发GT、LQ、observed共20556个文件逐一SHA256核验；observed等于GT双轴每8像素采样，LQ是observed双轴重复8倍。
- source_id、content_group及decoded_GT在训练与开发间不相交；封存测试没有打开。
- 主干初始参数逐元素匹配原seed23456初始化；RNG、Python RNG、采样器匹配；新增模块独立RNG初始化。
- GPU零初始化检查通过；完整84张开发图在第0步的输出与已保存原基线预测最大绝对差为**0.0**。
- 13次优化预检完成：5个原始状态、4个断点恢复重放更新、4次速度更新。重放2/3/4/5步的完整模型、优化器、调度器、随机状态、采样序列、参数平均状态完全一致；五状态的全张量平均和CPU独立求和一致。
- 新增分支梯度有限且能够收到非零梯度，零初始化的输出头已能更新。正式训练从原始初始化重新开始，未继承预检训练权重。
- 新增6657参数、22个参数张量；总76611586参数、690个参数张量。冻结代码9个文件已与本地上传版本核对哈希。

相关凭据：`data_admission.json`、`architecture_cpu_unit.json`、`zero_architecture_check.json`、`initialization_cpu_check.json`、`zero_eval_release.json`、`preflight_seed23456/result.json`、`local_launch_verification.json`，均在本run。

protocol SHA256：`5a14b2e291059bb4ba7257f04990be85be2eb1ebf6372ed605ab5100edadccfa`。输入和代码绑定分别见`frozen_inputs.json`、`frozen_code.json`、`reference_bindings.json`。不得悄悄修改冻结代码或协议。

## 5. B第一版究竟改了什么

原ConditionalNAF主干及其原输出保持不变。新增LQ的16通道全分辨率分支：3×3输入卷积、两个残差细节块（3×3深度卷积、GELU、1×1的16→32→16映射）。取主干最后两个解码尺度128通道@H/2、64通道@H，分别投影16通道，H/2投影放大2倍。

将细节特征D、两尺度特征C_half/C_full拼接，用48→16的1×1映射加sigmoid门控，融合为`D + gate*(C_half+C_full)/2`；3×3的16→1残差头加到原主干输出。残差头权重和偏置初始均为0。

2倍双线性插值使用与align_corners=False等价的可确定性切片/拼接实现，避免CUDA插值反传的不确定性；CPU前向和反向已与标准实现核对，GPU前向误差低于1e-6，整个优化重放已严格通过。

**只有架构这一主要因素改变**：训练抽样、6768数据、归一化、双轴×8退化、L1、batch2、原Lion（lr4e-5，betas0.9/0.99，weight_decay0）、原700k余弦调度前缀（eta_min1e-7）均不变。新主干初值与采样序列匹配旧seed23456，非从20k训练权重微调。

评价在0/5000/10000/20000保存原始输出和诊断；主终点唯一固定20000。参数平均固定5000:100:20000，共151个状态，FP64累加、FP32平均模型。不得根据中间结果改选5k或10k主结果。训练不加新Hessian、梯度/SSIM损失、新注意力或数据一致性后处理。

## 6. 对照结果与此前结论

主匹配对照是`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/weight_average20k_v1_20261016/seed23456/predictions_20000_average.npz`，并绑定原始初始化、数据及采样序列。

| 已完成实验 | 结果/结论 |
|---|---|
| seed23456 avg20k主基线 | SSIM0.6585634514；MissingMSE0.0055363827；PSNR24.12354274；MAE0.03777874 |
| seed12345 avg20k | SSIM0.6560977949；MissingMSE0.0055671041；旧20k双种子已完整复核关闭 |
| 旧10k新种子34567 | rawSSIM0.6506256207→avg0.6586188683；MissingMSE较raw降低2.9650%，数值单种子通过 |
| 旧10k新种子45678 | rawSSIM0.6498891227→avg0.6609037632；MissingMSE只降低1.8626%，不足2% |
| 旧10k最终结论 | 两种子固定9共六页已实际审核，基础视觉通过；双种子数值门槛失败，20026预算已用完 |

旧10k正式结论：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/weight_average10k_confirm_v1_20261019/final_review.json`。其旧queue/decision中的pending字样是审核前历史快照，不是需要重启的任务。

此前直接GT20k优于同预算原IR-SDE；直接监督延长到100k等既有负实验没有建立新优势。不要按早期报告末尾的“下一步”重新跑已关闭配置。当前仍无已经双种子及独立数据证实的有效新架构创新，B只是新候选。

## 7. 为什么A/C暂缓：阶段0的关键证据

阶段0报告：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/density_stage0_v1_20261019/diagnostic_report.md`。原用户方案DOCX和全部表格、图册保存在同run；该阶段新训练0、模型前向0。

GT阈值0.05、8连通去掉不足8像素小块，按前景占比d固定低<0.25、中0.25–0.40、高≥0.40。开发低/中/高分别20/39/25张；主基线SSIM约0.8083/0.6853/0.5886，MissingMSE约0.001264/0.003376/0.008586。不同层覆盖的内容组不同，不能把三行差值解释为纯密度因果效应。

全开发Spearman=-0.95493，来源内中心化Pearson=-0.85428；12个可作来源内比较的来源均呈负趋势。加入GT均值/标准差协变量后残差相关仍为-0.65298，但均属重复开发集上的描述性关联，不能证明曝光不足或预处理因果。

训练低/中/高组595/1366/4807，高组已占71.03%；直接三组等比例会把高组曝光降到33.33%。训练三分位分组则原均匀抽样已近各1/3，均衡近乎无实际变化。实际查看掩膜发现大片高亮组织被算入高密度、弱细支被漏掉、骨架出现伪多边形；现有代理不适合直接做A的真实血管曝光依据或C的血管监督。

因此目前选B单独筛选。25张高组仍按冻结清单报告，但必须称“高亮度前景占比代理子集”，不称人工标注血管密度组。`clean_accepted`是旧自动代理，不是最终1223张视觉质控白名单。训练图册采用修正后的`train_mask_review_final_page1..4.png`；旧版第四列重复GT的标签已纠正，不能称训练集预测。

## 8. 回家后的分支处理

### 8.1 还在跑

核查本run的实时`queue.json`、`budget.json`、`seed23456/status.json`、`seed23456/train.jsonl`、`train_seed23456.log`，以及PID对应命令。服务器控制器已脱离本地SSH运行，会定期更新CURRENT_STATE和B接续文档。正常运行时无需重新启动，也不需要本地定时任务。

### 8.2 数值完成

控制器完成20k后会自动启动CPU审核，生成：

- `decision.json`、`numeric_result.md`
- `review/independent_numeric_review.json`：重算指标、校验全量采样序列、终点模型和完整参数平均、151状态的确定性探针、预算日记和图像绑定。
- `review/summaries.json`、`review/per_image.json`、`review/additional_metrics.json`（MAE与骨架代理）
- `review/high_proxy_subset.json`、`review/efficiency.json`
- `review/seed23456_fixed9_page1.png`、`page2.png`、`page3.png`

正常终态应为`complete_waiting_independent_visual_review`。**这不是视觉通过，也不是最终有效方法结论**。CPU审核若报错，不得跳过审核直接引用训练时指标。

正式输出权重在`seed23456/checkpoint_20000.pt`和`average_20000.pt`；预测为`predictions_20000_raw.npz`和`predictions_20000_average.npz`。可按同样名称读取0/5k/10k诊断，但不改主终点。

### 8.3 必须完成实际固定9视觉复核

将以上三页图册下载到有图像查看工具的环境，**实际打开全部三页**，核对归档哈希并比较GT/最近邻稀疏输入/原基线avg20k/B raw/B avg/绝对误差（范围0–0.2）。查看主干、弱细支、密集交叉、融合、位置偏移和新伪亮线；不要只检查图册文件存在。

固定9清单：

```text
s081967ce0ad8_new000.png
s1399913cbff2_new000.png
s3b971dd88dfc_new000.png
s4550e3e51f6e_new000.png
s5c412ac191b8_new001.png
s5caf40e2b494_new000.png
s77de150ee39a_new000.png
s82ca6dffb5c7_new001.png
sccc6f0f21022_new005.png
```

每页记录具体观察，明确这是Codex直接看图，不冒充盲法专家解剖审核。视觉通过只说明没有发现严重新伪影，不等于真实血管拓扑验证。

### 8.4 冻结的筛选门槛和后续动作

与同seed原avg20k比较，B的预定avg20k必须同时满足：

1. 全开发集SSIM提高≥0.003，即至少约0.6615634514。
2. MissingMSE降低≥2%，即不超过约0.0054256550。
3. 至少6/9个内容组SSIM提高。
4. 冻结25张高亮度前景占比代理子集SSIM不降低，MissingMSE不增加。
5. 固定9实际视觉不增加明显严重新亮线、错误分支或融合。

所有指标沿用先裁片→来源→内容组→等组平均、[0,1]clip、data_range=1、Gaussian11/sigma1.5 SSIM、未测位置掩膜（除双轴均为8倍数的测量点外）等固定口径。子集来源/内容组覆盖与整体不同，单独报告，不能随意混合平均。

本轮**不启用**“高密度SSIM+0.02”的针对性成功替代门槛，因为该血管掩膜尚未验证。单种子全部通过仍只代表筛选阳性；第二种子和机制/参数量匹配消融需另定有限预算，未授权自动执行。未通过就关闭B-v1，不自动加模块、延长步数或转C。

复核完成后在本run写`final_review.json`和中文结项说明，分开记录CPU审核是否通过、数值门槛、固定9视觉、预算使用、最终单种子筛选结论和局限。保留原`queue.json`/`decision.json`快照并解释其时间，不篡改历史审核。备份后更新canonical接续文件，明确当前是否仍有任务。

### 8.5 如果失败或进程消失

先读`controller_failure.json`、`failure_*.json`、`controller.log`、对应worker日志和budget日记，检查是否仅CPU报告阶段失败。只修复已确认的故障，保留现场和版本记录；不能删除预算账本、重跑完整预检或从头再跑20k。

本run默认不自动恢复。任何优化重试都计入20013；若无法在现有授权内保持预定主终点，先说明具体影响及所需新预算，不能自行突破。仅CPU报告/图册错误可以在不新增优化步、不改评价定义的前提下修复复核，并保留更正收据。

## 9. 本轮完成后给用户的交付

一份简洁中文结果表：原基线avg20k、B raw20k、B avg20k的SSIM、MissingMSE、PSNR、MAE，以及25图代理子集、9组改善数、参数量、显存、训练/推理耗时。主比较必须用预定avg20k对原avg20k，raw只作诊断。

附血管丰富的固定样本对照和至少一个失败例，明确是否过门槛及是否有伪影。报告这是processed MAP模拟恢复、重复使用84开发裁片上的单种子筛选；不宣称真实RF/硬件恢复、独立生物样本泛化或硕士论文创新已经完成。封存500继续关闭。

## 10. 可以直接发送给家里Codex的指令

> 连接10.26.37.52，用户名momi，密码我另行提供。先读取`/data1/tw/xishu/PAM_Training/handoff/PAM_HOME_HANDOFF_20261019_B_DETAIL.md`、`PAM_CONTINUE_HERE.md`和`CURRENT_STATE.json`。接续已授权的B细节分支单种子20k实验，先查实时队列和进程，不重复启动。训练若已完成，完成独立数值审核与三页固定9实际视觉复核，写正式结项并汇总结果表；若仍在跑则保持服务器任务继续。总预算20013含已完成的13次预检，不自动追加第二种子，只用空闲GPU2/3，不访问封存500或封存来源MAP，不设本地自动化或通知。按继承文档中的成功/失败分支处理并更新交接文件。
