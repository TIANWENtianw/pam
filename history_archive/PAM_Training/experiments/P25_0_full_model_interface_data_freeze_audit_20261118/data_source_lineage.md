# 冻结数据来源与选择证据

数据只来自P23 active_execution指向的gpu0_batch4_20261117有效清单。Train4296/157、Validation936/39，在sample/source/group和解码GT哈希层面无交叉。每个Train12k base来自该组held-out折，fit与heldout交叉为0；数组路径、checkpoint和源manifest SHA逐行记录。

冻结Train清单时读回所有4296组base/residual数组及Train GT/LQ，逐元素验证float32(GT/255-base)，并验证LQ是GT的4x4 phase00观测块重复。正负残差保留，无clamp或逐图归一化。数据资产不复制、不重建、不重新推理。

39组monitor的IDs在读取预测数组或GT像素前按source_group内min(sample_id)冻结。B路由直接读取P23 validation_routes.csv，未改组、未选折、未改成A或C。之后只对Validation GT文件做字节SHA核验，GT像素解码0；预测的finite/shape核验不用于选样。matching B0就是该样本同routing的B12k Raw，不是全TrainA。

6768/84历史配对清单没有进入新dataset；底层某些原始图像目录可能共享历史资源池，但本轮许可由P23 sample清单和哈希决定，不由目录名称推断数据划分。新loader强制读取本轮冻结4296清单，不存在6768回退或自动拼接。

后续delta_MAE=MAE(ResidualPrior Raw)-MAE(matching B0 Raw)，负值更好。39monitor仅是pilot诊断，不能冒充936或外层泛化。本轮未计算真实PAM恢复指标，也未将12k变成P22最终主终点。
