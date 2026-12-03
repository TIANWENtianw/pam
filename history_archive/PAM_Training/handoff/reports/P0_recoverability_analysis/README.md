# P0：PAM 1/64 稀疏采样可观测性

服务器主目录：`/data1/tw/xishu/PAM_Training/handoff/reports/P0_recoverability_analysis/`。
本机同名目录是交付副本。研究范围为冻结 Train 6768 + Dev84 84；不读取封存测试，不重新划分数据。

先读 `p0_final_report.md` 的研究结论，再查 `p0_methodology.md` 的分母、数字宽度代理与解释边界。最终结论必须以本轮完成的 CSV 为准，历史审计只用于输入身份与算子证据。

## 文件导航

- `results/p0_patch_observability.csv`：每 Patch、每 Train 固定阈值及弱候选强度带的直接命中、连通域与距离。
- `results/p0_patch_intensity.csv`、`p0_intensity_distributions.csv`、`p0_thresholds.csv`：原始灰度分布、Patch 描述与 Train 全局固定阈值。
- `results/p0_sampling_rate_analysis.csv`：每 Patch、阈值、间隔 4/6/8/10 的实际采样点数与命中统计。
- `results/p0_phase_sensitivity.csv`：Train/Dev84/All 的 64 相位 pooled 统计与排名；`p0_patch_phase_counts.csv` 保存每 Patch 的完整 64 相位计数。
- `results/p0_vessel_width_analysis.csv`：不同阈值、像素宽度组和采样间隔的 pooled 汇总；`p0_patch_vessel_width_analysis.csv` 为逐 Patch 明细。
- `results/p0_phase_width_sensitivity.csv`、`p0_phase_sensitivity_with_width.csv`：细结构相位补充及增强总表；`p0_patch_thin_phase_counts.csv` 为追溯计数。
- `results/p0_component_size_analysis.csv`、`p0_junction_analysis.csv`：小连通域与数字骨架交汇候选的逐 Patch 明细。
- `results/p0_lq_gt_ambiguity.csv`：Dev84→Train，两套特征各 Top-5，按固定阈值长表；`p0_ambiguity_query_summary.csv` 为查询距离背景。
- `results/p0_summary_by_split.csv`：Patch 均值/中位数/标准差/P10/P90/极值及有效数量；`*_aggregate.csv` 为不同分母的 pooled 统计。
- `results/p0_input_identity.csv`、`p0_representative_pair_check.csv`、`p0_verification.csv`：冻结身份、代表配对与数值核验。
- `logs/p0_execution.log`：完整运行进度；`source_evidence.md` 与 `runtime_environment.md`：原始代码/配置/审计摘录和 CPU 环境。
- `scripts/run_p0_analysis.py`：独立可复核的数值分析源码；`ssh_transport.py` 仅本机传输，不保存凭据，不是科研计算的一部分。

## 重现

在服务器既有环境中执行（已有结果时会跳过已完成阶段，不覆盖历史输出）：

```bash
env CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
 /home/momi/anaconda3/bin/python -u -B \
 /data1/tw/xishu/PAM_Training/handoff/reports/P0_recoverability_analysis/scripts/run_p0_analysis.py --stage all
```

顺序为 preflight → intensity → candidate → phase → width → ambiguity → summary。脚本强制在该独立目录运行，验证冻结清单身份，nice +15。宽度阶段用 3 个单线程 CPU 工作进程和一个汇总父进程，其他阶段单进程；高负载时等待。已完成的前四阶段使用首版单进程代码（运行时 4 个总线程），源码保留为 `run_p0_analysis_attempt1.py`。首轮部分宽度输出保留在 logs，最终验证会检查它与并行版本的已完成行一致。不得删除阶段标记或覆盖 CSV 来掩盖输入差异。重做应使用另一个经明确允许的独立分析目录并调整脚本的输出根验证。

核心阶段后运行 `scripts/verify_and_extract_findings.py`，生成交付核验、内容组相位检查、最近邻强度/宽度候选差异明细与 `logs/final_findings.json`。

所有强度和误差使用冻结 uint8 GT 直接解码后 float64/255，data_range=1；原始直方图保留 0–255。候选区域、骨架和交汇不是人工血管标签。最近邻不同 GT 不是数学不可恢复证明。此项目不含模型训练、推理、GPU 调用或图片产物。
