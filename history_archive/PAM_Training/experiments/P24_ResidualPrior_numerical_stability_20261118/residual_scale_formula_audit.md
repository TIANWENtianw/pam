# 残差尺度与逆向采样公式审计

审计时间：2026-11-18T17:46:51.200841+08:00。实际加载代码以p24_code_hash_manifest.json的7个文件SHA为准。逐环节路径/函数行范围、单位和风险见sde_score_parameterization_table.csv。

令 s=50/255，h_t=theta_t*dt，a_t=exp(-sum(theta_1..theta_t)*dt)，q_t=s²(1-a_t²)。当前前向条件分布为 N(a_t*r0,q_t I)，mu=0。网络输出变量叫noise，推理转换score=-noise/sqrt(q_t)；GT条件oracle为-(x-a_t*r0)/q_t。归一化没有额外固定scale，融合不含额外255。

A1是Euler反向SDE：mean=(1+h_t)x+2s²h_t score；t>1再减sqrt(2s²h_t)Z，t=1仅取mean。随机项负号不改变独立标准Gaussian的分布，sqrt(dt)和sigma²的位置未检出代数混用。

训练并非直接epsilon MSE。它令该Euler均值逼近exact OU posterior mean：u*x+v*r0。若oracle采用前向分布真实条件score，两种均值在有限h下不同；因此不能仅凭网络变量名就认为网络被精确监督成epsilon。L1人口最优与条件均值/score间还需额外假设。此处是参数化/离散目标兼容性风险，不能简单定性为乘错单位。

OU exact一步前向因子A=exp(-h)，B=a_t，C=a_(t-1)，u=A(1-C²)/(1-B²)，v=C(1-A²)/(1-B²)。EM与exact posterior差异是有限步长项，消失于步长趋零，当前h_max约0.104并不极小。所测x=.1,r0=.03时逐时间最大均值差见analytic_score_control.json，不能将此个例差值外推为全数据训练偏差。

Gaussian测试使用边际score：-(Cov_t)^(-1)(x-mean_t)，其中Cov_t=a_t²Cov_0+q_t I；它与知道每张GT的conditional oracle不是同一种测试。GT oracle可以强制回到给定目标，未检验非零目标总体方差；旧oracle MAE约2e-7不能替代本次Gaussian边际分布检验。

所有t0 score均不调用：sigma_bar(0)=0，score在此奇异；t=100合法，最后一步1->0遵循A1无随机项。批维时间(4,1,1,1)和score转换已做代数往返，不包含模型forward。

没有发现额外255、重复反归一化、简单dt符号或sigma与sigma²的代数错误。已经复现的问题是原100步精度不足及训练精确后验目标与Euler均值的有限步长不一致；这些不能独自解释42的幅度。严重增长与未学会稳定score的20步短模型接近zero-score控制相符，但未执行新PAM路径，不能宣称已完整排除模型实现/条件问题。

误差阶说明：protocol中的strong_order_EM=0.5是通用Euler–Maruyama保守阶；本线性加性噪声问题可获得更高强收敛阶。本轮精度门槛依据的是独立的精确离散矩递推与目标协方差差异，不以强误差阶选择事后容差；2%门槛未改变。
