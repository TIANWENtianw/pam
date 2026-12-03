# 执行交付

已完成 2026-11-11 的归档互补性 CPU 分析。环境为 `/data1/tw/xishu/.venv/bin/python`，CUDA_VISIBLE_DEVICES 为空，每进程一个数值线程、低优先级，最多两个统计进程并行。无模型实例化、训练、优化器更新、生成式采样或 GPU。CPU 只把已有数组进行统计、固定融合和 Oracle 选择，派生图像仅在内存计分，没有保存融合图像或预测文件。

基线运行 `/data1/tw/xishu/PAM_Training/experiments/P1_4x4_IRSDE_seed777_formal_20261109_172219`。279 个输入资产及 252 条预测 Patch 身份记录已核验。输入清单见 `asset_manifest.csv`、`prediction_patch_identity.csv`。原始三个模型角色均通过冻结评价器的 CPU 数值回放，包括逐 Patch、378 条剖面和有效性元数据。只在内存移除 CUDA 计时同步，原评分公式和文件保持原样。

`protocol_consistency.json` 在计算固定融合前登记了全部系数、投影、Oracle 规则、频带及守门。计数按 Patch→来源→内容组，剖面按线→ROI→内容组。分位数为逐 Patch 计算再按层级平均，未称为全像素池化分位数。高通和有符号差分是本轮固定诊断统计。新频带不用于选系数。差分末行/末列复制相邻已定义差分以保持同形状，两模型和 GT 一致处理。

ROI 坐标在原标注中存为整数字符串，首轮 ROI Oracle 读取出现类型错误。已按整数语义解析后在独立 CPU 阶段完成全部 Oracle 与剖面统计。完成前已核对所有固定融合计分、投影的未观测恒等性和三份基线回放。失败和恢复记录见 logs 中的 Markdown 文本。另在质量核验中发现 10 个图像最外边界的骨架分叉候选可能受循环邻域影响，已将最外边界连通数归零并刷新区域统计。修正前的中间数据只保留在 logs/detail_before_border_fix，不参与最终报告。新统计脚本留在 scripts，本轮未修改旧工程或历史结果。

主交付包含如下文件。

- `detail_fidelity_by_group.csv` 梯度、高通误差、相关和能量。
- `region_error_complementarity.csv` 区域胜负、分母、来源/组支持和面积贡献。
- `profile_complementarity.csv`、`profile_complementarity_by_group.csv` 固定峰谷与共同有效口径。
- `oracle_upper_bounds.csv` 诊断选择结果，所有行 deployable=False。
- `fixed_fusion_grid.csv` 20 个预登记组合的原协议全量计分，未择优。
- `residual_alignment_by_group.csv` 残差配对、符号与过冲。
- `convex_hull_by_group.csv` 两路预测区间内的 GT 比例和共同偏差。
- `oof_resource_estimate.json` Train 折外 B0 成本设计。
- `feasibility_decision.json`、`minimal_fusion_blueprint.md`、`FINAL_REPORT.md` 结论与唯一优先原型。

每类数值另有 per_patch、ROI 等明细用于追溯。下一步依 GO-B 停留在局部可识别性审阅，后续训练需单独批准。没有读取封存500或 MAP 最终测试集，没有 8×8 混合计分，没有外网或依赖安装。
