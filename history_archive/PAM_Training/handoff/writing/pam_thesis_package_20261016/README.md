# PAM毕业设计写作包：阅读入口

日期：2026-10-16。方法、实验结果和讨论的中文工作草稿已完成；本次新增训练、模型前向和最终测试访问均为0。

## 先读什么

1. [主草稿](C:/Users/admin/Desktop/xishuciayang/outputs/pam_thesis_package_20261016/毕业设计_方法实验与讨论草稿.md)：已写出可修改正文、两种子主表、50k失败表和讨论。
2. [证据核验说明](C:/Users/admin/Desktop/xishuciayang/outputs/pam_thesis_package_20261016/证据核验说明.md)与[精确CSV](C:/Users/admin/Desktop/xishuciayang/outputs/pam_thesis_package_20261016/experiment_evidence.csv)：34条实验/断点记录、208项指标，按各自比较单位引用。
3. [方法参数核验](C:/Users/admin/Desktop/xishuciayang/outputs/pam_thesis_package_20261016/方法参数与数据边界核验.md)及[复现边界](C:/Users/admin/Desktop/xishuciayang/outputs/pam_thesis_package_20261016/复现边界与引用说明.md)：明确处理后GT、开发84亮度增益、原文800k/重建100步和归档700k配置的区别。
4. [草稿质量核验](C:/Users/admin/Desktop/xishuciayang/outputs/pam_thesis_package_20261016/草稿质量核验.md)：已完成事实与结论边界审阅并绑定主稿SHA，待修项0。
5. [写作方案](C:/Users/admin/Desktop/xishuciayang/outputs/pam_thesis_package_20261016/写作方案与证据分配.md)、[主张—证据映射](C:/Users/admin/Desktop/xishuciayang/outputs/pam_thesis_package_20261016/claim_evidence_map.json)和[题录](C:/Users/admin/Desktop/xishuciayang/outputs/pam_thesis_package_20261016/references.bib)用于后续定向修改。

## 核心结论

同骨干直接GT20k相对原IR-SDE20k的开发集优势在两个初始化种子上重复；原6768对/84开发口径的强参考继续保留。后续候选没有建立有效模块提升。原IR-SDE本身已有GT监督；直接GT对照同时改变状态、时间和反向链，不是纯损失消融。84开发集被反复使用，来源/内容组不是动物个体。

这份材料让已经完成的实验进入毕业设计正文，但不把数据工程、比较实验或失败模块自动写成算法原创成功。若院系要求有效新方法，该证据仍有缺口。

## 如何从另一台电脑接续

服务器包目录为 `/data1/tw/xishu/PAM_Training/handoff/writing/pam_thesis_package_20261016`。其中`server_reading`存放内容相同、仅证据链接换为服务器路径的阅读版；原稿及其质量审阅仍按原SHA保留。`source_snapshots`保存本次直接引用的原始材料，`source_snapshot_index.json`将原电脑路径映射到包内位置。

接续时先读服务器 `/data1/tw/xishu/PAM_Training/handoff/PAM_CONTINUE_HERE.md` 与 `CURRENT_STATE.json`，再读本包主稿和质量审阅。最新训练仍是已完整复核关闭的路径50k，剩余该轮授权更新0；本写作包没有启动任何训练或本地安排任务。

后续可先按学校模板和导师确定的题名调整章节，补充原始数据来源、授权、伦理/动物身份与引用格式，再按具体段落修订。最终方法与独立测试使用方案尚需明确。对应未知项已在稿内列明，不补造元数据。
