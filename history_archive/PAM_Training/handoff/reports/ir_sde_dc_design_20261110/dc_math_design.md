# IR-SDE 观测一致性的数学设计

以下以正式 Seed 777 的 100k 运行和 float32 /255 强度为准。x₀ 为干净图，xₜ 为带噪状态，A 测量 x₀，μ 是冻结 LQ4。本次模拟满足 y=Ax₀ 和 Aμ=y。

## 当前前向、训练和反向步

令 Δt=self.dt，Λₜ=Δt·thetas_cumsum[t]，aₜ=exp(−Λₜ)，Λ₀=0，θₜ=thetas[t]。cosine 调度有 101 项。累积量减去 θ₀，Δt=−log(eps)/thetas_cumsum[T]。正式配置为 T=100、max_sigma=50/255、eps=0.005。
对应 `/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/utils/sde_utils.py:114–154`。

```text
dX = θ(t)(μ−X) dt + σ(t) dW,  σ(t)=σmax·sqrt(2θ(t))
x_t = μ + a_t(x_0−μ) + σ̄_t z,  σ̄_t² = σmax²(1−a_t²),  z ~ N(0,I)
εθ = ConditionalNAFNet(x_t, μ, t),  sθ = −εθ/σ̄_t
mθ = x_t − [θ_t(μ−x_t) − σ_t² sθ] Δt
r_t = exp(−θ_t Δt),  b_x = r_t(1−a_{t−1}²)/(1−a_t²)
b_0 = a_{t−1}(1−r_t²)/(1−a_t²)
m_* = μ + b_x (x_t−μ) + b_0 (x_0−μ)
L = mean(|mθ−m_*|),  x_{t−1} = mθ − σ_t sqrt(Δt) z_t
```

训练均匀抽 t∈[1,100]，由 GT 与 μ 构造前向状态；目标 m_* 为代码计算的桥接后验均值。网络输出经有效噪声参数化进入 score，监督直接作用于反向均值。
前向抽样 `/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/utils/sde_utils.py:315–330`，后验均值 `/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/utils/sde_utils.py:203–211`，实际损失 `/data1/tw/xishu/PAM_Training/experiments/P1_4x4_IRSDE_seed777_formal_20261109_172219/scripts/formal_worker.py:109–118`。
推理用 noise_state 初始化 x_T=μ+σmax·z_T。这是对训练末端边际的近似。a_T 实测 0.0050000006，σ̄_T 为 0.19607598。反向从 t=100 到 1，返回最后一次更新后的状态，末步仍加入随机项。
对应 `/data1/tw/xishu/PAM_Training/experiments/P1_4x4_IRSDE_seed777_formal_20261109_172219/scripts/eval_runtime.py:131–142`、`/data1/tw/xishu/PAM_Training/pam_common.py:139–145`、`/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/utils/sde_utils.py:44–48`。

由前向关系得到噪声代入估计 x̂₀,ε=μ+(xₜ−μ−σ̄ₜ εθ)/aₜ。一步均值 L1 下的 εθ 是有效噪声参数，干净估计的误差方差未经标定。当前循环直接用 score 更新，未显式计算 x̂₀ 或观测残差。

## A 末端清洁图投影

对原链输出 u，欧氏投影 P_y(u)=u+Aᵀ(y−Au)=(I−M)u+Aᵀy。AAᵀ=I 保证 A P_y(u)=y，且 (I−M)P_y(u)=(I−M)u。观测点与冻结值精确一致；未观测域 MSE、MAE 和未观测弱带 MAE 数学上逐位保持。全图指标、跨观测点的插值剖面以及背景诊断可能变动。整个原反向链保持。
把整幅 nearest LQ 覆盖到输出会将重复填充值当成额外测量，改变未观测域。
100k draw777 的观测域 MSE 为 1.8105202e-05，B0 为 1.7357989e-07。按已归档域误差和 1/16 观测比例，理想末端投影对组等权全图 MSE 的代数降幅为 1.1315751e-06（约 0.0558%）。该数来自代数分解。本轮没有应用投影或重算投影后的评分。

## B 反向均值上的桥接创新

将噪声代入的 x̂₀,ε 直接代入完整桥接均值，可能在 DC 权重为 0 时已改变 Euler 基线。令 b_0>0，定义与原均值一致的 x̂₀,bridge，并只回传观测校正的增量。

```text
x̂0,bridge = μ + [mθ − μ − b_x(x_t−μ)] / b_0
Δx̂0 = λ_t Aᵀ(y − A x̂0,bridge)
m_DC = mθ + b_0 Δx̂0
r_mean = Aμ + b_x(Ax_t − Aμ) + b_0(y − Aμ) − A mθ
m_DC = mθ + λ_t Aᵀ r_mean
x_{t−1,DC} = m_DC − σ_t sqrt(Δt) z_t
```

最后三行与前式代数等价，应用均值创新即可避免显式除以小 b_0 或 aₜ。校正在采样随机增量前，b_0(t) 自然把干净空间的改变量缩放到反向均值。λ=0 恢复原均值；λ=1 使观测位均值等于已知 x₀[M]=y 时的条件桥接均值。同一步内的未观测均值保持，之后卷积可能将变化传到未观测区。保留原随机项及其消耗顺序，转移均值改变而 Euler 方差保持，因此 B 是受控的近似条件链。

无噪声且 Aμ=y 时，Axₜ|y 服从均值 y、方差 σ̄ₜ²I 的高斯分布。直接把干净 y 写入带噪 xₜ 会将该方差压为 0。若在观测状态空间使用精确 OU 约束，应按相邻状态的条件桥接采样，逐步独立重抽边际会丢掉时间相关性。

```text
Var(Ax_{t−1} | Ax_t,y) = σmax² (1−a_{t−1}²)(1−r_t²)/(1−a_t²) · I
```

精确桥方差与现有 Euler 方差 σₜ²Δt 不同。t=1 时精确桥方差为 0，b_x=0，b_0=1。若 B 保留原随机项，λ=1 时最后观测输出为 y−σ₁·sqrt(Δt)·z₁，期望残差方差为 1.3563491e-05（标准差 0.0036828645）。因此 B 的终点观测误差预期并非 0。删除末步噪声、替换桥方差或追加末端投影，应作为单独设臂。

对 y=Ax₀+n，若干净估计误差协方差为 V_t、观测噪声协方差为 R_y，线性高斯近似的校正量为 V_t Aᵀ(AV_t Aᵀ+R_y)⁻¹(y−A x̂₀)。若 V_t=v_t I、R_y=σ_y² I，λ_t=v_t/(v_t+σ_y²)。v_t 是估计不确定度，不能以训练前向方差 σ̄ₜ² 代替。冻结模拟的推导默认且最强设置为 λ=1，λ=0 是工程对照。弱权重的物理尺度需要先从训练侧或真实重复观测标定。

## C 观测似然的软梯度

近似令 y|xₜ 的均值为 A x̂₀(xₜ)，协方差 H_t=R_y+AV_t Aᵀ。把估计协方差在求导时视为固定。

```text
g_t ≈ J_{x̂0}(x_t)ᵀ Aᵀ H_t⁻¹ (y − A x̂0(x_t))
s_DC = sθ + γ_t g_t
m_DC = mθ + σ_t² Δt γ_t g_t
```

梯度作用于带噪状态，残差在干净观测空间定义。随时间的尺度由 H_t、估计 Jacobian 和 σₜ²Δt 决定。高噪端 1/aₜ 及低噪端协方差过小均可能放大更新。现有模型已以 LQ(y) 为条件，把同一 y 当成独立新证据会重复计入观测。这里的梯度只宜视作近似校正项。零噪声是退化分布，直接用 R_y⁻¹ 不成立。需先标定 V_t、R_y 和稳定步幅，并监控弱分支、局部边界和背景过冲。显式网络 Jacobian 版本每步增加一个向量–Jacobian 乘积，额外时间和显存需要实测。
