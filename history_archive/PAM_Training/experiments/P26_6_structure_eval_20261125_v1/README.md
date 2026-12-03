# P26.6 准备阶段交付

[执行报告](reports/audit_report.md) · [方案审查及V1.1修订](reports/P26.6_plan_review_and_revision_V1.1.md) · [当前状态](P26.6_status.json)

[给标注者的HQ-only包](annotation/P26.6_HQ_only_annotator_packet.zip) · [标注说明](annotation/annotation_guideline.md) · [校准计划](protocol/calibration_plan.md) · [待补条件](reports/protocol_gaps.md)

准备工作完成。五权重CPU核验、split/文件审计、60张开发HQ标注包和39项合成测试已完成。专家标签仍为0；正式参数未冻结，测试未解封，无新训练或GPU消耗。

**整个交付含private_case_key等分析者资料，不要直接交给标注者；只分发HQ-only包。** 该包本身没有私有映射、预测或测试图。单个标注者只按其角色表独立操作，第二标注者先完成独立提交再参与共识。

本地包含代码、配置草案、表单及审计报告。原始数据和权重保留服务器，仅列路径/哈希。真实评价不要使用合成测试参数；输入与代码哈希不等于专家校准已通过。
