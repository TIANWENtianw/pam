# 推理路径一致性

已核验真正使用的 Fold1 endpoint，而非旧 eval_plan 中全量 Train6768 的候选。B0=step12000，IR=step100000，实际 loader 都取 state[model]；没有模型 EMA 的选择或更新。每份预测收据包含相同 runner SHA，IR draw777 的 sample seed 规则和100反向步均通过。

`/data1/tw/xishu/PAM_Training/experiments/P15_DC_OOF_fold1_20261113/p15_infer_worker.py`，`main`，L51–80，SHA-256 `edd48b594a08816547bb78674e6acf5a1c70a5979511e7d7ed84cfad8d815654`

`/data1/tw/xishu/PAM_Training/experiments/P15_DC_OOF_fold1_20261113/p15_infer_worker.py`，`main`，L107–136，SHA-256 `edd48b594a08816547bb78674e6acf5a1c70a5979511e7d7ed84cfad8d815654`

模型 eval()、no_grad() 后推理，末尾模型 fingerprint 与起始相同，完成收据保证参数/缓冲无更新。Raw不经过clamp或图像保存函数；后处理只生成另一份DC。配置继承的draw888或旧Dev84计划均未在Fold1实际推理路径执行。CPU审计不重复任何draw或步数设置。

与训练目标配套的同一个IRSDE实现和归一化被调用，未发现源码可确认的训练/推理参数化不一致。没有对模型做形式化正确性证明，也没有将“不见明显错误”解释为排除所有实现问题。
