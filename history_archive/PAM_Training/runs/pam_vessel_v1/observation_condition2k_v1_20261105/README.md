# IR-SDE多尺度观测条件受控2k

本包对应一个独立的Control/Candidate配对预实验。正式更新上限各2000，预检0次优化器更新；完成后停止，不自动长期训练。原722k为冻结第三参考，NAFNet仅作历史图像对照。

先读`EXPERIMENT_FINAL_REPORT.md`，再打开`structure_comparison/index.html`。全部连续数值、9个内容组及无效剖面都保留。GT解剖核验状态仍为PENDING_HUMAN，自动峰匹配不等价于血管识别。

## 文件

- `DESIGN_AUDIT.md`、`configuration_comparison.md`、`protocol.yaml`：假设、信息冗余边界、历史失败区别、训练前评价与停止规则。
- `condition_encoder.py`、`test_condition_encoder.py`、`study.py`、`controller.py`、`code_diff.patch`：新增实现及完整预算约束。源代码和旧权重未被覆盖。
- `preflight.json`、`unit_tests.txt`：原模型/目标及168终点零注入一致性、显存和梯度测试。
- `control/`、`candidate/`：训练日志、2000步intent/completed账本、继承信息、最终SHA、两种子的全部84张原始float预测。巨大的最终权重/优化器状态只保留在服务器，不在本地包冒称已下载。
- `evaluation_metrics.csv`、`paired_group_comparison.csv`：全部504个模型/图像/种子记录与9组连续差异。Raw指标不裁剪、不逐图增强。
- `profile_results.csv`、`fwhm_results.csv`、`gap_results.csv`、`roi_metrics.csv`、`structure_review.csv`：原81 ROI/223单峰/155双峰，失败记录完整，共同有效集合标记，解剖标签未核验。
- `new_dark_responses.csv`、`new_dark_response_seed_overlap.csv`：预固定GT暗区和阈值的新越界/消除统计，仅强度描述。
- `structure_comparison/`、`paired_group_summary.*`、`figure_contract.json`、`qa/`：审核页、全部固定图与剖面、排版核验及实际目视范围。
- `verification_results.json`、`independent_verification.json`、`delivery_verification.json`、`checkpoint_identity.json`、`frozen_*.json`：服务器/独立本机复算、更新预算和文件身份。

## 复查范围

`evaluate.py`是服务器CPU评价，依赖原项目冻结的GT几何、开发清单和参考NPZ；`verify_delivery.py`在本机使用独立显式SSIM复算全部504条像素指标并验证原剖面规则；`make_figures.py`使用本机既有Python科学绘图依赖及原E0证据。所有推理仍为原EM100。

本轮不提供自动重启训练入口。原运行目录的`execution.lock`、已存在的输出目录和2000次硬上限会拒绝误重启；任何未来实验应另立方案和新目录。报告建议不等于释放新训练预算。
