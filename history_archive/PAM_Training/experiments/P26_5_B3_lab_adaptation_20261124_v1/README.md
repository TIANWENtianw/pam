# P26.5 B3→Lab 完整实验交付

[结项报告](handoff/P26.5_pilot_report.md) · [最终决定](metrics/final_decision.json) · [端点汇总](metrics/endpoint_summary.csv) · [训练曲线](metrics/learning_curves.csv)

完成B3FT双seed及严格匹配低LR N0双seed，各1000步；历史高LR N0另外参照。固定1000步Raw为主结果，未按最好checkpoint选择，未追加训练。专家标签未完成，仅像素/梯度代理证据。

audit含来源、split、N0匹配、全部CPU独立重算及终点重推理；protocol含科学协议、样本序列、实际计时、预算release和启动器修订；runs含每步日志、检查点元数据与最终预测；metrics含逐图逐field/seed、配对差值与Raw越界分析；runtime为实际代码。

全部16个训练checkpoint和中间预测保留在服务器，紧凑交付不包含大型pt权重；位置与SHA256见handoff/checkpoint_manifest.json和server_asset_index.json。compact_manifest.json列本zip逻辑文件；full_output_manifest.json列服务器研究输出身份，包装时生成的清单/容器另行绑定，不自包含自身。
