# 数据管线与数值尺度审计

实际执行链未发现训练/推理归一化、通道或空间配对不一致。B0 与 IR 共用 Fold1 Pairs，仅支持 Train，GT/LQ4 均为 float32/255；无裁剪、增强、resize 或逐图归一化。输入范围由 uint8 固定到 [0,1]。IR 的状态可因 SDE 噪声越界，这是状态定义，不是输入 /255 漏做。

`/data1/tw/xishu/PAM_Training/experiments/P15_DC_OOF_fold1_20261113/fold1_b0/scripts/common.py`，`Pairs`，L85–125，SHA-256 `e11925124f8df8354b96a3d32f1798586a34d94e9cda5d875b74e3000620eb2b`

`/data1/tw/xishu/PAM_Training/experiments/P15_DC_OOF_fold1_20261113/p15_infer_worker.py`，`main`，L99–126，SHA-256 `edd48b594a08816547bb78674e6acf5a1c70a5979511e7d7ed84cfad8d815654`

B0 输入1通道；IR 外部状态/条件各1通道，网络内拼接 state−condition 与 condition，实际卷积输入2通道。两路均不把 mask 作为额外网络通道；mask 只用于独立 DC 回填。256×256 已能整除16，architecture padding 不额外增加边缘。所有预定义组和逐步 batch 由 training_curve_metrics.csv 与 compute_budget_comparison.json 进一步复核。

配置里继承的 Dev84、旧 eval_plan 和 val_every 不应视为已执行。它们不进入当前 Fold1 训练/推理选择路径；本轮未读取 Dev84 图像、指标或封存测试集来调参。

## 实际输入分布

| 数据/聚合 | GT mean | GT std | LQ mean | LQ std | LQ未观测MAE |
| --- | --- | --- | --- | --- | --- |
| Train/pixel_micro | 0.15820172 | 0.21322253 | 0.15820515 | 0.21321556 | 0.05042434 |
| Train/source_group_macro | 0.16264946 | 0.18360243 | 0.16265232 | 0.18358123 | 0.05109057 |
| Heldout/pixel_micro | 0.18344594 | 0.23561221 | 0.18340791 | 0.23558651 | 0.05414897 |
| Heldout/source_group_macro | 0.15741667 | 0.18527369 | 0.15740336 | 0.18527576 | 0.05123139 |

已只读核验全部6768张Train/heldout的GT/LQ4共13536个payload哈希与nearest-repeat4关系，所有观测点相等。这里是数据分布moments，不是逐图mean/std归一化参数；两模型使用相同数据。分布差异本身不证明IR差距根因。
