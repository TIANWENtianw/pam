# P1.7 IR-SDE 泛化退化原因审计报告

状态：**P17_COMPLETE_PARTIAL_FINDINGS**。完成时间：2026-11-13T18:14:18.051358+08:00。

**发现可核实的采样机制与验证证据缺口，但尚未定位能够解释全部主要泛化差距的根因。** 未发现实际训练/推理的归一化、配对、目标参数化、checkpoint来源或四卡计数错误。确认最后一步仍加独立噪声、未实现模型EMA、没有合法训练内验证曲线；这些事实必须和其尚未验证的性能影响分开。继续维持B0并暂停五折与F1，仅提出下一轮最小对照。

## 已确认的事实和不能作出的推断

Fold1：训练5232张/196组，heldout1536张/64个source_id/50组，三类ID交集为零。P1.6的Raw未观测MAE B0=0.02043651、IR=0.02685432和弱局部互补结论保留；本轮没有把这些指标重新用作模型选择。

本轮从实际完成收据追到两个最终checkpoint，核验预测6144个数组、3072份收据、GT/LQ4和P1.6交付哈希，预检PASS。源码以训练配置中冻结的SHA-256追溯，runner SHA逐份收据一致；相关小型源码/配置保存于source_snapshot，asset_inventory.csv和evidence_chain.json可复查。没有反序列化checkpoint或构造网络。

1. **数据和参数化对齐。** 共用Pairs(Train)，float32/255、256×256、相位(0,0)、stride4，无在线增强/crop/resize。IR在每步接收状态与LQ4条件，输出noise参数化并转score；训练优化reverse-step mean L1，推理调用同一个SDE。未发现直接实现错配，但静态审查不能证明全部数学/数值实现无误。

2. **训练计数和LR正确。** 112000条日志均核对，world4×local1×accum1；B0曝光48000、IR400000。完整epoch无补齐重复/丢失，前12000批完全相同，所有步LR与cosine公式一致。IR训练目标损失下降、日志数值有限；不支持“少跑update或batch算错”解释。

3. **endpoint和raw权重明确。** B0 step12000、IR step100000来自Fold1；loader实际取state[model]，未误用旧eval_plan的全Train6768权重。没有模型EMA，Lion的exp_avg是梯度动量。缺EMA是否造成差距仍是POSSIBLE，不能当已证实根因。

4. **训练内验证缺失。** 实际入口不执行validation，val_every/Dev84等继承字段为未使用配置。100k是预先规定的endpoint，没有依据本折回选；但没有证据证明它最优。欠拟合、过拟合、后期退化都只能标UNKNOWN，不能用下降的train loss代替validation。

## 末步噪声的直接证据与边界

实际reverse_sample对t=100…1均调用reverse_sde_step，t=1仍包含dispersion。按已冻结cosine参数，末步独立Gaussian标准差约 **0.00368293**，方差约 **1.3563937e-05**。给定此前历史H，最终残差为a(H)−GT−σ1√Δt·Z，因此 E_Z[R²|H]=(a(H)−GT)²+σ1²Δt；即使末步均值精确，E|R|也至少约 **0.00293855**。这是代码和解析期望可确认的附加噪声机制，本轮没有运行采样实验。

`/data1/tw/xishu/PAM_Training/pam_common.py`，`reverse_sample`，L138–145，SHA-256 `c544c817fa42a4dd7d1dad09a623d009b272c28fb5d0b8bb8895fdca657b2a67`
`/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/utils/sde_utils.py`，`reverse_sde_step`，L44–48，SHA-256 `b05778ef8be2e597ddadbf047481e71b3c6fe31e45638a63b3628dc2c1f0a924`
`/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/utils/sde_utils.py`，`dispersion`，L187–188，SHA-256 `b05778ef8be2e597ddadbf047481e71b3c6fe31e45638a63b3628dc2c1f0a924`

IR观测点残差std约0.00418428，偏度约-0.0060、超额峰度约0.0218，与额外近Gaussian扰动的描述相容；这不是主域因果分解。解析末步方差仅在数值上相当于当前未观测像素微平均IR−B0 MSE差的约 **1.83%**，不能据此声称去掉末步噪声就能追回31.4%的MAE差距，也不能直接将方差从某一次固定draw的实测MSE中减掉作为新性能。

训练终态条件均值保留eps=.005的GT−LQ差，推理初态取LQ+σmax z，存在明确终态近似；当前证据无法量化它的性能影响。100反向步覆盖同一100步训练时间轴，未发现训练1000/推理100的错配。概率流ODE和上游存图分支不在实际运行路径，不能据此报错。

## 训练过程与残差证据

实际Train/heldout输入分布已在相同尺度上比较，并核验全部GT/LQ payload哈希。下面同时报告像素微平均与组等权口径；分布差异是组成描述，两模型共用这些输入，不能据此归因IR落后。

| 数据/聚合 | GT mean | GT std | LQ mean | LQ std | LQ未观测MAE |
| --- | --- | --- | --- | --- | --- |
| Train/pixel_micro | 0.15820172 | 0.21322253 | 0.15820515 | 0.21321556 | 0.05042434 |
| Train/source_group_macro | 0.16264946 | 0.18360243 | 0.16265232 | 0.18358123 | 0.05109057 |
| Heldout/pixel_micro | 0.18344594 | 0.23561221 | 0.18340791 | 0.23558651 | 0.05414897 |
| Heldout/source_group_macro | 0.15741667 | 0.18527369 | 0.15740336 | 0.18527576 | 0.05123139 |

来源组等权LQ未观测MAE分别约0.05109/0.05122，GT std约0.18360/0.18527；这些标量未显示/255尺度断裂。像素微平均与组宏平均的GT均值差异说明每组图像数量权重会影响分布描述。更高维的纹理/来源差异仍不能由这几个moments排除。

| 模型 | 更新 | 样本曝光 | 等效epoch | 首1000步loss | 末1000步loss | 合法validation |
| --- | --- | --- | --- | --- | --- | --- |
| B0 | 12000 | 48000 | 9.174 | 0.02322331 | 0.01718181 | NOT_LOGGED |
| IR | 100000 | 400000 | 76.453 | 0.00473286 | 0.00058294 | NOT_LOGGED |

两种loss定义不同，不能比较表中数值大小判定谁拟合更好。IR的随机t统计、分段梯度、LR、采样ID和描述性spike记录详见training_log_summary.json、training_curve_metrics.csv及training_dynamics_audit.md。

| Raw未观测域，组等权 | B0 | IR |
| --- | --- | --- |
| Bias | -0.00121866 | -0.00097138 |
| 残差std | 0.03822591 | 0.04691849 |
| MAE | 0.02043651 | 0.02685432 |
| \|R\|P95组均值 | 0.07809322 | 0.09742131 |
| \|R\|P99组均值 | 0.15357297 | 0.18318841 |
| 预测<0比例 | 5.188% | 11.313% |
| 预测>1比例 | 0.130% | 0.142% |
| 预测/GT std比组均值 | 0.98095840 | 0.99406149 |
| 梯度幅度比，宏均值之比 | 0.88034321 | 0.99371153 |
| 绝对Laplacian幅度比，宏均值之比 | 0.47692515 | 1.10098965 |

IR平均Bias较小但残差std和绝对误差尾部较大；低强度/高强度代理层有方向不同的偏差。负输出更多，且Laplacian高频幅度超GT，不支持把全部问题简单描述为“整体过度平滑”。高频幅度包含噪声和伪响应，不能据此声称更好恢复真实血管。动态范围、接近边界、组间分布和4×4相位/边缘统计均为描述性证据，不单独证明训练或SDE机制根因。

残差近零阈值1e−6；接近0/1阈值在分析前冻结为0.5/255≈0.00196078，越界另算，不裁剪。quantile为NumPy linear精确分位；std为ddof0，偏度和Fisher超额峰度是有偏总体中心矩估计，常数记N/A。报告“组均值分位数”与全体像素混合分位数分开。GT强度/对比度只用于离线代理分层，不是人工血管标注或未来门控输入。

## 根因分级和下一步

| 候选原因 | 证据等级 | 当前结论 |
| --- | --- | --- |
| 训练/推理归一化或空间约定不一致 | NOT_SUPPORTED | 未发现活跃路径不一致：两路同一Pairs，float32/255，256×256，相同phase/stride，无增强/crop/resize |
| 监督目标与预测参数化不匹配 | NOT_SUPPORTED | IR输出noise参数化并转score；loss为reverse-step mean对后验最优step的L1，推理使用同一score映射 |
| 训练/推理noise schedule或反向时间不一致 | NOT_SUPPORTED | 两端均T100/cosine/max_sigma50→50/255/eps.005，反向100→1；没有1000步压缩成100步的证据 |
| 末步独立噪声造成额外误差项 | CONFIRMED | CONFIRMED机制：末步仍加入std≈0.003682925独立Gaussian；条件期望MSE增加1.35639366e-05 |
| 误用全Train6768 checkpoint或EMA权重 | NOT_SUPPORTED | 两路明确加载Fold1目录的最终权重，checkpoint/config哈希一致，state[model]为raw；不是继承eval_plan的旧全Train权重 |
| checkpoint选择不充分或100k并非最佳 | UNKNOWN | 100k为训练前固定endpoint，未依据Fold1回选，选择链清楚；但没有训练内合法validation，无法判断它是否最佳 |
| 欠拟合、过拟合或后期退化 | UNKNOWN | 训练reverse-step loss下降，100k日志数值有限，未出现预声明spike；没有validation，不能据此判定欠拟合/过拟合/100k退化 |
| 多卡effective batch、sampler或update错误 | NOT_SUPPORTED | 112000条更新验证：world4×local1×accum1，样本曝光48000/400000，完整epoch无丢失/补齐重复；前12000批顺序相同，逐步cosine LR符合公式 |
| 模型EMA缺失影响泛化 | POSSIBLE | 模型EMA确未实现；Lion exp_avg是梯度动量，不是模型EMA |
| 输出范围/后处理错误 | NOT_SUPPORTED | 无Raw clamp/minmax或量化，训练/推理同为无界输出；IR负值较多且高频幅度大是已证实行为，未证实是后处理实现错误 |
| 终态prior近似、目标加权与当前配置泛化能力不足 | POSSIBLE | 终态均值eps近似、时间依赖loss系数、无perstep mask投影均属真实设计；IR残差尾部更宽、高频幅度偏大 |
| 来源组组成或输入分布变化 | POSSIBLE | 全部6768张输入的原始uint8、配对与/255尺度通过；分布moments已分像素微平均和来源组宏平均对比 |

CONFIRMED仅指相应事实/机制被源码、日志或收据直接证明；不把它自动升级为主要泛化根因。NOT_SUPPORTED表示当前审查不支持相应错误，UNKNOWN表示关键判别证据缺失，二者不同。没有任何主要原因满足“完整直接证据解释主差距”，因此最终状态选PARTIAL_FINDINGS，不选ROOT_CAUSE_IDENTIFIED。

仅建议两个未来实验：首先在新隔离外层Fold2上只改变末步噪声开关；其次在另一个隔离Fold3上，对同一100k LR轨迹的12k/100k固定快照进行预算比较并建立训练内验证。细节、唯一变量、支持/否定结果、资源和停止条件见next_experiment_recommendations.md。**Fold1权重训练过其他折来源，不能直接拿它在Fold2当新OOF；必须重新训练排除新外层组的权重。** 本轮没有执行这些建议，也没有启动其他折、F1或新增推理。

## 复核与证据局限

最终核验PASS：9216条逐图/域记录、300条逐组记录、4896条分层记录；均值、二阶矩、符号计数、分位数顺序及样本→组→全局聚合复核通过，12张原数组直接复核分位数，P1.6指标复现。原资产哈希未变。

保存schema和实际加载断言提供checkpoint证据，未在本轮反序列化optimizer tensor状态。训练时完整包版本快照未定位，记UNKNOWN；源码版本、实际入口、config和权重可用hash追溯。合法训练内validation缺失限制了训练动态因果判断。source_group是溯源单位，不自动等于独立动物；本轮不给像素/patch p值，未将单折证据外推到完整Train6768或五折泛化。

结果目录：`/data1/tw/xishu/PAM_Training/experiments/P17_IRSDE_generalization_audit_20261113`。所有执行书要求文件与额外核验文件均保留，原始数据、预测、权重、训练代码/日志只读；CPU完成，零训练/前向/新采样/GPU任务/依赖变更/图片。完成后停止。**这不代表IR已修复、性能提升、完整五折OOF或F1完成。**
