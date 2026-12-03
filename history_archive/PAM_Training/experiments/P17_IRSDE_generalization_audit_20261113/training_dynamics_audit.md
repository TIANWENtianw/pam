# 训练过程和 checkpoint 审计

已逐行解析 B0 12,000 条和 IR 100,000 条实际训练日志，检查连续 step、epoch/offset、四个样本 ID、LR、loss、gradient。没有读取其他实验的验证结果补成本次曲线。

| 模型 | 更新 | global batch | 样本曝光 | 等效epoch | 每样本次数 | 训练秒 | 4卡GPU小时 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| B0 | 12000 | 4 | 48000 | 9.1743 | 9–10 | 2016.41 | 2.240 |
| IR | 100000 | 4 | 400000 | 76.4526 | 76–77 | 22522.61 | 25.025 |

sample exposure=成功optimizer调用数×world4×local1×accum1；不同SDE timestep状态并不等价于直接重建监督，不能把曝光量当作等难度优化预算。IR比B0多8.333倍数据曝光，但目标、网络宽度、优化器和精度也不同，不能只按100k/12k解释泛化差距。

5232可整除4，sampler每rank1308个索引。已对每个完整epoch的实际日志ID验证：5232个ID恰好各出现一次；无补齐重复或丢失。B0完成9个整epoch+228次update，IR完成76个整epoch+592次update；两路前12000个四样本batch相同。无held-out ID进入训练。

逐步LR按cosine(Tmax=12000/100000)且记录在optimizer step前，与公式step−1吻合，最大绝对差约7e−19。没有按world_size额外乘LR。B0使用AdamW lr2e−4、betas(.9,.9)、clip1、FP16 autocast/FP32 loss/GradScaler；IR使用Lion lr4e−5、betas(.9,.99)、无梯度裁剪、张量FP32且cuDNN TF32允许。配置差异是比较中的混杂因素，不是已证实错误。

B0：首1000步loss均值 0.02322331，末1000步 0.01718181；最大gradient norm 4.15380335。按“当前loss>此前100条中位数5倍”描述性规则，标记 0 次；数值日志未见NaN/Inf。IR的均值还受随机t分布影响，逐t区间分解已保存在training_log_summary.json。无spike不等于证明绝无优化问题。

IR：首1000步loss均值 0.00473286，末1000步 0.00058294；最大gradient norm 0.10975105。按“当前loss>此前100条中位数5倍”描述性规则，标记 0 次；数值日志未见NaN/Inf。IR的均值还受随机t分布影响，逐t区间分解已保存在training_log_summary.json。无spike不等于证明绝无优化问题。

B0的loss是直接图像L1；IR是反向单步均值L1，量纲系数随t变化，两者数值不可互比。IR训练loss下降只能说明该训练目标更好拟合，不能证明重建泛化改善。

**合法训练内validation=NOT_LOGGED。** 实际OOF入口不执行验证；旧配置val_every=5000、val_batches、Dev84/eval_plan均是未执行字段。不能据此宣称每5000步验证或“100k后过拟合”。欠拟合、过拟合、后期退化和最佳checkpoint均为UNKNOWN。

checkpoint选择是训练前规定最终endpoint：B0 12000、IR100000，没有held-out回选依据。实际推理拿state[model] raw权重；没有模型EMA，Lion梯度exp_avg不是EMA权重。保存schema包含模型、optimizer、scheduler、sampler与4rank RNG；B0另含scaler，IR含RNG probe。文件完整性由原子保存、receipt SHA及实际推理加载断言支持。本轮未反序列化payload，因此optimizer内部逐tensor状态未新增独立检查。

`/data1/tw/xishu/PAM_Training/experiments/P15_DC_OOF_fold1_20261113/fold1_b0/scripts/train_b0.py`，`main/checkpoint`，L29–38，SHA-256 `03108da87a98ef72099056c05c7bba06816083f16fd2d951fe5c6629e73a4348`
`/data1/tw/xishu/PAM_Training/experiments/P15_DC_OOF_fold1_20261113/fold1_b0/scripts/train_b0.py`，`main`，L164–189，SHA-256 `03108da87a98ef72099056c05c7bba06816083f16fd2d951fe5c6629e73a4348`
`/data1/tw/xishu/PAM_Training/experiments/P15_DC_OOF_fold1_20261113/fold1_ir/scripts/formal_worker.py`，`main`，L146–170，SHA-256 `f3d60a33ea54e33a1ff0b89c18e6e706ed2c7142b242c7926340eae85000b0d2`
`/data1/tw/xishu/PAM_Training/experiments/P15_DC_OOF_fold1_20261113/p15_infer_worker.py`，`main`，L51–80，SHA-256 `edd48b594a08816547bb78674e6acf5a1c70a5979511e7d7ed84cfad8d815654`

训练启动命令、NCCL world/rank binding和数值backend均有原始记录；源文件与训练冻结hash一致。未找到用于本次训练的完整依赖版本快照，训练时包版本不可仅由当前P17环境反推，记UNKNOWN；本次审计环境版本独立记录于run_config_p17.json。
