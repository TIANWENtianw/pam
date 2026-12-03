# SFE 评价脚本核验与标签门禁

指标脚本已经用内存中的合成二值掩膜验证。实际人工标注为 0，SFE 的训练、结构提取可靠性及跨域复核均待专家数据。
结构评价从可检查的二值掩膜与有效域计算。正式 CLI 要求测量和容差的冻结证据、明确的专家共识来源、方法同病例配对，以及专家或已冻结验证的 SFE 来源。连续灰度、错形状和测试输入由入口拒绝。
当前输出的梯度和高梯度计数只分层描述或提示风险。候选预测不能作标注真值。未自动建立 SFE 网络。
中心线 Dice 的定义参照 Shit 等的掩膜与骨架交叉覆盖。[(CVPR 2021)](https://openaccess.thecvf.com/content/CVPR2021/html/Shit_clDice_-_A_Novel_Topology-Preserving_Loss_Function_for_Tubular_Structure_CVPR_2021_paper.html)
对边界指标的使用和空类别情形遵循预先定义空间误差与聚合口径的建议。[(Metrics Reloaded)](https://www.nature.com/articles/s41592-023-02151-z)
