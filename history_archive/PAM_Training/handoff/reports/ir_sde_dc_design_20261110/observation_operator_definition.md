# PAM 4×4 观测算子与掩膜

使用零基行列坐标，定义 (Ax)[i,j]=x[4i,4j]，i,j=0,…,63。两轴间隔均为 4，phase=(0,0)，实际观测坐标从 0 到 252，最后一块覆盖 252–255。
展平后 A 是坐标选择矩阵，AAᵀ=I。Aᵀy 在观测位置填 y，其余为 0。M=AᵀA 对应布尔掩膜，由代码的 `mask[::4,::4]=True` 构造。
每个 256×256 Patch 含 4096 个独立观测、61,440 个未观测像素。

y_raw=GT_uint8[::4,::4]。LQ4 对每个 y_raw[i,j] 做 4×4 重复扩展，只有块左上角是独立观测位置。归一化后 y=y_raw/255，μ=LQ4/255，因此 Aμ=y。
生成入口要求二维 uint8 GT 两轴可被 8 整除，以便核对 8×8 嵌套。本次 256×256 的采样块全部完整。该入口在不满足整除条件时直接断言退出，尾部没有另行补边、裁切或插值规则。
直接从冻结 uint8 GT 取值，nearest/repeat 阶段没有另加噪声、截断或强度变换。PNG 写入经过数值回读检查，训练和推理只做 float32 /255。因此相对冻结 GT，此模拟满足 y=Ax。真实 PAM 获取过程中的噪声和强度误差需要额外标定。

CPU 重新读取 Train 6768、Dev84 84 的 GT、原生 O4 和 LQ4。全部 6852 对通过文件与坐标身份校验。28,065,792 个观测值的最大绝对误差、MAE、MSE 均为 0，LQ 全尺寸重复扩展逐位相等。
逐 Patch 核验见 `observation_operator_audit.csv`。Train/Dev 的 Patch、来源、内容组及编码和解码 GT 哈希交集均为 0。

- 生成与边界处理 `/data1/tw/xishu/PAM_Training/handoff/reports/S4_sampling_comparison/scripts/generate_frozen_gt_stride4.py:54–84`。
- 训练、评价载入与归一化 `/data1/tw/xishu/PAM_Training/experiments/P1_4x4_IRSDE_seed777_20261109_171054_r2/scripts/frozen_pairs.py:73–114`。
- 评分掩膜 `/data1/tw/xishu/PAM_Training/experiments/P1_4x4_IRSDE_seed777_formal_20261109_172219/scripts/domains.py:4–10`。M4 的 uint8 C-order SHA-256 为 `a7ed2e8c4a60bc2bb66eff234e5281fb88365b86699cbaf6f5e4de155c5c26d0`。
- 旧核验引用 `/data1/tw/xishu/PAM_Training/experiments/P1_4x4_IRSDE_seed777_formal_20261109_172219/audit/data_pair_audit.json`。本轮重新核验来源并逐对计算。
