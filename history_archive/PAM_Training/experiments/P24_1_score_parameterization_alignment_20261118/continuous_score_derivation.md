# 路线A：连续score与epsilon MSE推导（唯一主方案）

沿用真实OU系数 $dX=-\theta(t)Xdt+\sqrt{2s^2\theta(t)}dW_t$、mu=0和图像/255的有符号残差坐标。定义积分时钟 $\tau=\int_0^t\theta(u)du$；在原100段piecewise-constant调度中按原theta与dt精确累加。于是

$$a(\tau)=e^{-\tau},\quad b(\tau)^2=s^2(1-e^{-2\tau}),\quad X_\tau=aR_0+b\epsilon.$$

条件扰动score是 $s_{cond}=-(x-a r_0)/b^2=-\epsilon/b$。反向链需要 $s_{marg}(x,\tau,c)=\nabla_x\log p_\tau(x|c)$。假设噪声独立于 $(R_0,c)$，可微并可交换积分与微分，则

$$\nabla_x\log p_\tau(x|c)=\frac{\int q(x|r,c)\nabla_x\log q(x|r,c)p_0(r|c)dr}{p_\tau(x|c)}=E[s_{cond}|X=x,c].$$

采用epsilon MSE时，群体最优 $f^*(x,\tau,c)=E[\epsilon|x,\tau,c]$，因此 $s_{marg}=-f^*/b$。该目标等价于时刻权重 $b^2$ 的DSM；权重只依赖时间且为正，不改变各时间的群体最优score。L1一般不具有同一条件期望性质。

主适配器 aligned_epsilon_dsm.py 定义：训练前向扰动、epsilon MSE、epsilon↔score转换、同一时钟与反向更新。sigma转换直接调用真实IRSDE.get_score_from_noise的函数体，sigma_bar由明确的连续 $b(\tau)$ 提供。实际漂移与随机项调用项目真实IRSDE方法，而非复制一个只在测试中正确的Euler公式。

新训练时间在 $(0,H]$ 上均匀采样，网络输入 $v=100\tau/H$、shape为B；扰动广播tau为B×1×1×1。状态/输出均为B×C×H×W；真实ResidualPrior为单通道，二维Gaussian测试把两坐标作为向量，使用完整相关协方差。alpha=1、残差归一化恒等，不根据Validation估计scale。

正向物理时间dt内，反向SDE Euler更新为

$$x'=x+[\theta x+\sigma^2s_{marg}]\delta-\sigma\sqrt\delta Z.$$

ODE单独使用 $x'=x+[\theta x+\frac12\sigma^2s_{marg}]\delta$，绝不把删除SDE噪声后的同漂移称作ODE。主SDE在最终子步采用A1定义的无随机项；其偏差包含在解析恢复检验中。

tau=0时epsilon转换不可定义，适配器显式拒绝，不clamp。求解网格仅用正tau，终点状态可到0但不调用score0。新时间定义与历史integer-index不同；旧20步权重不兼容，新网络必须重新训练。本阶段不创建它。
