# 当前score参数化审计

当前链包含三个有限步对象：exact OU闭式扰动分布、exact OU条件后验均值目标、Euler反向SDE随机转移。逐函数行号和SHA见code_location_and_units.csv；原代码只读。

令 $s=50/255$, $h_i=\theta_i\Delta$, $a_i=e^{-\sum_{j=1}^i h_j}$, $b_i^2=s^2(1-a_i^2)$, $g_i=2s^2h_i$。旧网络输出记为 $z$，代码转换 $s_z=-z/b_i$，Euler均值 $m_E(z)=(1+h_i)x_i-g_i z/b_i$。

训练loss是 $|m_E(z)-m_q(x_i,r_0)|$ 的元素平均，并不是epsilon MSE。条件目标 $m_q=E_q[x_{i-1}|x_i,r_0]$，来源于exact OU前向核。对给定训练对，该L1的零误差解为

$$z_{old}^*=\frac{b_i}{g_i}[(1+h_i)x_i-m_q(x_i,r_0)].$$

它与条件扰动epsilon $(x_i-a_i r_0)/b_i$ 一般不同。可以把旧输出定义成“经Euler均值重参数化的有限步转移均值预测量”；这并非自动乘错单位，也不意味着网络必然无法补偿均值差异。但把它直接解释成连续边际score缺少证明，Euler随机方差仍未与exact有限步反向核配对。

群体层面L1最优为目标的条件中位数，通常不等于期望；Gaussian条件目标中二者可相等，不能外推到真实PAM。旧checkpoint不被重命名为标准epsilon模型。

## exact条件后验与Euler差异

设 $A=e^{-h_i}$, $B=a_i$, $C=a_{i-1}$，则

$$u=\frac{A(1-C^2)}{1-B^2},\quad v=\frac{C(1-A^2)}{1-B^2},\quad m_q=u x_i+v r_0.$$

用前向条件score代入Euler得到

$$m_E(s_{cond})=[1+h_i-\frac{2h_i}{1-B^2}]x_i+\frac{2h_iB}{1-B^2}r_0.$$

因此 $m_E-m_q=\delta_x x_i+\delta_0 r_0$，其中

$$\delta_x=1+h_i-\frac{2h_i}{1-B^2}-u,\quad\delta_0=\frac{2h_iB}{1-B^2}-v.$$

在固定非奇异时间、步长趋零时，$\delta_x=-h_i^2/2+O(h_i^3)$、$\delta_0=O(h_i^3)$；端点需使用完整公式，不能把非一致渐近展开当作边界证明。逐时间数值见finite_step_target_gap.csv。两种单步均值不是天然相同。

旧smoke std42、zero std45和GT条件oracle结果继续仅作历史诊断。本阶段无新PAM forward，不以Gaussian测试替代真实PAM验证。
