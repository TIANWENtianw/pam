# S4 新 4×4 数据与结构增量

主目录：`/data1/tw/xishu/PAM_Training/handoff/reports/S4_sampling_comparison/`。

先读 `S4_FINAL_REPORT.md`；数据来源、坐标与解释边界见 `S4_DATA_IDENTITY.md`。本轮已按追加指令生成同 GT 的新 4×4；`legacy_existing4_audit/` 是旧 4500 张文件的独立核验，不是新数据。

## 新数据

`generated_stride4_phase00/` 包含原生 `observed/{train,valid}` 和展开 `lq/{train,valid}`，各 6852 张。GT 保持原路径，不在新目录复制。

| 清单 | 范围 | 后续读取字段 |
| --- | --- | --- |
| `manifest.csv` | 全部 6852 | 来源与完整配对索引 |
| `train.csv` | 仅 6768 Train | `gt_path`、`lq4_path` 或 `observed4_path`，学生参照为 `lq8_path`/`observed8_path` |
| `dev84.csv` | 仅冻结 84 Dev | 同字段；保留开发用途，不并入训练 |

`generated_stride4_phase00.tar.gz` 是该目录的完整便携副本，包含数据 PNG 和三份清单，未包含原 GT。清单中的原 GT/O8/LQ8 绝对路径指向现有服务器冻结数据。新数据不是独立仪器观测。

## 结果

- `S4_PAIR_AUDIT.csv`：6852 组身份、读回、phase00、数值及格点嵌套核验。
- `S4_INCREMENTAL_COVERAGE.csv`：102780 行，每 Patch×3 个固定强度区域×5 个宽度定义；包含首次命中事件、面积、候选像素数和连通域 ID。
- `S4_REMAINING_UNOBSERVED.csv`：4×4 仍未直接命中的同一候选结构。
- `S4_SUMMARY.csv`、`S4_PATCH_SUMMARY.csv`：pooled 统计，以及均值/中位数/标准差/P10/P90/极值和有效数量。
- `S4_DEV84_GROUP_SUMMARY.csv`：9 个内容组，不能当作独立动物样本。
- `S4_ADDED_INTENSITY_*`、`S4_OBSERVATION_*`：新增候选观测和全体 A/B/C 观测灰度分布。
- `S4_WEAK_NEIGHBORHOOD_*`：新增点在原 8×8 弱观测 4 px 邻域中的数量和强度资格。
- `S4_LOCAL_PEAK_*`、`S4_JUNCTION_*`：自动数字结构代理；不是人工血管标签。
- `S4_FROZEN_PROFILE_*`、`S4_ROI_INCREMENTAL.csv`：既有 GT profile 与 ROI 的精确身份、坐标和增量；profile 覆盖固定 9 个 Dev Patch。
- `S4_FRAMEWORK_FEASIBILITY.json`：数据可行性 GO；算法效果尚未测试。
- `S4_VALIDATION.csv`、`S4_ARTIFACT_INVENTORY.csv` 和 logs：最终核验与文件身份。

## 源码与运行边界

新数据流水线依次为 `generate_frozen_gt_stride4.py`、`evaluate_new_stride4.py`、`evaluate_frozen_profiles.py`、`summarize_new_s4.py`、`finalize_s4_delivery.py`。源码位于 scripts；完成结果采用不覆盖写入，不应在现有目录重复生成。仅 CPU、nice +15，增量阶段 3 个单线程数值工作进程，其他阶段单进程。没有模型或 CUDA 导入，不修改既有训练配置。

GT 原值为 uint8，主要数值计算使用 float64/255。全局 P75=63、P90=130、弱带 63≤GT<130；数字宽度区间为 (0,2]、(2,4]、(4,8]、(8,+∞)。空候选或零分母比例为 NaN，不能将其伪记为 0% 或 100%。扩大采样带来的观测优势不能等同于学生网络的恢复能力。
