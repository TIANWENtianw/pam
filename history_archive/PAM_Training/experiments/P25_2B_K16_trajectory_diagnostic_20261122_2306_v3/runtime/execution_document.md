P25.2-B：K16 逆向采样轨迹诊断与微血管结构演化分析
Codex 执行文档｜V1.0｜2026-11-22
当前状态：CPU 只读审计待执行；所有 GPU 轨迹任务均须另行授权
一、任务定位与 P25.2-A 结论
本任务承接 P25.2-A。P25.2-A 已完成 39 个 source_group 的配对后处理复核，训练更新、模型 forward、反向传播和 GPU 使用均为 0。统一 Clip[0,1] 后，E-A 至 E-F 的未观测区 MAE 排序未改变，六组模型仍全部落后于同规则 B0；E-A 是六组中最接近 B0 的模型，但其未观测区 MAE、强梯度区 MAE、SSIM 和 GT 邻域外高梯度候选仍明显差于 B0。
P25.2-A 的结果说明：统一 Clip 只能缩小一部分像素误差，不能解释模型与 B0 的主要差距，也没有证明微血管结构真实性得到改善。因此，下一步不增加训练量，而是观察 K16 逆向采样链内部的数值演化，定位误差和结构代理异常在哪些阶段出现。
P25.2-A 关键结果（Raw 分支统一 Clip 后） | B0 | E-A
未观测区 MAE ↓ | 0.01908800 | 0.02622059
强梯度未观测区 MAE ↓ | 0.04841454 | 0.05615425
未观测区 SSIM ↑ | 0.894468 | 0.819407
GT 邻域外新增高梯度候选 / patch ↓ | 122.103 | 641.923

本轮核心问题：K16 逆向过程中，状态尺度、模型预测、OU/score 转换、逆向漂移、随机扩散或观测条件注入，究竟哪一环节与最终恢复误差及结构代理异常相关？本轮只做机制诊断，不预设根因，不修改算法。
二、研究目标与可回答的问题
复核实际 E1 K16 推理入口、配置、OU schedule、时间网格、模型输出参数化、初态、观测条件和末端处理，确保诊断对象与已经完成的 E1 完全一致。
在不改变原始数学运算顺序和随机调用顺序的前提下，记录每个实际逆向子步的状态与更新分项统计。
观察残差/状态尺度是否随逆向时间持续增长，定位增长开始的区间及其与模型输出、漂移项、随机项的关系。
比较六份冻结 Checkpoint 在相同样本、相同初态、相同观测和配对随机流下的轨迹差异。
将轨迹数值变化与最终图像域指标、观测一致性和冻结结构代理指标联系起来，但不把中间潜变量直接当作图像。
形成根因假设矩阵，为 P25.3 的单一机制改进提供证据。
本轮不试图通过调节 K16 步数、OU schedule、噪声强度、终端先验、clipping 或结构阈值让结果变好。只有先证明当前实现与冻结定义一致，才讨论算法改进。
三、实验范围与硬性边界
项目 | 本轮规定
模型 | E-A、E-B、E-C、E-D、E-E、E-F 六份冻结 Checkpoint
样本 | 从既有 E1 的 39 张 Main Pilot patch 中分层选择 12 张
轨迹数 | 12 张 × 6 模型 = 72 条 instrumented K16 轨迹
GPU | 计划最多使用 4 张卡，采用独立 inference worker，不使用 DDP
GPU 预算上限 | 全阶段合计不超过 3.0 GPU-hours；该值是硬上限，不是实测耗时承诺
训练更新 | 0；不创建 optimizer，不执行 backward / optimizer.step
权重与代码 | 只读；不得覆盖 Checkpoint、E1 输出、历史配置或原始数据
完整验证 | 不运行 897 Main 全量，不运行 39 Monitor，不启动 E2
输出 | CSV、JSON、Markdown；不生成图集、PDF、绘图脚本或大型 dense trajectory 缓存

本轮仅使用 E1 已经完成的 39 张 Main Pilot 样本作为抽样框。不得从 Monitor 补样，不得根据模型输出、最终指标或视觉效果挑选样本。P25.2-B 不是重新执行 39×6 的完整 E1，也不是新一轮训练。
四、输入资产与冻结身份
以下六份 Checkpoint 的路径与 SHA-256 来自 P25.1-R4C-E1 冻结验证计划。Codex 必须从服务器现存完整性清单再次读取并复核，不得只相信本文中的路径或哈希。
编号 | 来源 | Checkpoint 相对路径 | SHA-256
E-A | R4C-D Scratch 10K | P25_1R4C_D_paired_20261120/scratch/update_10000/checkpoint.pt | 2c09b9e9fb78dd616cfa6c7c5f4c904a664c9e5a892b1be9839e4194d3a1d352
E-B | R4C-D Synthetic Pretrained 10K | P25_1R4C_D_paired_20261120/synthetic_pretrained/update_10000/checkpoint.pt | 5b7b26c92bea3a54a06322fa8a6441f0130021ec15fc5fc9365762d4b7c6544b
E-C | F-A Scratch + baseline 5K | P25_1R4C_F_dc_consistency_paired_20261121/.../F-A/update_05000/checkpoint.pt | 18868ab41f6bea758fa52f3a8cccbf4b1bd84332122bd084fb50c32efd135eed
E-D | F-B Scratch + DC 5K | P25_1R4C_F_dc_consistency_paired_20261121/.../F-B/update_05000/checkpoint.pt | 350a14e0ee2e4db0f6c420082375dafa93adcd5f8f659c07c8d8fa843bd0f199
E-E | F-C Pretrained + baseline 5K | P25_1R4C_F_dc_consistency_paired_20261121/.../F-C/update_05000/checkpoint.pt | b65dabede6e4a40886b8d8d41e0df0445c8ad7b8fd9eee9f21d6a33666aaacb6
E-F | F-D Pretrained + DC 5K | P25_1R4C_F_dc_consistency_paired_20261121/.../F-D/update_05000/checkpoint.pt | 2128444882c63501a74213336f051d16dc0efc2edceede6b8e0e76bddc095bae

完整绝对路径以原始 `checkpoint_and_training_integrity.json` 及 P25.1-R4C-E1 清单为准。上表中 E-C 至 E-F 的 `...` 是路径缩写，不可直接拼接成程序路径。
主要输入位置：E1 结果目录 `/data1/tw/xishu/PAM_Training/experiments/P25_1R4C_E1_K16_six_checkpoint_eval_20261122/E1_pilot_v1`；E0 冻结审计目录 `/data1/tw/xishu/PAM_Training/experiments/P25_1R4C_E1_K16_six_checkpoint_eval_20261122`；P25.2-A 审计目录 `/data1/tw/xishu/PAM_Training/experiments/P25_2A_E1_output_scale_structure_review_20261122_v1`。这些路径用于定位来源，不授权修改其中任何文件。
核对六份 Checkpoint 的 SHA-256、文件大小、strict load、missing/unexpected keys。
核实 EMA / 非 EMA 参数约定；六组必须使用与 E1 完全相同的权重选择约定。约定不清楚即 BLOCKED。
核对 E1 实际 K16 入口、配置、OU schedule、预处理、Mask / measurement operator、随机性策略、输出尺度和后处理的 SHA-256。
核对每个 E1 sample ID、source_group、GT、64×64 观测值、256×256 LQ4、phase00 4×4 Mask 的配对关系。
核对 E1 原始输出、噪声 seed / RNG 状态 / noise manifest 是否足以复现初态与逐步随机流。
关键防混淆要求：旧的 P25.1-R ResidualPrior Checkpoint 100 根因审计材料中出现过的固定样本、100×16 时间网格、1600 子步、特定初始状态 SHA、std/ratio 停止阈值等，属于另一轮实验。不得直接套用到本轮 R4C-E1；只有从本轮 E1 实际冻结代码与配置逐项验证后，才能引用相同数值。
五、阶段 A：CPU 只读代码与公式审计（可先执行）
A1. 锁定实际执行版本
定位此前 E1 实际调用的 K16 推理入口、采样器函数、模型 wrapper、OU clock / SDE 实现和配置加载路径。
对实际执行文件逐一记录绝对路径、函数名、SHA-256、调用关系和源代码行范围。
区分当前工作目录中的同名文件、历史备份、runtime 副本和真正被 E1 调用的执行版本；以 E1 运行 manifest / checkpoint 内代码清单 / 执行日志为证据。
记录模型 eval/train 状态、autocast / dtype、device、batch、padding、边界处理、输出反归一化和末端投影。
A2. K16 时间网格与实际子步审计
不得仅凭“K16”名称推断采样步数、区间数或时间网格。必须从本轮 E1 真实入口和冻结配置提取：物理 interval 数、每个 interval 的 substep 数、总 NFE、tau 节点、model_time 映射、dt、时间方向、端点处理和随机项调用次数。
输出逐子步时间网格 CSV：interval、substep、global_step、tau、model_time、dt、final_flag、noise_call_flag。
检查时间是否按实际定义单调变化；检查重复、遗漏、越界、off-by-one、末端关闭随机项等问题。
若 E1 的时间网格与当前磁盘代码不同，以 E1 实际执行版本为准，并记录差异。
若无法重建 E1 实际时间网格，标记 BLOCKED，不运行新的 GPU 轨迹。
A3. OU、模型参数化与逆向更新公式对照
逐项提取“冻结数学定义”和“代码实际表达式”，形成 equation-to-code 表。只记录实际存在的量；不得为了填满表格而套用通用 SDE 公式。
核查对象 | 必须从本轮 E1 代码确认的内容
OU 前向扰动 | 实际 a(tau)、b(tau)、单位、broadcast、dtype；若代码定义不同，按实际定义记录
时间坐标 | tau_nodes、theta、H、original_dt、model_time 映射及实际 dt
模型输出参数化 | 实际输出是 epsilon、score、x0、residual 还是其他参数化；不得预设 epsilon_hat
输出到 score 的转换 | 仅当代码确实执行该转换时，记录符号、系数、b(tau)、广播和数值精度
逆向漂移 | 从实际 reverse_step 提取系数、符号、时间方向、dt 和 drift 增量
随机扩散 | 从实际 reverse_step 提取 diffusion 系数、噪声分布/标准差、sqrt(dt) 处理和随机调用位置
初始状态 / 终端先验 | 实际初态构造、clock 参数、均值方差假设及与训练前向边缘分布的匹配关系
输出组合与 DC | 实际 raw / residual 组合、观测值替换或投影位置、测量算子 A 与 y 的定义

每项结论标记 MATCH / MISMATCH / INSUFFICIENT_EVIDENCE / NOT_APPLICABLE，并引用文件、函数、代码行和配置 hash。若某量在实际实现中不存在，写 NOT_APPLICABLE；不得虚构 epsilon_hat、score 或 drift/noise 分解。
A4. 数据与观测条件审计
确认模型实际接收的通道顺序、张量 shape、归一化范围及 B0、LQ4、M4 的语义。
确认 64×64 观测值如何进入 256×256 重建过程，真实 measurement operator A 是否等同于简单像素 Mask；不等同则不得用 Mask 乘法替代。
逐样本核对 y、Mask、sample ID、GT 和 E1 保存输出的一一对应。
确认观测数据是否在每个 reverse step 进入更新，还是仅在初始/末端进行处理；按源码记录，不推测。
A5. CPU 数值与 instrumentation 预检
在不加载模型、不访问 GPU 的情况下，构建最小 synthetic fixture，检查轨迹记录器的字段、shape、有限性、日志写入和 hash 逻辑。
若存在独立冻结公式，使用 CPU float64 小张量参考检查 OU 系数、时间步长和更新分项；公式不唯一时标记 UNSPECIFIED，不自行选公式。
验证 instrumentation 只读取中间张量，不改变表达式顺序、dtype、device、随机数调用次数、模型输入和采样器控制流。
提交 CPU 审计报告、阻塞项、样本清单和 GPU 预算估算后停止。
阶段 A 完成不等于允许 GPU。Codex 完成 CPU 审计后必须停在 WAITING_FOR_GPU_PARITY_APPROVAL。
六、阶段 B：12 张样本分层选择
从 P25.1-R4C-E1 已冻结的 39 张 Main Pilot patch 清单中选 12 张。样本选择只依赖 sample ID 和 GT 的冻结强梯度密度，不查看任何模型输出、指标排名或图像预览。
复用 P25.2-A 的 GT_strong_gradient_unobserved 定义及冻结评价 Mask；强梯度阈值、Sobel 实现和邻域定义不得改变。
对每张 Main patch 计算 unobserved 区域内 GT 强梯度像素占比，作为分层变量；只用于抽样，不用于训练或模型调参。
按该占比升序排列；相同占比时按 sample_id 的 SHA-256 字典序打破平局。
将 39 张样本依排序切成四个连续分位层，层大小按排序均衡分配（10、10、10、9）；每层按预先冻结的 sample_id hash 规则选 3 张，共 12 张。
保存全部 39 张的分层值、排序、层号、选中标记、选择规则、P25.2-A mask/metric config hash 和最终 12 张清单 hash。
如果现有 39 张 E1 Main 清单或 GT / Mask 配对无法确认，停止并报告；不得从 Monitor、897 Main 全量或其他历史实验随意补样。
七、阶段 C：单样本 instrumentation parity（GPU，需单独批准）
从 12 张样本清单中选排序最靠前的一张作为 parity 样本，先只运行 E-A。该阶段用于证明增加记录功能没有改变原始 K16 数值过程。
优先使用 E1 原始执行中保存的 sample seed、初始状态或 RNG 状态、逐步噪声 manifest。若完整随机状态可复现，instrumented 输出应与 E1 已保存 E-A Raw 输出按既有复现容差一致。
若 E1 未保存足够随机状态，不能声称复现 E1。此时先用一个新冻结诊断 seed 做同输入、同初态、同随机流的 uninstrumented 与 instrumented 成对运行；该结果标记为 NEW_DIAGNOSTIC_SEED，不与 E1 输出作逐位复现声明。
对比最终 Raw 的 shape、dtype、finite、max_abs_diff、MAE_diff、输出 hash；容差只能沿用 E1 已建立的复现容差，不能为通过测试临时放宽。
逐步核对 noise_call_count、noise tensor hash / per-step noise fingerprint、每步 x_after 和最终 Raw；如随机调用顺序或任一步数值被改变，立即停止。
parity 未通过前，不得运行剩余 71 条轨迹，也不得解释 drift / stochastic 项的因果贡献。
本阶段的 parity 轨迹计入 72 条 instrumented 轨迹中的一条。若因缺少 E1 随机状态而需要额外 uninstrumented 对照，则额外一次推理也计入 3.0 GPU-hours 总预算。
八、阶段 D：12×6 轨迹诊断（GPU，需单独批准）
阶段 C parity 通过且 GPU 预算回执获批后，完成 12 张样本 × 6 份 Checkpoint，共 72 条 instrumented K16 轨迹。每张样本的六个模型必须严格配对。
D1. 配对运行规则
同一 sample ID 的六个模型使用完全相同的 y、Mask、预处理、K16 配置、初始状态和随机噪声流。
若 K16 为随机采样，优先复用 E1 原始 seed/RNG/noise manifest；若不可用，使用阶段 C 已冻结的新诊断随机策略。每个 sample 的 seed 在运行前写入 manifest，六个模型共享该 sample 的同一随机流。
不能只写“相同 seed”就宣称噪声已配对；必须核验逐步噪声调用次数和噪声指纹。若六模型同一 sample 的噪声指纹不一致，停止该 sample 的配对比较。
若 K16 是确定性过程，不引入新噪声；记录 deterministic 设置与实现 hash。
四卡并行仅采用独立 inference worker。建议每个 worker 负责若干 sample；同一 sample 的六个模型尽量在同一 GPU 上顺序运行，确保噪声与设备条件一致。不得使用 DDP，不做梯度同步。
每次只读加载一个或少量 Checkpoint；不允许为了并行把六份权重复制后写回原目录。
六组模型均使用与 E1 相同的 eval 状态、dtype、autocast、padding、batch 和后处理，不得针对单个模型修改推理参数。
D2. 每个实际逆向子步必须记录的字段
字段组 | 记录内容
时间索引 | interval、substep、global_step / NFE、tau、model_time、dt、final_flag、noise_call_flag
逆向状态 | x_before 与 x_after 的 mean、std、min、max、L2 norm、finite
模型输出 | 按真实参数化命名的模型输出统计；仅当源码确认时才叫 epsilon_hat
OU / score | 实际存在的 a(tau)、b(tau)、1/b(tau)、score 及其 mean/std/min/max/L2；不存在则 N/A
漂移项 | reverse drift 系数与 drift increment 的 mean/std/L2；必须来自实际 reverse_step，不得用通用公式重算
随机项 | diffusion 系数、noise mean/std/L2、stochastic increment mean/std/L2、noise fingerprint
更新量 | delta_x 的 mean/std/L2，以及 x_before 到 x_after 的变化量
健康状态 | 每步 NaN/Inf、最大绝对值、异常退出标志、运行时间

所有字段均按实际代码可观测性填写。若实际实现无法把 drift 和 stochastic 项无侵入地分开，记录 `NOT_SEPARATELY_EXPOSED`，只报告可直接观测的 x_before、模型输出、x_after 和整体 delta_x；不得通过改写更新公式强行分解。
D3. 结构演化与图像域指标
最终 Raw 输出使用 P25.2-A 冻结的指标函数和 mask，计算 full、observed、unobserved、GT_strong_gradient_unobserved 区域 MAE/MSE/RMSE/PSNR/SSIM。
最终输出另做统一 Clip[0,1] 的敏感性复算；Raw 为主结果，Clip 为次要诊断，不以 Clip 排名替代 Raw。
复用 P25.2-A 冻结结构代理：GT 支持高梯度候选、GT 邻域外新增高梯度候选、未观测区结构计数；明确这些是代理计数，不是真实血管召回率或伪血管率。
中间步骤只有在实际代码提供语义明确、与最终图像同域的 x0/residual estimate 时，才计算中间图像结构代理。若 x_tau 是噪声状态或 latent residual，不得直接把它当作恢复图像计算 SSIM、血管候选或 MAE。
如果没有合法的中间 x0 估计，则逐步只报告状态/模型输出/更新分项的数值统计，结构评价只在最终 Raw 输出进行。
GT 只用于样本分层和离线评价，不得进入模型输入、采样器、噪声生成、归一化拟合或任何中间更新。
九、统计分析与根因假设矩阵
9.1 统计口径
保留每条 trajectory 的 per-step CSV；按 sample_id × model × interval/substep 汇总，不拼接像素。
最终图像指标按 12 个样本逐样本报告，并在 source_group 层级配对；这 12 张属于诊断子集，不可当作完整 39 组性能结论。
六模型配对时，以 sample_id 为配对单位，报告 E-D−E-C、E-F−E-E 等关键消融差值；E-A 作为六组中当前最接近 B0 的参考模型。
不报告跨数据集泛化、临床有效性或真实血管召回率；不对 12 个样本做过度显著性推断。
假设 | 支持证据 | 需要排除的反证 / 最小区分检查
H1 时间网格或索引问题 | tau / model_time / dt 不单调、重复、遗漏或与 E1 冻结入口不一致 | 逐子步网格与实际 reverse_step 逐行对照
H2 OU / 模型参数化转换问题 | 模型输出参数化、b(tau)、score 转换或单位与冻结定义不一致 | equation-to-code 审计 + CPU float64 参考测试
H3 reverse drift / diffusion 实现问题 | drift 符号、dt、diffusion、sqrt(dt) 或随机调用位置与冻结定义不一致 | 从实际 reverse_step 提取分项，并与独立冻结公式对照
H4 终端先验不匹配 | 初始状态均值/方差与训练前向终端边缘分布不一致 | 由本轮冻结 OU 定义推导并核对实际初态
H5 观测条件或测量算子不一致 | y、Mask、LQ4、M4、通道顺序或 A(x) 与 E1 约定不一致 | 逐样本输入契约与真实 measurement operator 审计
H6 模型输出尺度 / score 质量不足 | 模型输出尺度异常，或其随 tau 的变化与状态放大同步 | 按 tau 分层比较六模型输出统计、score 统计及最终误差
H7 逆向状态分布偏移 / 小 tau 放大 | x_tau 逐渐偏离训练扰动状态统计，或小 tau 区域出现误差/范数急剧放大 | 若训练时间统计可用，比较训练扰动与 reverse-chain 状态；同时报告 b(tau) 与误差演化

多个假设可以同时成立。根因结论必须引用实际代码行、配置 hash 和可复核数值。若缺少训练时间覆盖日志或某项公式未定义，标记 EVIDENCE_MISSING / UNSPECIFIED，不得凭通用知识补齐。
十、资源预算、存储与运行管理
资源项 | 规定
GPU 数量 | 最多 4 张；运行前检查 GPU UUID、空闲显存、利用率和其他进程
并行方式 | 独立 inference worker；同一 sample 的六模型尽量在同一 GPU 顺序完成
DDP | 不使用；本轮无梯度同步
预算上限 | P25.2-B 所有 GPU 任务合计 ≤3.0 GPU-hours，包含 parity、额外对照和重试
预算核算 | 记录每卡 GPU-hours、wall-clock、峰值显存、任务数；不能只报告总 wall-clock
预算门槛 | 阶段 C 实测后外推 72 条任务；若预计超过 3.0 GPU-hours，停止并提交预算修订申请
存储 | 保存 per-step scalar CSV、最终 Raw 输出、配置/噪声 manifest 和日志；不保存所有 dense 中间状态
保护 | 不抢占其他用户进程、不 kill 未经确认的进程、不清理历史实验目录

3.0 GPU-hours 是本轮拟申请的总上限，不是已测得的 72 条轨迹耗时。阶段 C 必须实测单轨迹时间和记录开销后估算；若预算不够，不能自行缩减样本、模型或步数以求通过，应停止并向用户提交新的预算/范围方案。
十一、必须交付的文件
文件名 | 内容
P25.2B_checkpoint_hash_audit.json | 六份权重哈希、大小、strict load、EMA/非 EMA 约定
P25.2B_actual_code_entrypoint_map.json | E1 实际 K16 入口、调用链、代码路径与 SHA-256
P25.2B_equation_to_code_audit.md | 冻结公式与实际代码逐项对照，MATCH/MISMATCH/UNSPECIFIED
P25.2B_time_grid_audit.csv | 实际 interval/substep/tau/model_time/dt/NFE/noise 调用标记
P25.2B_ou_prior_measurement_audit.json | OU 参数、初始先验、测量算子、观测条件注入核验
P25.2B_sample_manifest_12.csv | 39 张抽样框、四层分位、选中 12 张、选择规则和 hash
P25.2B_randomness_pairing_manifest.json | 样本 seed、初态/RNG 状态、噪声调用数及逐步 noise fingerprint
P25.2B_instrumentation_parity.json | instrumented/uninstrumented 或 E1 Raw 输出一致性结果
P25.2B_trajectory_step_metrics.csv | 逐样本、逐模型、逐实际子步数值统计
P25.2B_trajectory_per_sample_summary.csv | 每条轨迹的尺度变化、峰值、异常和最终指标
P25.2B_group_paired_summary.csv | 12 个诊断样本的配对差异和模型比较
P25.2B_root_cause_hypothesis_matrix.csv | 假设、证据、反证、置信状态和待补证据
P25.2B_runtime_memory_budget.json | 每卡时间、GPU-hours、显存、输出大小和预算核算
P25.2B_execution_log.md | 执行命令、版本、异常、停止点和任务计数
P25.2B_final_report.md | 核心发现、限制、根因候选和 P25.3 建议
P25.2B_status.json | 阶段状态、训练/forward/GPU计数、授权状态和完整性结果

输出写入独立新目录，例如 `/data1/tw/xishu/PAM_Training/experiments/P25_2B_K16_trajectory_diagnostic_20261122_v1`。目录存在时先检查内容，不覆盖；若已有同名目录，创建带时间戳的唯一新目录。
十二、停止条件与验收标准
任一 Checkpoint、代码、配置、数据或噪声来源 SHA 不匹配：BLOCKED，停止。
无法确认 E1 实际 K16 入口、OU 定义、模型输出参数化、初态或 measurement operator：BLOCKED，不运行 GPU。
EMA/非 EMA 约定不明确或六模型 strict load 不一致：BLOCKED。
instrumentation 改变模型输入、数学运算顺序、dtype、随机数调用顺序、时间步或最终输出：停止，不做轨迹归因。
六模型同一样本噪声未能配对：停止该配对比较，不得用“seed 相同”代替噪声核验。
出现 NaN/Inf、OOM、GPU 冲突或预算达到 3.0 GPU-hours：立即停止，保留已完成任务与现场。
中间状态不在图像域或没有冻结定义的 x0 estimate：不得计算中间图像指标，只报告合法的数值统计。
完成 12×6 轨迹、逐步 CSV、样本级汇总、哈希复核和结项报告：仅表示 P25.2-B 诊断执行完成，不代表找到唯一根因，也不自动授权 P25.3 训练。
最终验收必须明确报告：训练更新=0；optimizer.step=0；backward=0；实际 GPU-hours；完成轨迹数/72；六模型配对噪声核验结果；instrumentation parity 是否通过；是否存在公式/代码不一致；状态尺度增长最明显的时间段；drift/noise 是否可被源码直接分解；最终结构代理是否改善或恶化。
十三、Codex 最终执行指令
请严格按本文件执行 P25.2-B。先完成阶段 A 的 CPU 只读审计和阶段 B 的 12 张样本清单；输出全部审计文件和资源预算申请后立即停止。未经用户明确批准，不得启动任何 GPU forward 或真实 PAM K16 轨迹。
取得单独 GPU 授权后，先执行阶段 C 的单样本 E-A instrumentation parity。通过后再次提交阶段 D 的 72 条轨迹预算确认；只有预算不超过 3.0 GPU-hours 且获得用户明确批准，才执行剩余轨迹。
不得训练、修改模型、修改 OU schedule、修改 K16 算法、修改预处理、改变 Mask、改变 seed 以追求结果、修改后处理或运行完整 E2。所有输出必须可追溯到实际 E1 代码、冻结配置、样本 ID、Checkpoint SHA 和随机流 manifest。
十四、当前状态与授权边界
状态：P25.2-B_DOCUMENT_READY_CPU_AUDIT_NOT_STARTED。本文档只形成执行计划，不代表已运行审计或 GPU 任务。CPU 只读审计完成后，Codex 必须提交报告并停止；GPU parity 和 72 条轨迹分别等待用户明确批准。
本轮最终目标不是让某个模型的指标暂时变好，而是找到逆向恢复链中可复核的失稳环节，解释为什么模型会在未观测区域产生不受 GT 支持的结构候选，并为后续“利用合理先验恢复真实微血管、避免生成不存在的细节”提供可检验的机制证据。
