# PAM 训练 GT/LQ 只读一致性核验

核验日期：2026-11-05（UTC+08:00）。服务器：10.26.37.52。逐文件扫描时间：2026-11-05T13:31:55+08:00 至 2026-11-05T13:32:38+08:00，耗时 43.02 秒。仅在本机新增审计产物。

## 结论与使用条件

**现有 6768 组训练数据可以直接用于既定 IR-SDE 管线的数据输入；本轮未发现需要先修复的数据配对阻断问题。** 该结论要求继续使用冻结训练/开发清单、phase=(0,0)、双轴 stride=8、最近邻重复展开和 float32/255。不需要重建数据、重新配准或改变强度归一化。

6768/6768 训练组与 84/84 冻结开发组均通过。训练集全部 **6,930,432 个观测位置** 的 GT/LQ 差值精确为零；全部 **443,547,648 个 LQ 像素** 均符合标准重复生成公式。PNG 字节哈希与新项目 CSV、IR-SDE 冻结 manifest 全部一致。**本轮没有启动训练、构建模型/优化器、修改数据或历史协议，也没有访问封存 500/MAP。**

“可用于训练”是数据一致性的结论，不是本轮训练授权，也不保证模型一定获得结构收益或每个 GT 亮结构都有血管解剖学依据。结构真实性仍需此前计划中的专家标注和复核。

## 范围、证据复用与读入方式

- 优先读取并保存 `PAM_NAFNet_DCR/audit/` 的数据管线、采样算子、划分泄漏审计及 `audit/evidence/data_verification.json`。本轮清单与旧审计的全部 6852 条准入记录逐条一致，IR 数据 manifest SHA256 也一致。
- 按明确要求，只对当前 6768 训练 + 84 开发配对进行一次新鲜字节哈希/解码扫描；没有重复源 MAP 近重复搜索、E0 评价或模型推理。共读取 20,556 个准入 PNG。
- 数据根：`/data1/tw/xishu/PAM_Training/data/pam_source_rebuild_irsde_v1_20261011`。只解码 `gt/lq/observed` 的 `train` 与冻结 `valid` 名单。新项目 `dev.csv` 对应磁盘 `valid`。
- 文件名、绝对路径、source_id、content_group、split 与 IR-SDE manifest 核对；PNG 用 PIL 原始解码，禁止 resize、逐图 Min-Max、锐化或自动通道转换。整数比较前转 float64，防止 uint8 减法回绕。
- 每个文件读取前后 size/mtime 均稳定；本轮开始/结束的清单哈希相同。代码采用 `python -B` 从 SSH 标准输入执行，服务端无审计脚本落盘；CPU 验证只提取数据函数，不导入训练模块。

## 全量结果

| 检查项 | 训练 | 冻结开发 |
|---|---:|---:|
| 组数 / 通过组数 | 6768 / 6768 | 84 / 84 |
| 来源数 / 检测内容组数 | 282 / 246 | 13 / 9 |
| 文件名重复、缺失配对、训练目录额外文件 | 0 | 清单内重复/缺失均为 0 |
| GT 与 LQ | 全部 256×256，单通道 uint8 | 相同 |
| 原始模拟 observed | 全部 32×32，uint8 | 相同 |
| 全体原始像素范围 / 归一化范围 | [0,255] / [0,1]，全部有限 | 相同 |
| GT/LQ/observed 文件哈希不匹配 | 0 / 0 / 0 | 0 / 0 / 0 |
| 解码 GT 哈希不匹配 | 0 | 0 |
| `observed - GT[::8,::8]` 最大绝对误差 | 0 | 0 |
| `LQ - repeat(GT[::8,::8])` 最大绝对误差 | 0 | 0 |
| 观测点 `LQ[::8,::8] - GT[::8,::8]` 最大绝对误差 | 0 | 0 |
| 同样 float32/255 后上述两图最大差 | 0 | 0 |

范围是整套数据的联合范围，不表示每张图都覆盖 [0,255]。各图的 min/max、均值、标准差、实际哈希、状态和误差均见 [pair_audit.csv](pair_audit.csv)（**恰好 6768 行**）；开发 84 行单列于 [dev_pair_audit.csv](dev_pair_audit.csv)。

空间对应关系直接由 `observed=GT[0::8,0::8]` 及全图精确重复关系证明，未用互相关估计位移来代替严格检查。GT 的坐标 `(y=8i,x=8j)` 对应 observed 的 `(i,j)` 和 LQ 的同一观测坐标；每个 8×8 块取左上观测值。1024/65536=1/64=1.5625%，不是总采样率 1/8。掩膜只在 `[::8,::8]` 为真；其余 LQ 重复像素不算独立观测。

## 真错误、浮点精度与设计差异

| 类型 | 本轮证据 | 判定 |
|---|---|---|
| 真数据错误：错名、错位、错相位、错尺度、坏哈希或错误展开 | 全部准入配对均未发现 | 0 个已确认错误；无配对修复阻断 |
| float32 表示误差 | float32/255 对精确 float64 的最大误差 `2.9685450542160652e-08` | 正常数值精度；同一归一化后的 GT/LQ 观测差仍为 0 |
| GT 与整幅 LQ 存在差异 | 仅稀疏位置有观测，未观测位置用常数块重复 | 预期信息损失；不能把 `abs(GT-LQ)` 当成配对错误 |
| IR-SDE 随机训练状态与 LQ 不相等、可越出 [0,1] | 实际 `generate_random_states` / `noise_state` 代码 | 模型的随机状态设计；不是落盘 LQ 的观测噪声或归一化错误 |
| 先转 GT 再重采样 vs 转动旧 LQ | 12 个固定训练样本×8 D4，72/96 情形不同 | 格点相位的预期差异；必须保留 GT 变换后重新采样 |

## IR-SDE 实际读取与在线流程

追踪三条实际入口及其共享 loader：历史 700k identity/D4、当前保留 source722k 对应 `spatial_frequency_dp4_200k_v1_20261028/joint/checkpoint_20000.pt`、最近已结束的 `clean_fidelity2k_v1_20261104`。本轮读取冻结代码字节并核验 12+26+64=102 条冻结代码引用（64 个不同文件），全部匹配；三条 run 各 5 个核心输入哈希也全部匹配。权重仅使用既有身份记录，本轮未重新读取巨大 checkpoint，也未进行推理。

1. 共同 `read_png/load` 逐文件验 SHA、shape、uint8，验证 observed 和 LQ 的精确生成关系，再转 NCHW float32/255。没有额外 Min-Max、z-score、[-1,1] 映射、锐化或重新插值。
2. 700k 的 `batch('identity')` 从 GT 重生成稀疏 LQ；`batch('d4')` 对最终 uint8 GT 先 rot90/水平翻转，再以 phase=(0,0) 重采样。**该训练函数只读 GT，验证 loader 才读齐三种文件。** 固定样本 identity 重建与落盘 LQ 精确相同。
3. source722k 的实际 `update()` 调用共享 `m.load(...,'train')`，读取落盘配对；D4 code 仅为保持采样 RNG 顺序而消耗，**online_D4=false**。不能因复用了含 D4 的模块就断言该模型开启在线 D4。最近 fidelity 的 `update()` 同样使用 `b.m.load`，没有新增图像增强。
4. 原始 IR-SDE 目标在训练时由 GT 和 LQ 构造随机 `x_t`，以 LQ 作 `mu`；时间均匀取 1…100，sigma_max=50/255，cosine，eps=.005。推理由带噪 LQ 开始，走原始 100 步 EM，不把 GT 输入推理链。722k 还继承了端点像素/频谱目标，fidelity 为后续分支设计差异；本轮不调整任何目标。

源代码行号、调用链与公式详见 [pipeline_comparison.md](pipeline_comparison.md)。

## Train/Dev 隔离与 104/84 目录差异

Train/Dev 的 source_id、检测 content_group、GT PNG 哈希、解码 GT 哈希、LQ/observed PNG 哈希交集全部为 0。训练每个来源有 24 个裁片，共 282×24=6768；两边 GT/LQ/observed 文件哈希各自在集合内也唯一。该结论限定于准入训练/开发样本。

`valid` 三种目录各有 104 个文件；冻结开发名单只有 84 个，额外的 20 个文件名在三种目录一致。已查回 `source_clean_match_v1_20261011/crop_quality_review.json`：**这 20 个均有历史 quarantine 决策，且记录的 GT 哈希与旧 metadata 相同。** 历史理由统计：`ambiguous_nonbranching_diffuse_or_particulate_mass`：13 组；`visible_straight_line_and_block_discontinuity_artifact`：7 组。旧自动 `clean_accepted=True` 并不覆盖后续图像复核决定，不能误称这些文件因自动代理阈值失败而被排除。

这是保留在盘上的历史排除样本，未被当前 loader 使用，**不构成这 6768 训练组的错误，也不应删除或重新纳入开发集。** 本轮只检查这些文件的目录名与历史 metadata，未读取其像素或新算文件哈希；清单见 [excluded_valid_inventory.csv](excluded_valid_inventory.csv)。若未来改用 glob 扫 `valid`，会把开发口径从 84 变成 104，必须先保留按冻结清单加载的约束。

content_group 是历史配准重叠检测形成的分组，不是经核验的动物/体数据/采集批次 ID。没有重新读取源 MAP 或做完整近重复检测；不能据本轮宣称动物层面独立或 Train/Test 隔离。Fixed-26 仍是 84 开发样本的子集，封存测试集未访问。

## 既有预处理与结论边界

已复用既有生成链并对照当前代码：处理后的 JPEG → 训练旋转 −30/0/+30°、开发 0° → 合法区域 256 裁片 → 邻域亮度 gain → uint8 量化 → 已有离线翻转/转置 → 最终 GT → 稀疏采样 → 最近邻 LQ。训练和开发均已有亮度 gain，范围 [0.8,1.25]。当前读取阶段不再添加光度增强。`data_ops.py` 中存在的 raw_map_preprocess（含百分位/CLAHE）不在本 rebuild 调用链中，不能由函数存在推定本批数据调用了它。

新鲜扫描确认 GT 全像素均值/标准差：训练 0.16393090/0.21876091，开发 0.07325191/0.11674200，与旧审计一致。分布差异及 JPEG/gain/量化是已有数据域属性，不能擅自修改，也不能仅凭均值认定模型失败原因。observed 是从最终 GT 合成的 32×32 模拟观测，不是独立仪器原始观测；更上游物理强度和组织标注仍未核验。

## 固定样本与验证

固定种子 **20261105**，按训练 GT 平均强度排序分四层，每层以 NumPy PCG64 抽取 3 个不同内容组，12 个内容组全局互异。抽样不用预测结果，清单和算法已保存 [sample_selection.json](sample_selection.json)。这种抽样用于可视核验，不代表 246 个内容组的结构统计覆盖。

[固定样本审核入口](fixed_sample_visualizations/index.html) 提供 12 张六联图、3 张汇总 PNG 和汇总 PDF；每例同时提供原 PNG 与 float32 数组。GT/observed/LQ/绝对差统一显示 [0,1]；观测有符号差固定 [-1,1]。坐标 x=列、y=行，原点左上；不进行逐图增强。`abs(GT-LQ)` 是欠采样差异；后两列才是配对误差，均为 0。

已检查三张汇总图的样本标签、图像完整性、差图含义与固定范围，属于助手显示 QA。**专家血管标注仍为 PENDING**，见 [visual_review_status.csv](visual_review_status.csv)，未生成结构真实性统计。

- 全量 6852 组数组/哈希验证通过；所有观测位置均已检查。
- CPU 执行实际 AST 提取的 read_png、load、transform_gt、batch；12 个实际样本读取一致，96 次 identity + 96 次 D4 验证通过，无模型或优化器构建。
- 本地 **14/14 项验证通过**，涵盖正确配对、错误 phase/stride/转置、单点观测与非观测篡改、raw_obs 错误、uint8 回绕、浮点精度区分、哈希改变、全量计数、实际 loader/D4 和冻结输入。证据：[test_results.json](test_results.json)、[loader_check.json](loader_check.json)。

## 阻断项与后续约束

**当前数据配对阻断项：无。** 下一次获准的 IR-SDE 实验可复用现成 6768 组，保持冻结的 train/dev 名单和已有归一化/采样协议。不能以目录内容替代清单；也不能将 online D4、SDE 随机状态或既有 gain 当作数据错误而“修复”。

待人工工作是血管解剖学真实性及薄支/双峰候选确认，不影响本轮配对通过判定；对真实采集退化或动物层面泛化的结论，仍缺上游原始强度/对象 ID 证据。这些边界不由启动新训练解决。本轮到报告交付即停止。

## 冻结身份与交付索引

| 本轮复核清单 | SHA256 |
|---|---|
| `train.csv` | `517deb8ef73f46dd528cff739741a866bfa88372a077e934e4c0c1d0e427826b` |
| `dev.csv` | `b5b5888fc71ac45791700240e5eef59a9943630697208a2e539e3a7512c6172c` |
| `dataset_manifest.jsonl` | `2c22fdf2c99dfa7cc5796088e114c12b4a5faffe2ecc9e98de7318b1f3601029` |

- [pair_audit.csv](pair_audit.csv)：6768 训练行，62 个字段；[CSV 字段说明](CSV_SCHEMA.md)。
- [pipeline_comparison.md](pipeline_comparison.md)：实际调用链、阶段与设计差异。
- [audit_summary.json](audit_summary.json)、[fresh_audit.json](fresh_audit.json)：摘要及逐行原始结果。
- [code_hash_verification.csv](code_hash_verification.csv)：102 条代码冻结引用，0 不一致。
- [样本审核入口](fixed_sample_visualizations/index.html)、[历史排除清单](excluded_valid_inventory.csv)、[人工复核状态](visual_review_status.csv)。
- `remote_pair_audit.py` 是本轮只读全量扫描源码；`remote_loader_check.py` 是实际函数 CPU 验证模板，SAMPLE_NAMES 由 sample_selection.json 的固定名单替换后经标准输入执行。原始脚本未上传服务器。
