# Terminal-step 公式与训练实现审计

数值及四卡DDP单元测试PASS，详见terminal_formula_unit_tests.json。只使用internal_train样本和scratch模型，优化器更新0。

原源码：pam_common.py build_model/build_sde；sde_utils.py IRSDE.mu_bar L172、sigma_bar L175、sde_reverse_drift L181、get_score_from_noise L190、score_fn L193、generate_random_states L315；基类reverse_sde_step_mean L44；P15 formal_worker.py L119–129。源文件SHA见asset_inventory.csv，实际调用原类方法。

forward marginal：x_1=mu+(x0-mu)*exp(-theta_cumsum[1]*dt)+sigma_bar[1]*epsilon。模型输出noise n_theta(x_1,mu,1)，score=-n_theta/sigma_bar[1]。A1终态mean=x_1-[theta[1]*(mu-x_1)-sigma[1]^2*score]*dt。本轮新增项直接调用reverse_sde_step_mean，与sampler在相同x_1/condition/权重上逐值核对，未猜换参数化。

张量[1,1,256,256]，模型FP32，GT/LQ uint8→FP32/255；输出Raw不裁剪。训练t=1前向边缘分布与推理前99步到达的terminal state分布不同，因此明确称为**terminal-step proxy supervision**，不是完整100步最终输出监督。

原基础loss保持mean(abs(reverse_sde_step_mean(x_t, -noise/sigma_bar(t), t)-reverse_optimum_step(x_t,GT,t)))。时间步torch.randint(1,101)，原forward noise原样使用；基础训练每步global4张。原Lion lr4e-5、beta .9/.99、wd0；两臂相同50k余弦eta_min1e-7；无AMP、无EMA、无梯度裁剪、无在线增强。

E1每update仅对独立RNG选出的1/4全局样本增加HP，独立Generator生成t1噪声；不改变base RNG。DDP按四rank平均梯度，选中rank的lambda*L_HP乘world_size4后合并基础loss，使全局额外梯度恰为lambda*单张HP梯度，非再除4。HP blur用float64、Gaussian sigma1/2、truncate4、scipy reflect含边缘对称，数值对照误差见JSON；全图filter后仅未观测61440像素取均值。
