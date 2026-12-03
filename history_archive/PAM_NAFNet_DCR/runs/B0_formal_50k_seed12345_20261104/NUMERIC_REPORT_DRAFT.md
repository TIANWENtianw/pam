# NAFNet-B0 正式训练结果（视觉复核尚未完成）

**训练已结束；本文件为自动导出的数值报告，不能代替独立视觉结构复核。**

唯一实验：/data1/tw/xishu/PAM_NAFNet_DCR/runs/B0_formal_50k_seed12345_20261104。本次保留原2518次更新，从经证明的安全恢复点继续至22000步；停止原因early_stop_10_no_improvement。模型选择仍为Dev84 raw group SSIM，最佳12000步，SHA256 `c764f794a44f1a14f45dafd429c48aa25a7aa48708d0d9480a28dd40b83a7fc0`。

## AMP问题与恢复证据

原scale131072导致ending.bias梯度溢出；旧guard在GradScaler正常回退前报错。独立版本只修复数值工程流程：非有限梯度不裁剪，由step跳过优化、update降低scale，同一批最多3次回退；只在成功时推进scheduler/global_step。模型、L1、数据、AdamW(.9,.9)、seed12345、初始lr2e-4、最小lr1e-6、batch2、50k上限均不变。

方案A保留2518步模型/AdamW/scheduler，采样器seed12446逐条核对日志后回到失败批次前。合法scale65536、growth tracker0来自真实overflow backoff，非猜测。A/B/C/D和3次回退边界测试通过；完整恢复及下一更新逐字段bit-exact。正式第2519结果再次与工程测试一致。工程副本测试2次更新不纳入正式轨迹；正式日志从1到22000连续无重复。代码差异、哈希、scaler机制和原checkpoint备份见recovery/amp_retry_v1。

## 数据、模型与配置

Train6768，Dev84（13来源/9内容组）。phase00x8，GT[::8,::8]，1/64观测，LQ最近邻重复；配对、mask和source/group隔离已审计。GT为上游处理图像，动物身份独立性和绝对物理标定未证明；开发数据不能作为独立测试。

标准单通道NAFNet，width32，encoder[1,1,1,28]，decoder[1,1,1,1]，middle1，17,110,753参数，从头初始化。L1，AdamW betas(.9,.9)/wd0，AMP，clip1，CosineAnnealingLR；每1000次成功更新验证，10次连续无改善早停。完整配置、依赖、每步学习率、训练/验证损失、曲线、逐图/source/group指标均在final_results。

## 数值结果

所有方法均为同84张GT/LQ、相同raw/clip代码、Patch→Source→Group逐层等权。完整Missing/Observed MSE、Gradient MSE、越界比例等见metrics.csv。L1与MAE为同一逐图定义。

| 方法 | 节点 | Raw PSNR | Raw SSIM | Raw MAE | Raw Gradient MSE | Clip SSIM |
|---|---:|---:|---:|---:|---:|---:|
| NAFNet-B0 | 12000 | 24.136204 | 0.653920 | 0.03814544 | 0.00137661936 | 0.654038 |
| Linear | 0 | 23.423478 | 0.572307 | 0.04470527 | 0.00147432784 | 0.572307 |
| irsde722k | 722000 | 22.791637 | 0.579717 | 0.04620509 | 0.00190252011 | 0.581522 |


## 历史比较的边界

历史重评状态：[{"method": "d4_raw", "state": "not_evaluated_successfully", "error": "Historical inference failed; see d4_raw.log"}, {"method": "d4_average", "state": "not_evaluated_successfully", "error": "Historical inference failed; see d4_average.log"}, {"method": "irsde722k", "state": "inference_and_uniform_evaluation_complete", "receipt": "/data1/tw/xishu/PAM_NAFNet_DCR/runs/B0_formal_50k_seed12345_20261104/segments/amp_retry_v1/final_results/history/irsde722k/inference_receipt.json"}]。

D4是76.60M ConditionalNAFNet在固定时间1直接GT监督，raw50k与40k:100:50k的101参数均值分列；不是本标准17.11M模型的匹配消融。722k是累积700k+2k频谱+20k终点约束，100EM随机链，draw777/888逐图指标平均；不是原始论文未改配置，也不是把两张预测取平均。B0确定性推理一次。不同预算、目标、模型宽度和权重平均语义均需披露；不得因统一指标就宣称严格预算匹配。

## 血管结构复核（待完成）

固定ROI清单未移动，visual_review_checklist.csv包含全部81处；全部84张图和ROI图使用统一灰度[0,1]、raw误差[0,.2]、最近邻显示，无锐化或局部增强。图像导出状态：{"state": "generated_pending_independent_visual_review", "figures": 59, "automatic_hard_checks_passed": true, "independent_visual_review_complete": false}。

必须逐图填写：弱细支遗漏/断裂、分叉及假血管；密集区融合/宽化/暗间隙填平；侧支与主干错误连接；亮点伪血管、亮度过冲和背景增强。当前不以SSIM、Gradient MSE或自动排序替代这些判读；成功和失败样本须补充具体ID/坐标后才能形成完整结论。

## 局限与后续

单种子、反复使用开发集、二维已处理GT及稀疏观测的不可辨识性限制结论。结构复核与历史推理若未成功，应先补齐；B0完整归档后再依证据讨论下一阶段。没有开发创新模块，没有修改旧扩散工程，没有访问封存500/MAP，没有追加种子或扩大训练预算。
