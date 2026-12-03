# 配置与代码差异

| 项目 | 冻结722k参考 | Control2k | Candidate2k |
|---|---|---|---|
| 初始权重 | 原722k，保持封存 | 同一722k | 同一722k |
| 主干 | 原ConditionalNAFNet，76604929参数 | 相同，全主干更新 | 相同，全主干更新 |
| 新增模块 | 无 | 无 | 39896参数观测/Mask多尺度分支 |
| 条件输入 | 入口`[x_t-LQ,LQ]` | 相同 | 相同，另从LQ无损提取32×32观测及已知固定Mask |
| 注入 | 原intro | 相同 | encoder四层及middle前，各自零投影残差 |
| 训练目标 | 历史后段联合reverse-step L1及端点像素/频率项 | 原reverse-step L1 | 同Control，无附加损失 |
| 原参数Lion动量 | 冻结 | 668组全部继承 | 同Control；新参数动量从零开始 |
| 调度 | 原20k时刻状态冻结 | 继承Tmax200000、epoch20000，继续2000 | 同Control，无新分支LR倍率 |
| batch | 历史4卡×1 | 单卡2×2累积=4 | 同Control |
| 样本序列 | 历史源PCG64状态 | 继承源状态继续抽样 | 同Control |
| 训练时间与噪声 | 历史四rank独立流 | 新明确共享种子12345 | 同Control，逐步比对 |
| 空间变换 | 722k后段冻结GT/LQ，无D4应用 | 相同，仍消费旧D4标签以保留抽样流 | 同Control |
| 精度 | 源float32 | float32，AMP/TF32关闭 | 同Control |
| 正式更新 | 0 | 2000上限 | 2000上限 |
| 预检optimizer更新 | 0 | 0 | 0 |
| 开发集选点 | 原已确认722k | 只评价固定2000步终点 | 同Control |
| 推理 | 原EM100，mu=LQ，50/255，cosine，eps=.005 | 完全相同 | 完全相同 |
| 评价 | 既有Raw强度与GT固定几何 | 同一代码、Dev84/9组与777/888 | 同Control |

所有原项目源码、旧权重和数据保持只读。候选通过独立`ConditionedDenoiser`包装，在原forward的四个encoder和middle输入上增加残差；该分支没有GT形参。新增文件的完整差异见`code_diff.patch`，实际运行身份见`frozen_code.json`。本目录的CPU评价与图形准备不属于训练代码改动。

本轮保持既有源/NAFNet的Raw SSIM checkpoint选择历史；不会用新结构指标回选旧权重，也不会对两组2000步中的中间checkpoint重新排名。唯一新checkpoint是各自固定预算终点。
