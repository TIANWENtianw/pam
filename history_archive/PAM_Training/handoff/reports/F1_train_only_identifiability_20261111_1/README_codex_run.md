# F1 Train-only 执行记录

状态：BLOCKED（资产门已执行；效果验证按任务书停止）。

服务器 momi@10.26.37.52，项目 /data1/tw/xishu/PAM_Training。唯一服务器输出目录 /data1/tw/xishu/PAM_Training/handoff/reports/F1_train_only_identifiability_20261111_1。Python /data1/tw/xishu/.venv/bin/python，版本 3.12.2，NumPy 1.26.4。CUDA_VISIBLE_DEVICES为空，未导入torch，GPU作业、模型前向、训练和新预测均为0。用户指定GPU0保留为未来另行授权操作的设备约束；本轮遵守任务书CPU限制。没有升级依赖或修改原文件。

完成：三份前序报告与历史delivery哈希比对；模型checkpoint字节哈希和身份核对；Train清单与两模型训练来源核对；6768组三文件共20304个文件的SHA-256、dtype/shape、GT解码哈希与O4/LQ4采样核验；项目数值归档路径清查；特征数学设计、边界与成本报告；十问答复。

Dev接触范围：只读取历史总结、配置、收据、身份元数据与固定融合汇总，并对指定三个归档做字节哈希。未解码Dev预测、未读取Dev GT/winner/oracle掩膜、未使用Dev评价选择特征或阈值；未读取封存测试内容。未重新扫描Dev逐像素收益。目录清单不等于解封许可。

阻断：未核验到指定两主干同ID的Train Raw预测；因此P0-B/C/D效果统计停止。feature_identifiability_by_group.csv、weak_vs_dark_tradeoff.csv、draw_stability.csv未创建，以免空表误导。特征公式仅预登记设计，未训练或计算，不能称有效。

证据：asset_availability_and_leakage.csv、train_pairing_and_leakage_by_patch.csv、train_input_file_receipts.csv、numeric_archive_path_inventory.csv、historical_prediction_archive_receipts.csv、input_hashes_and_consistency.json。三个冻结文件没有任务书提供的独立参考哈希，核验依据为同目录历史delivery收据；局限明确记录。搜索仅限/data1/tw/xishu、跳过环境和依赖、不跟随目录符号链接；不能断言项目外不存在预测。

未发现继承事实与历史协议不一致。历史暗区阈值0.05对应uint8<=12，边界nearest，不能与Gaussian reflect混淆。来源组246与source_id282分别计数。前序GO-B不等于本轮GO。

后续需要单独授权的工作和成本见data_construction_cost.md。报告完成后停止。
