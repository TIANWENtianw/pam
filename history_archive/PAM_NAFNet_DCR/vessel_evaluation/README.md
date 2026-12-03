# E0 固定 ROI 结构评价

只使用现成的 Dev84 原始浮点输出，无模型加载、训练或推理。主要入口是 `FINAL_EVALUATION_REPORT.md`。不可把助手筛查或自动数值候选视为独立人工解剖复核通过。

## 输入与运行

`evidence/` 保留四份原始 NPZ、81 ROI 清单、59 张既有图和协议、状态、下载哈希。不会读取封存测试。

依赖：Python 3.12，NumPy、SciPy、Matplotlib、Pillow、PyMuPDF。具体本次环境版本见 `environment.json`。本工作区使用隔离的 `tmp/e0_deps`；在其他位置安装 `requirements.txt` 后可直接运行，脚本中的可选本地依赖路径不存在时不影响正常包导入。

```text
python test_metrics.py
python select_gt_lines.py
python evaluate.py
python additional_checks.py
python make_figures.py
python audit_figures.py
```

`select_gt_lines.py` 只打开GT和样本名。选线文件存在时核对协议哈希并复用，不更换GT线。`evaluate.py` 只评价浮点数组，将独立人工复核字段初始化为待复核，写入现有输出目录。人工复核开始后，应把填写过的 `structure_review.csv` 另存版本，或在新结果目录复算，防止初始化覆盖人工意见。`finalize_report.py` 写入本轮助手总览筛查说明和报告；不是人工判读工具。

## 输出语义

- 每种方法逐ROI、逐线单独记录；IR-SDE 777/888分别评价，聚合时仅平均标量。
- 空白数值配合状态字段表示无法计算，不是0误差。无合格GT线的ROI仍有N/A行。
- `profile_status=valid` / `pred_status=valid`仅说明数值条件合格，不等于解剖身份已确认。
- FWHM使用GT公共基线与各曲线自身峰高的半高交点，不能换成默认半prominence而不更换协议版本。
- Branch F1/clDice接口必须传入经过核验的血管/分支GT；不允许将采样mask或阈值伪标签作为GT。没有可靠掩膜时当前为N/A。
- `local_excess_cases.csv` 的强度超额可以来自位移、宽化或伪结构；不能自动命名假连接。

源码自检、图形几何/字体/碰撞审计见 `qa/`；9张固定组总览与具体重点例的助手筛查说明不替代独立人工复核。
