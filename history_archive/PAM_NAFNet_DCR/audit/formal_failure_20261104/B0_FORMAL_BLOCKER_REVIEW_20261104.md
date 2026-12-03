# NAFNet-B0 正式实验：停训核查与继承说明

核查时间（UTC）：2026-11-04T09:12:53.253167+00:00。

## 当前结论

**B0 尚未完成。已有一次正式训练，成功更新2518次后，在第2519次尝试因AMP缩放梯度溢出而退出。没有重复启动，也没有把阶段结果写成最终B0结论。**

本轮仅做审计、失败批次的梯度诊断和已保存预测的指标补算，优化更新次数为0。按照用户正式指令“如果发现数据错误、泄漏、采样不一致或环境异常，立即停止正式训练并报告”，保持正式训练停止，不设置自动重启。

本项目：`/data1/tw/xishu/PAM_NAFNet_DCR`，标准NAFNet直接监督B0。旧项目`/data1/tw/xishu/PAM_Training`是扩散实验；本次没有修改旧项目、追加扩散训练或开发创新模块。封存500及封存MAP均未访问；未启动第二种子；未扩大50,000次成功更新上限。

## 唯一现有正式实验与目录差异

- 实际已有正式实验：`/data1/tw/xishu/PAM_NAFNet_DCR/runs/B0_formal_50k_seed12345_20261104`。
- 用户本次指令要求的名称：`runs/nafnet_b0_formal_20261104/`。
- 实际目录命名与要求有差异，已明确记录。保留已有实验及其完整路径，不改名、不覆盖、不另建同配置正式训练。
- `latest.pt`、`best_dev.pt`均为2000步；与receipt校验一致。
- 2000步latest.pt SHA256：`7ad5428dcac067911b766bd78642ea1b9ef031b409862ff25f0cafcf51833ac1`；best_dev.pt另见checkpoint_manifest.json，二者均匹配各自receipt。
- 最后成功更新为2518；第2519次尝试尚未执行optimizer.step或scheduler.step。
- 2518次成功更新中有518次晚于最新有效checkpoint，不能静默退回2000步重跑。
- `failure_snapshot_unsafe.pt`是失败现场，模型参数、AdamW状态均有限，优化器内部步数均为2518，scheduler.last_epoch为2518；但采样器已经取过失败批次。**它不是已验证的正式恢复点，不能直接作为resume输入。**
- 原`PROJECT_STATE.json`仍写“已启动”，README仍写“待确认”，均已保留备份并改为当前停止状态。原run的failure/status/receipt/checkpoint及冻结代码不改写。

## 已复核通过的基础条件

已完整阅读用户列出的10份项目资料及本地`PAM_训练结果汇总_20261104.md`。

1. Train6768 / Dev84；当前清单有Train282个source、246个内容组，Dev13个source、9个内容组。
2. 重新实际读取全部6852组GT/LQ/32×32观测，校验文件SHA、维度、uint8/255读入、严格配对；各split内部GT解码内容无重复，Train/Dev sample、source、内容组及GT文件哈希隔离。
3. 每张256×256 GT的真实观测为`GT[::8, ::8]`，phase(0,0)，1024个观测点，采样率1/64；LQ严格为观测最近邻重复8倍，Mask位置一致。在线无新增增强；现有离线增强先作用于GT，再生成对应观测/LQ。
4. 标准单输入NAFNet，输入/输出各1通道，width32，中间1块，encoder[1,1,1,28]、decoder[1,1,1,1]，17,110,753参数；保留官方架构来源记录及文件哈希。
5. 正式初始化记录为seed12345、step0、优化器state为空、checkpoint_loaded=false；没有使用过拟合实验或旧扩散模型权重。
6. 逐条重放2518条训练样本日志，均与seed+101的有放回batch2采样序列一致，并定位第2519次失败批次。
7. 对1000、2000步全部84张已保存预测重新计算原有指标，与原metrics.json一致，最大差异为0。

边界：内容组来自现有检测/记录，不能宣称按独立动物隔离；GT为上游处理过的二维图像，当前审计不能反推出原始物理信号的绝对标定。Dev84及Fixed26都是已有开发数据，不能当独立测试集。

## 冻结训练协议

配置见`config_snapshot.yaml`（复制自现有正式run），依赖见`environment.txt`；完整原始证据见`run_evidence_snapshot.json`。

| 项目 | 实际设置 |
| --- | --- |
| 监督 | 原始输出全图L1；无额外损失、无DC投影 |
| Optimizer | AdamW，lr2e-4，betas=(0.9,0.9)，weight_decay=0 |
| 调度 | CosineAnnealingLR，最小lr1e-6，上限50,000次成功更新 |
| Batch / AMP | 2 / 开启，GradScaler初始scale65536、增长间隔2000 |
| 梯度裁剪 | 先unscale，再clip_grad_norm，max_norm=1 |
| Seed | 12345；采样器seed12446；有放回采样 |
| 验证 / 早停 | 每1000次成功更新验证；连续10次raw group SSIM无严格改善则停 |
| 模型选择 | Dev84 raw group SSIM，Patch→Source→Content Group逐层等权 |
| GPU | 原正式run使用物理GPU2；本轮梯度诊断使用GPU2；未使用GPU0/1 |

betas、weight_decay、梯度裁剪等来自实际代码，未用PyTorch默认值替代。审计期间没有静默更改推荐配置、已冻结代码或模型结构。

## 失败原因：可复现的AMP数值溢出

逐批日志显示scale在第2000次成功更新后从65536增长到131072。失败现场模型与AdamW动量均为有限值。

在同一2518步现场模型、同一失败批次上仅执行前向/反向，不创建或更新优化器：

| 诊断模式 | L1 | 非有限梯度参数数 | 梯度L2范数 |
| --- | --- | --- | --- |
| AMP，scale131072 | 0.0184613913 | 1（ending.bias） | 非有限 |
| AMP，scale65536 | 0.0184613913 | 0 | 1.78018414 |
| FP32，scale1 | 0.0184671376 | 0 | 1.78055683 |

这支持失败由缩放后的FP16梯度溢出触发，而不是该批数据的FP32损失或梯度本身非有限。不能据此推断所有后续批次已安全。

代码已正确先unscale再裁剪；问题是`error_if_nonfinite=True`在`GradScaler.step/update`前抛错，阻断正常缩放回退；另一个guard也把AMP正常跳过更新视为致命异常。PyTorch官方说明正常流程会在非有限梯度时跳过optimizer更新并下调scale：[PyTorch 2.6 AMP examples](https://docs.pytorch.org/docs/2.6/notes/amp_examples.html)。

## 已有中期结果（不是最终B0）

以下均为Dev84、13个source、9个内容组等权结果。模型选择仍为raw group SSIM；clip结果单列，不替换raw。Linear使用同一观测坐标的双线性插值，边界最近值延拓。

| 模型/节点 | Raw PSNR | Raw SSIM | Raw L1/MAE | Raw Missing MSE | Raw Observed MSE | Raw Gradient MSE | Clip PSNR | Clip SSIM | 越界比例 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B0 1000步（中期） | 23.712449 | 0.611848 | 0.04058145 | 0.00590306667 | 5.0122774e-06 | 0.0014336642 | 23.717695 | 0.622714 | 15.6548% |
| B0 2000步（中期） | 23.812490 | 0.632013 | 0.03966710 | 0.00578694452 | 1.85703968e-05 | 0.00141387015 | 23.815987 | 0.635378 | 9.0139% |
| Linear（坐标对齐） | 23.423478 | 0.572307 | 0.04470527 | 0.00619827049 | 0 | 0.00147432784 | 23.423478 | 0.572307 | 0.0000% |


完整raw/clip L1、MAE、MSE、PSNR、SSIM、Missing/Observed MSE、Gradient MSE与越界比例见`interim_metrics.csv`；各节点逐patch/source/group明细均保留。1000/2000步平均训练L1见`validation_log.csv`；每次成功更新、对应学习率见`training_log.csv`。

原冻结评估脚本缺少用户要求的Gradient MSE。本轮以独立补算脚本补齐两个已保存节点和Linear的该指标，**没有修改已冻结评估代码或改变checkpoint选择规则**。定义：对float64的pred−GT分别做水平/垂直一阶差分，拼接所有有效差分后取平方均值，无padding；raw与clip分别计算。后续每1000步的评估仍需接入该项并保留版本记录。

不能仅凭当前SSIM、Gradient MSE或2000步结果判断弱细支是否恢复、密集血管是否分离、是否存在错误连接；也不能拿这些数字直接对比旧模型历史clip报告而宣称领先。

## 恢复前必须解决的问题（未执行恢复）

1. 单独版本化AMP工程修复，不改网络、L1、seed、lr或预算：有限损失但缩放梯度溢出时降低scale，并对**同一批次**有限重试；跳过时不得推进optimizer、scheduler、成功更新计数，也不得重新抽样丢掉该批。FP32仍非有限、参数/动量非有限、重复溢出等真实异常继续停止并保留现场。
2. 完整核对失败现场checkpoint的模型、优化器、scheduler、scaler、采样器及Python/NumPy/Torch/CUDA RNG；失败批次前后状态要分别标明。当前快照采样器位于取过2519批次之后，且不含GradScaler每优化器的内部stage，不能不经验证直接加载续训。
3. 若从失败现场恢复，必须先验证回到失败批次前的采样状态、scaler合法初始化/回退、失败批次不丢失且2518次成功更新不重复；恢复点另存、哈希、记录转换脚本和验证证据。若选择回退2000步，必须明确518次已发生更新及重放对预算/复现的影响，不能静默覆盖日志。
4. 扩展工程验证覆盖AMP溢出回退、同一批重试、完整断点恢复与停止计数；此前仅单步AMP有限性检查不足以验证本次路径。
5. 记录工程版本差异与恢复分段，只继续现有这一份B0。总成功更新仍不超过50,000，不另开种子、不搜索超参数、不开始创新模块。

## B0完成前仍待交付

- 修复并验证恢复后，完成现有单次正式训练或预设早停；当前2500余步不替代该任务。
- 保留原有固定ROI清单；统一生成GT、LQ、Linear、B0与误差图，同一显示范围，无锐化/局部对比增强。检查弱细支遗漏/断裂、密集血管融合/宽化、暗间隙及错误连接、强度与背景保真；列出成功与失败案例，不能只按SSIM选展示图。
- 在相同84输入/GT、归一化、后处理、指标代码和聚合规则下重评可访问的D4与722k，只进行推理，不重训扩散。确定性B0不套777/888；旧扩散随机推理协议要明确披露。当前尚未完成这项统一重评。
- 最终报告、完整曲线、best-checkpoint、分组指标和视觉解释完成后，再讨论创新方向。当前不生成或声称已完成FINAL_REPORT.md。

## 文件索引与回家继承

从本文件继续：`/data1/tw/xishu/PAM_NAFNet_DCR/audit/B0_FORMAL_BLOCKER_REVIEW_20261104.md`。

机器可读状态：`/data1/tw/xishu/PAM_NAFNet_DCR/PROJECT_STATE.json`。

审计证据目录：`/data1/tw/xishu/PAM_NAFNet_DCR/audit/formal_failure_20261104`；包含audit_result.json、audit_failure.py、supplement_interim.py、supplement_protocol.json、interim_metrics.csv/json、逐图/逐source/逐group CSV、training_log.csv、validation_log.csv、config_snapshot.yaml、environment.txt、checkpoint_manifest.json及run_evidence_snapshot.json。

可以交给下一台Codex的指令：

> 连接服务器后，先读PAM_NAFNet_DCR/PROJECT_STATE.json及audit/B0_FORMAL_BLOCKER_REVIEW_20261104.md。已有唯一正式B0在2518次成功更新后AMP溢出停止；不要重新从头启动，也不要盲用latest回滚或直接加载unsafe现场。先完成文档列出的AMP工程修复与完整恢复核验，再按用户原先授权的同一次B0、seed12345、50k上限/10次验证早停条件继续。PAM_Training保持旧扩散项目身份且不写入；不访问封存500/MAP、不扩预算、不加种子、不开发创新模块。最终评价除SSIM外必须审核弱细支遗漏、密集血管融合和错误连接。
