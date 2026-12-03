# 路线B：有限步转移推导（理论对照，非主训练路径）

同一OU过程的exact前向转移为

$$X_i=A_iX_{i-1}+\eta_i,\quad A_i=e^{-h_i},\quad \eta_i\sim N(0,Q_iI),\quad Q_i=s^2(1-A_i^2).$$

给定R0时，$X_{i-1}|X_i,R_0$为Gaussian，均值为审计中uX_i+vR0，协方差

$$\widetilde Q_i=s^2\frac{(1-C^2)(1-A_i^2)}{1-B^2}I.$$

这个条件分布用到了R0，不能把它的均值直接当作不知R0的生成转移。对Gaussian总体 $R_0\sim N(m_0,\Sigma_0)$，有 $m_i=a_im_0$、$V_i=a_i^2\Sigma_0+b_i^2I$，真实边际反向转移为

$$G_i=A_iV_{i-1}V_i^{-1},$$
$$X_{i-1}|X_i=x\sim N(m_{i-1}+G_i(x-m_i),\ V_{i-1}-G_iV_iG_i^T).$$

测试使用完整矩阵及Cholesky采样，保留二维相关项。这一100步离散转移可作为exact Gaussian参考，并不需要连续score；也不能声称它是已实现的PAM模型。

对于一般真实残差总体，边际反向分布是对R0条件后验的混合。其协方差包含

$$Var(X_{i-1}|X_i,c)=\widetilde Q_i+v_i^2 Var(R_0|X_i,c),$$

还可能有非Gaussian高阶形状。仅预测后验均值并固定使用conditional方差会漏掉第二项；加上Euler随机项同样没有exact匹配证明。因此路线B需要明确的分布参数化/likelihood或可证明的离散模型。对高维PAM，完整相关结构不是从单通道均值头自然得到的。

主路径推荐路线A：复用已有噪声形状输出和SDE，显式改成epsilon MSE及一致连续时钟。路线B仅为Gaussian理论基准，不保留第二套含糊训练loss，也不把B的成功用来宣告A或旧权重通过。
