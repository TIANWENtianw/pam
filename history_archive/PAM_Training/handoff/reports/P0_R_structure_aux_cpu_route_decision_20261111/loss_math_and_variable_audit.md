# 损失、变量和基础项审计

## 实际历史公式

IR-SDE 的教师一步均值 m_* 由同一 GT、带噪状态 x_t、LQ 条件 μ 和时间步 t 计算。网络的有效噪声输出经 score 参数化形成预测反向均值 mθ。原监督为 e_t=mθ−m_*，L0=mean|e_t|。S0/S1 延续同一残差。NAFNet-B0 的原目标是 mean|pred.float()−GT|，作用在归一化干净输出图像。两者均为 L1，作用变量不同。

原 S1 的代码先令 a=|e_t|，base=mean(a)，aux=sum(w·a)/sum(w)，再取 (base+α·aux)/(1+α)。因此像素相对 L0 的系数为 (1+α·w/mean(w))/(1+α)。α=0.753101123551，w 是冻结的局部双尺度亮对比及强度门。平均系数严格为 1，有正增权就会有负增权。S2 仅为上一轮 CPU 候选，实际统计代码计算 h=w−1、κ=α/[(1+α)mean(w)]，暗区外用 1+κ(h−mean_active(h))，暗区系数为 1。此等式与文档 W=1+κS(h−mean_S(h)) 在二值 S 下相同。没有活动位置时全 1。两个历史系数均在 Patch 内重新分配总质量。

- 原 IR-SDE `/data1/tw/xishu/PAM_Training/experiments/P1_4x4_IRSDE_seed777_formal_20261109_172219/scripts/formal_worker.py:109–118`。
- 原 B0 `/data1/tw/xishu/PAM_Training/experiments/P0_4x4_NAFNetB0_seed777_20261109_001647/scripts/train_b0.py:134`。
- S1 权重和目标 `/data1/tw/xishu/PAM_Training/experiments/P2_4x4_IRSDE_S0S1_seed777_gpu0_20261110/scripts/calibrate.py:5–21`、`/data1/tw/xishu/PAM_Training/experiments/P2_4x4_IRSDE_S0S1_seed777_gpu0_20261110/scripts/train_pair.py:80–86`。
- S2 核验函数 `/data1/tw/xishu/PAM_Training/handoff/reports/P0_P1_background_ridge_validation_20261110/scripts/bg_common.py:83–94`。

## P0-R 待验证目标

对 N 个像素，设 Q=Σq_i，q_i≥0、λ≥0、ε>0。保持原来的绝对值核。IR-SDE 取 e=e_t，B0 取 e=pred−GT。

```text
L = L0 + λ Laux
L0 = (1/N) Σ |e_i|
Laux = Σ q_i |e_i| / (Q + ε)
N · coefficient_i = 1 + λ N q_i / (Q + ε)
```

q=0 时分子为 0、分母为 ε，辅助项和其梯度均为 0。λ=0 时严格回到 S0 或 B0 的原目标。每个像素的显式系数≥原 L1，q_i=0 处精确保持 1/N。没有对整个目标除以 1+λ，也没有让 W 均值守恒。实际优化仍受参数共享、梯度夹角、随机时间步与优化器状态影响，因此不能从系数推出背景误差不升。

Q0 取常数 q=1，验证 Laux=N/(N+ε)·L0 的退化关系，只统一缩放原目标。Q1 取冻结 h=max(w−1,0)，不重新定中心、不以 GT<63 硬清零。原算法中 w≥1，故 Q1 与 w−1 数值一致。暗区仍可能有少量 q>0。Q2 在缺少可独立区分极弱细脊与背景的证据时未定义，Q3 几何门暂缓。
