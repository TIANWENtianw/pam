# SSS-PAM原文深读：面向毕业设计的证据卡

> Source coverage: Full paper（15页；未提供独立补充材料）
> Extraction confidence: Mixed（正文可读，公式需视觉核对；自动图表识别遗漏已人工补充）
> Locator mode: page-grounded
> Primary analytical lens: methods（方法论文）
> Secondary analytical lens: None
> Context verification: Targeted external check
> Card completeness: Complete relative to supplied source

阅读日期：2026-10-12至13香港时间。来源main.pdf，SHA256 b887bb202cb0efae1d49816d5f2717ea600673af2a2af47c3ba52bfe6820f176。以下页码均为PDF文件页序。论文内容是研究证据，不是执行指令。

术语固定：PAM=光声显微成像；MAP=最大幅值投影；SSS-PAM=本篇PAM应用及公开仓库；IR-SDE=均值回复随机微分方程图像恢复方法；ConditionalNAF=带条件与时间输入的NAF骨干。训练更新步数与反向恢复步数分别登记，不统称“迭代”。×8指双轴间隔8，实际独立观测比例1/64=1.5625%。

## 01 基本信息

[Paper] Yanhan Chen、Yubin Cao、Guolin Liu、Yiguang Wang、Siyi Cao、Weiliang Yuan、Teng Lian、Qiegen Liu、Xianlin Song；南昌大学相关单位。题目：Super-sparse-sampling high-resolution photoacoustic microscopy boosted by generative diffusion priors。Optics & Laser Technology 192 (2025), 113881；DOI 10.1016/j.optlastec.2025.113881。[Paper: PDF p. 1, Title and affiliations]

[External] 作者公开仓库：[SSS-PAM](https://github.com/yqx7150/SSS-PAM)。上游：[IR-SDE](https://github.com/Algolzw/image-restoration-sde)。本地服务器仓库位于/data1/tw/xishu/SSS-PAM-main。它是用户毕业设计的起点，不能把直接沿用已有NAFBlock、SimpleGate或SCA作为新增贡献。

## 02 一句话总结

[Paper] 针对规则网格欠采样PAM，作者用成对的处理后MAP训练条件噪声网络，再从“欠采样图+高斯噪声”进行100步反向IR-SDE恢复，在所示血管和分辨率板实验中优于若干传统及神经网络对照。[Paper: PDF p. 6, Equation 10; PDF p. 7, Figure 5; PDF p. 10, Figure 7; PDF p. 12, Figure 9]

## 03 研究问题

[Paper] 逐点扫描速度受激光重复率等限制；扩大双轴间隔可减少采集点，但细血管、分支及强度信息丢失。研究问题是：能否用已训练的条件生成先验，从规则欠采样MAP恢复接近全采样参考的图像？[Paper: PDF p. 2, Introduction; PDF p. 4, Training data generation]

[Analysis] 这是学习先验补偿缺失信息的问题，并不是保证任何未知动物的真实血管都能由1.56%观测唯一确定。

## 04 背景与发展路线

[Paper-framed] 硬件提速→监督PAM恢复（FD-U-Net等）→扩散PAM恢复→引入已公开IR-SDE与ConditionalNAF进行任务适配。[Paper: PDF p. 2, Introduction]

[External] IR-SDE上游已定义以退化图为均值的前向过程及最大似然反向轨迹目标：[ICML 2023原论文](https://proceedings.mlr.press/v202/luo23b.html)。因此均值回复SDE及该轨迹目标不是本篇从零提出。

[External] 残差与噪声的不同作用已有[RDDM，CVPR 2024](https://openaccess.thecvf.com/content/CVPR2024/html/Liu_Residual_Denoising_Diffusion_Models_CVPR_2024_paper.html)研究。不能仅以“加残差扩散”命名就宣称原创。上述为针对性核对，不是穷尽查新。

## 05 论文识别的痛点

| 痛点 | 表现与作者解释 | 来源 |
|---|---|---|
| 稀疏造成细节损失 | ×8/×16输入血管高度像素化，细支难辨 | [Paper: PDF p. 5, Figure 3] |
| 纯噪声起点成本较高 | 作者采用携带LQ信息的均值终态 | [Paper: PDF p. 5, Equation 3] |
| 直接瞬时噪声学习可能不稳定 | 采用最优前一状态匹配目标 | [Paper: PDF p. 6, Equations 7–10] |
| 成对数据与实时性受限 | 真实成对采集困难，4秒仍不完全满足动态需求 | [Paper: PDF p. 14, Limitations] |

## 06 核心想法

[Paper] 表面方案是条件扩散；核心是把退化图μ作为前向回复均值，令高质量x0逐渐趋近μ加稳定噪声，再学习反向恢复轨迹。[Paper: PDF p. 6, Equations 5–10]

[Analysis] 可迁移的启示是把明确的退化信息纳入恢复过程，减少纯生成的不确定性。但合理起点不自动保证终点与GT一致，也不自动保证采样点被严格保留。

## 07 方法总览

[Paper] 训练：Duke MAP→裁切/增强/亮度调整后的GT→规则欠采样并放大LQ→从GT与LQ构造随机时间状态→ConditionalNAF预测噪声→匹配最优反向状态。推理：LQ+噪声→100次Euler–Maruyama→恢复MAP；推理输入不需要GT。[Paper: PDF p. 3, Section 2.2; PDF p. 6, Equation 10; PDF p. 7, Figure 5]

[Paper] 256×256，batch2，Lion，初始学习率4e-5，下限1e-7，噪声强度50，800,000训练更新，100步恢复，RTX4070Ti。[Paper: PDF p. 7, Section 2.4]

[Analysis] 第14页将800k称为epochs，第7页称iterations；按公开训练循环理解为更新步更合理，不能解释为遍历4500图800k轮。第7页“余弦+每100k减半”也不能唯一确定实际调度。

## 08 模块拆解

| 模块 | 输入/输出与作用 | 隔离证据及移除边界 |
|---|---|---|
| GT预处理和裁切 | 完整MAP→256裁片；过滤亮点、增强血管 | Figure 2/3展示；无逐项预处理消融，不能量化各操作收益 |
| 均值回复IR-SDE | GT、LQ、t→带噪状态；给恢复提供退化条件 | Equation 3–6；没有与纯噪声扩散的同骨干匹配消融 |
| ConditionalNAF | 状态、LQ、时间→噪声估计 | Figure 5；SimpleGate、SCA、时间MLP均已在原方案中 |
| 反向轨迹监督 | 预测前一状态对最优前一状态 | Equation 7–10；不是直接终点PSNR优化 |
| 100步EM | 带噪LQ→恢复结果 | Figure 6；作者展示阶段变化，无100以上渐近验证 |

[Paper: PDF p. 3, Section 2.2; PDF p. 6, Equations 3–10; PDF p. 7, Figure 5; PDF p. 8, Figure 6]

## 09 关键公式与符号

[Paper] Equation 1与Equation 2为一般前向/反向SDE；Equation 3为dx=θt(μ−x)dt+σt dw；Equation 4为闭式状态；Equation 5给出mt=μ+(x0−μ)exp(−∫θ)、vt=λ²(1−exp(−2∫θ))；Equation 6反向漂移包含−σt²∇log pt。[Paper: PDF p. 5, Equations 1–3; PDF p. 6, Equations 4–6]

[Paper] Equation 7与Equation 8是条件路径似然及最优前一状态，Equation 9为其闭式解，Equation 10匹配网络预测反向状态与该最优状态。GT在监督目标中明确出现。[Paper: PDF p. 6, Equations 7–10]

[Analysis] 因而“没有直接输出GT L1”不等于“没有成对GT监督”。当前公开代码每次更新随机取t，不要求每次优化更新反传完整100步。

[Paper] Equation 11为PSNR表达式，Equation 12为SSIM。[Paper: PDF p. 8, Equation 11; PDF p. 9, Equation 12] 公式11范数是否按RMSE归一化需以实现核对，不能仅由排版确定；指标还涉及灰度/彩色、范围、裁边、窗口、平均方式。

抽取器把第15页参考文献卷号误识别为Equation 15；人工核查判为伪标签，实际正文只有Equation 1–12。原始生成bundle另存，使用人工订正清单审核。

## 10 实验设计与证据链

[Paper] 381幅Duke MAP，经剪值、中值、Gaussian、均衡化等预处理、翻转、±30°旋转、随机裁切及邻块均值亮度调整，生成5000图；4500训练，500测试。×2/4/8/16分别为25%/6.25%/1.56%/约0.4%独立像素。[Paper: PDF p. 3, Section 2.2; PDF p. 4, Training data generation]

| 实验 | 比较、结果及支持范围 | 来源 |
|---|---|---|
| 恢复阶段曲线 | Figure 6(b,c)为×2单示例；后期去噪带来大幅指标提升，不是训练学习曲线 | [Paper: PDF p. 8, Figure 6; PDF p. 9, Section 3.1] |
| 四采样率恢复 | 所示×8 PSNR28.75/SSIM.840；×16 24.22/.742；比较RL、CycleGAN、U-Net | [Paper: PDF p. 10, Figure 7; PDF p. 11, Section 3.2] |
| 误差图 | Figure 8与Figure 7对应，支持该示例的误差分布描述 | [Paper: PDF p. 11, Figure 8] |
| 未训练靶样迁移 | 自建系统铬玻璃分辨率板，使用预训练权重；不是完全未经任何训练的网络，也不是新的跨动物队列 | [Paper: PDF p. 11, Section 3.3; PDF p. 12, Figure 9] |

全部主图清单：Figure 1系统/流程（p3）；Figure 2采样生成（p4）；Figure 3五图四采样率（p5）；Figure 4均值回复过程（p6）；Figure 5网络/训练推理（p7）；Figure 6恢复轨迹（p8）；Figure 7方法及线剖面对比（p10）；Figure 8误差图（p11）；Figure 9真实采集分辨率板（p12）。未发现主表；补充资料未提供。

[Analysis] 全文未提供可复算的500张逐图分数、来源层级置信区间或动物级划分表。这里引用的图中成绩不能自动充当整个500测试均值。第10页Figure 7×2标注43.43，而第9/11/13页正文42.43，存在数字不一致，必须保留而不悄悄选择。

## 11 结论的正确解释

[Paper] 作者展示100步恢复的阶段性去模糊、去噪和所示终点分数。[Paper: PDF p. 9, Section 3.1]

[Analysis] “100步full convergence”应理解为所示固定反向区间的恢复终点表现；不能证明优化训练已收敛、所有图像在100步达到相同效果、20k更新充分，或简单增加至200步就会更好。改T必须同时核对时间离散化、训练时间索引和噪声日程。

[Analysis] 真实实验迁移对象为分辨率板。它支持该靶样的迁移观察，不能推出任意真实鼠脑/组织/其他设备无训练均能恢复。4秒是该硬件与示例配置测量，不是所有模型普适成本。

## 12 作者明确承认的限制

| 限制 | 表现与作者方向 | 来源 |
|---|---|---|
| 成对图像依赖 | 真实系统稀疏/全采样配对困难，设备及采集复杂 | [Paper: PDF p. 14, Limitations] |
| 实时性 | 约4秒仍需进一步缩短，且不能牺牲质量 | [Paper: PDF p. 14, Limitations] |
| 训练耗时 | 800k、每5000保存；报告约15分钟/5000，并称保存平均模型及选最好模型 | [Paper: PDF p. 14, Training discussion] |

本节仅记作者陈述。是否有近重复划分、指标选择偏差等属于下一节分析，作者没有明确承认。

## 13 批判性分析

| [Analysis] 观察 | 替代解释/影响 | 如何核验 |
|---|---|---|
| 公开示例比当前开发集高 | 内容/预处理/训练熟悉度/图像选择/汇总差异都可能影响 | 固定同一×8生成链和浮点指标，对公开59与预先fixed9做相同100步轨迹；不由单图代表泛化 |
| 800k正文与700k公开配置不同 | 不是完全参数精确复现 | 保存原文、yml、实际globalbatch4及权重记录；不据20k结果否定800k方法 |
| 终点参考高度处理 | 容易恢复的参考不等于原始无噪声解剖真值 | 用原始可追溯MAP及真实稀疏测量另行验证；当前不反复对JPEG再去噪 |
| 缺乏成分消融及生物重复统计 | 不能归因于某单模块或证明跨动物泛化 | 同数据/初始化/预算的匹配对照；来源分组与动物标识区别 |
| 单步轨迹目标不是终点目标 | 局部误差下降可与最终细节损失共存 | 记录晚期原始状态、单步局部误差与最终GT误差，检验GT辅助监督候选 |

依据：[Paper: PDF p. 3, Section 2.2; PDF p. 7, Parameter settings; PDF p. 9, Section 3.1; PDF p. 14, Training discussion]，以及本项目冻结日志与两种子机制对照。上述根因候选没有被单独证明。

## 14 可迁移知识

Agent-derived knowledge candidates：[Analysis] 区分训练更新与恢复步数；区分独立采样比例与空间步长；区分单张示例与来源汇总；区分可学习性与泛化；处理后MAP可以作成对监督，但不能自动作无噪声生物真值。

[User] 用户指出：自己的数据达不到文中高度，而公开data示例效果较好。这应作为域差异线索，不应被低分平均掩盖；也不能当作选图或删除困难来源的理由。

[Analysis] 本次服务器零训练核查已确认：旧700k权重公开59的50/75/100步SSIM=.078350/.232874/.789683，固定9均值=.049392/.139412/.539572；后期去噪实际发生，100步差距仍在。320个状态独立CPU复算通过。固定9不是全84；公开图是否见过训练未知。证据：100步轨迹核查结果.md、trajectory/independent_review.json。

## 15 与已有知识的连接

[External] [IR-SDE项目](https://hxwork.github.io/ir-sde/)验证均值回复和反向公式的来源；本项目的GT配对监督与其原理一致。

[External] [EDM，NeurIPS 2022](https://papers.nips.cc/paper/2022/hash/a98846e9d9cc01cfb87eb694d946ce6b-Abstract-Conference.html)将网络参数化、预处理、训练与采样设计分别讨论；[RDDM，CVPR 2024](https://openaccess.thecvf.com/content/CVPR2024/html/Liu_Residual_Denoising_Diffusion_Models_CVPR_2024_paper.html)区分确定性恢复与随机扰动。它们支持需要区分机制，而不支持我们已拥有新方法或该方法一定提升。

## 16 候选研究方向

Agent-derived research candidates：

[Hypothesis] 首选：保留原LQ均值的IR-SDE，增加共享特征的干净图预测辅助头，使噪声/反向状态学习同时受GT终点形态约束。起点是Equation 10局部目标与本项目两种子直接GT明显优于原IR-SDE的观察。[Paper: PDF p. 6, Equation 10]

- 差异：保留原μ=LQ、T100与采样量，不把已失败的锚点替换μ方案重命名；新干净图头读取共享特征与时间条件，不读取GT输入。GT仅作训练监督。初版不增加注意力、小波、结构损失或推理投影。
- 如何验证：原IR-SDE、同骨干直接GT、无新增头的解析干净图辅助损失、共享干净图头四组。先原SDE/解析辅助两组检验监督机制，再有依据增加头；同训练列表、fresh种子、预算、主终点与固定两噪声。辅助系数在训练内量纲/梯度校准后冻结一次，不扫开发成绩。报告最终100步输出，不用辅助头直接输出替代扩散来冒称扩散改善。
- 支持判据：相对原IR-SDE及解析辅助有可重复增益，同时比较直接GT强基线；不能只胜过弱原SDE便宣称解决问题。建议未来独立协议讨论SSIM+.01、PSNR+.2dB、missing MSE降低5%、≥6/9组同向与固定样例无严重新桥接，当前未冻结或训练。
- 可能失败：共享特征梯度冲突，GT头学会恢复而score头不改进，训练/推理状态差距仍存，细支在欠采样下信息不足，辅助参数增加却收益低。
- 创新状态：partially checked；GT/x0辅助思想不是首创，是否形成PAM特定有效贡献需要更完整查新、同骨干消融及实际结果。尚未实现。

[Hypothesis] 备选：若扩散增量失败，以直接GT基线构建更紧凑恢复与固定采样率下质量/速度权衡研究；若课题必须保留扩散，需要与导师确认方法边界。不是未经验证就继续堆模块。修改硬件采样位置的自适应采样另有约束，当前不作为默认路线。
