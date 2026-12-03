# DC-2 OU 桥接公式与真实执行路径

以下针对已归档的 IR-SDE Seed777 100k、draw777、Dev84。置信度为高，依据为冻结源文件、实际包装函数 SHA-256 与运行收据。对应行号及各文件哈希见 `dc2_code_path_audit.csv`。

## 原始过程

定义 x₀ 为归一化干净强度，xₜ 为带噪状态，μ 为冻结 LQ4，y=Aμ=Ax₀ 为模拟真实观测。A 选择零基行列坐标 [::4,::4]，M=AᵀA，U=I−M。每 Patch 4,096 个独立观测，61,440 个未观测位置。近邻扩展重复值参与 μ，约束仅作用于网格观测。uint8 转 float32 后除以 255，预测与 y 在同一数值域。

令 θₜ 为 cosine 调度，Λₜ=Δt·thetas_cumsum[t]，aₜ=exp(−Λₜ)，rₜ=exp(−θₜΔt)。Λ₀=0，Δt=−log(0.005)/thetas_cumsum[100]。σmax=50/255，σₜ=σmax√(2θₜ)，Vₜ=σmax²(1−aₜ²)。运行的初态为 μ+σmax z_T，末端 a_T≈0.005，σ̄_T≈0.196076。这一初态是对前向末端的近似。

```text
x_t | x_0, μ ~ N(μ+a_t(x_0−μ), V_t I)
εθ = model(x_t, μ, t),  score = −εθ / sqrt(V_t)
mθ = x_t − [θ_t(μ−x_t) − σ_t² score] Δt
x_{t−1} = mθ − σ_t sqrt(Δt) z_t
```

网络实际拼接 (xₜ−μ, μ)，每步使用同一 LQ 条件与相应时间嵌入。GT 在训练时构造前向状态和一步目标，在消融推理时只进入离线评分。

- 调度、漂移和前向代码 `/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/utils/sde_utils.py:114–154`、`/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/utils/sde_utils.py:172–211`、`/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/utils/sde_utils.py:315–333`。
- 原始初始化和调用 `/data1/tw/xishu/PAM_Training/experiments/P1_4x4_IRSDE_seed777_formal_20261109_172219/scripts/eval_runtime.py:135–142`，采样循环 `/data1/tw/xishu/PAM_Training/pam_common.py:139–145`。

## 条件桥与实际校正

前向相邻条件状态满足 xₜ−μ=rₜ(xₜ₋₁−μ)+ηₜ，ηₜ 的方差为 σmax²(1−rₜ²)I。给定 x₀ 后 Cov(xₜ₋₁,xₜ)=rₜVₜ₋₁I。代入高斯条件均值并利用 aₜ=rₜaₜ₋₁，得到

```text
b_x = r_t V_{t−1}/V_t
b_0 = a_{t−1}(1−r_t²)/(1−a_t²)
m_* = μ + b_x(x_t−μ) + b_0(x_0−μ)
Var(x_{t−1} | x_t,x_0,μ) = V_{t−1}·σmax²(1−r_t²)/V_t · I
```

在观测坐标上 x₀[M]=μ[M]=y，故 m_*[M]=y+b_x(xₜ[M]−y)。实际 `bridge` 使用冻结代码同型的 float32 指数与平方计算 b_x。`step` 先接收原循环已预测的 score，再计算 `mean=sde.reverse_sde_step_mean(x,score,t)`。观测均值创新为 r_mean=y+b_x(Axₜ−y)−A mθ。λ 为无量纲常数，全部 100 步取 1。实现直接 `cur.copy_(target)`，等价于 m_DC=mθ+Aᵀr_mean，避免显式反演 b_0、重复相减或把 y 填到带噪状态。替换后调用原 `sde.dispersion(x,t)` 一次，使用同一 Euler 方差；同一步内无第二次 score 或噪声预测，下一步按新状态重算。

- 实际系数、变量和调用 `/data1/tw/xishu/PAM_Training/experiments/P1_4x4_IRSDE_DC_ablation_20261110/scripts/dc2.py:4–23`、`/data1/tw/xishu/PAM_Training/experiments/P1_4x4_IRSDE_DC_ablation_20261110/scripts/dc2.py:92–102`。
- 运行确认为 λ=1、未更新权重 `/data1/tw/xishu/PAM_Training/experiments/P1_4x4_IRSDE_DC_ablation_20261110/dc2_status.json`。

## 兼容性边界

在 y=Ax₀ 的模拟里，Axₜ|y 的前向边缘为 N(y,VₜI)。t≥1 直接把 y 写回 xₜ 会消除本来存在的 Vₜ。当前实现是在加噪前对均值做条件校正，同一步的未观测均值与随机项仍沿用原代码。它使测量坐标的**均值**匹配给定 y 的 OU 桥；方差仍为 σₜ²Δt，与精确桥方差不同。因此它是沿用原噪声核的近似干预。μ 条件下训练的 score 遇到改变后的状态，下一步对邻域的输出可以变化，改变方向没有数学保证。

模拟 y 直接来自 GT，λ=1 对应测量均值的完全校正。若真实测量为 y=Ax₀+n，在局部线性高斯近似下，干净估计校正可用 V_est Aᵀ(AV_est Aᵀ+R_y)⁻¹(y−A x̂₀)。各向同性时干净空间比例为 v_est/(v_est+σ_y²)，再乘 b_0 映射到反向均值。v_est 是估计误差方差，需要从训练侧或重复测量标定。当前实验不提供这种标定。
