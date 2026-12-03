# P1.9 预检

PASS。完整复核P1.8交付哈希，100张/50组清单SHA不变，draw777 A0/A1/noise直接复用。100k checkpoint/config/原模型fingerprint、GT/LQ4/mask、同子集B0 Raw、依赖版本及backend一致。

新增draw固定为[888, 999, 1111, 2222]，沿用项目validation_seed规则；500个draw/sample映射完整且无全种子/低32bit碰撞。仅GPU0一张，初始无compute进程、显存24110MiB、温度24.0C、功耗30.57W。粗略预算35.3分钟，不承诺固定耗时；60分钟软上限，在样本边界安全停止并记录完成比例。

结构滤波、分层、方向阈值与汇总规则在计算前冻结。内部验证候选组集合仅按group hash预先冻结为157/39组，未使用GT/误差；阶段D才生成并验收未来split，不能追溯称当前权重的validation。

不训练、不修改原资产、不启动其他Fold/F1，不生成图片；服务器独立后台流程不依赖本机网络。
