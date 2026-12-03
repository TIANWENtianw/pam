# P25.1-R3A Stage A CPU状态预检

预检PASS。最新用户明确授权“先做Stage A的CPU预检……通过后允许GPU0训练”，并将新增GPU预算提高到900秒；已记录条件授权与修订，不重复申请许可。StageB仍必须在全部恢复指纹及资源门槛通过后才执行Update101。

## 唯一起点及完整状态

从R3 deliverables manifest与checkpoint hash manifest唯一定位累计Update100：`/data1/tw/xishu/PAM_Training/experiments/P25_1R3_synthetic_OU_fit_20261119/checkpoints/synthetic_update100.pt`。文件SHA `7b2ee5731c13188cc1affc884f03ecb410a89472d487aa4ba8a2b7d2d0ddeff4`；模型coreSHA `90e0d2a67d558b24878bf42b55cefdd3ca986d21ad8f0b857a2a489bd2893d29`。不是P25.1真实PAM Checkpoint100。

CPU以meta结构骨架加to_empty恢复数值参数，未重新随机初始化或执行模型forward。模型、AdamW、Scheduler的恢复指纹与原保存状态逐位一致，668个moment形状和参数顺序一一对应，step均100、Scheduler last_epoch100及step_count101。Update101首步LR=3.902357750008832e-05；继续原CosineT1000/eta1e-7，不重置LR或Scheduler。

Python、NumPy和CPU Torch RNG已在CPU恢复并验证。保存的CUDA RNG ByteTensor已核验存在、dtype和fingerprint；CPU阶段没有初始化CUDA，CUDA RNG将在GPU进程中应用，并在Update101前与全状态指纹比较。此时不预先声称GPU恢复成功。

## 数据及顺序

复用R3原28个合成数组、原train4场/val4场、全部x_tau及LQ4/M4/B0，SHA与数组字节hash均一致。不生成Gaussian、不重新采样mask、不新建替代数据。节点39/95、原B4、FP32、epsilon MSE、固定条件、解析容差不变。

R3没有独立sampler/iterator state，已明确记录缺失，不能声称整条训练轨迹逐位连续。其源代码、100步planned schedule与实际调用账本证明采用绝对更新奇偶规则：奇数[39,39,95,95]，偶数[95,95,39,39]，字段恒0..3。下一步是101奇数；101..500全部批次已列入continuation_schedule.json，没有重跑1..100。

## 预注册限制

只新增最多400次，累计至500；新增GPU进程预算900秒包含恢复、数据读取、训练、评估和Checkpoint保存，900秒来自最新用户指令，替代文档600秒。Update100基线直接复用R3保存数据，不新增forward。新评估125/150/200/300/400/500；共400训练batchforward+24evalbatchforward，400backward/optstep上限。Train/Val各tau和逐字段完整报告。

PASS完全复用R3主验证阈值，两tau均需MSE≤0.25、Pearson≥0.90、beta1/stdRatio在[0.8,1.2]、abs(beta0)≤0.05、优于Zero且解析/finite通过；另完整报告Train/Val差异，不发明新的差距阈值。平台期采用最后连续3区间、每tau相对MSE改善0≤d<1%、absΔbeta1<0.01、absΔstdRatio<0.01，两个tau都满足才标记。PASS优先；平台仅是观测标记。

CPU source/data/state预检通过，GPU0空闲。保留所有R3源资产。没有PAM输入、原P25.1模型加载或K16；原NO-GO不变。900秒并不授权累计超过500或自动修改结构、lr、batch、precision；不自动重启。
