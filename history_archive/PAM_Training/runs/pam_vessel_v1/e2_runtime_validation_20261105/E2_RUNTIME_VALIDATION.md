# E2运行时验证：BLOCKED，未发布训练

批次沿用20261105。**当前不满足READY_FOR_TRAINING：四卡验证在首个phase00模型前向探针报错后停止，未重跑。正式优化器更新0次，optimizer.step调用尝试0次；没有启动正式训练。**

## 已通过的部分

读取E2报告、冻结训练方案和实现快照后，将相位算子接入独立运行时代码。未修改历史训练源码。9类初始化检查在四rank均通过：

- 原始冻结输入/代码合同及722k完整checkpoint身份一致，源SHA256仍为`5cd46b345fc400652a759e5cf109418fa89dd36307501a280836e6f518a2231c`。
- 76,604,929参数、668个参数张量严格加载，模型摘要匹配源记录。
- Lion全部668份动量存在、形状正确且有限，优化器及scheduler状态摘要与源记录精确一致；LR为`3.904560206775789e-6`，scheduler仍在20000。
- 四rank原随机状态、共同数据采样器及各副本模型/优化器/调度状态恢复一致。
- 原SDE参数和复合目标**配置**核对通过：reverse-step L1、pixel系数0.025911004188529402、FFL系数0.14801230851354563均保留。完整损失尚未实际执行。
- Control的phase00 GT/LQ张量与历史`m.load`逐位相等，当前mu与新构造LQ的绑定在数据层成立。

逐项及逐rank原始检查记录见`runtime_checks.json`。这里的四rank是同一工程检查的副本，不是四个独立科学样本。

## 阻断：新增验证探针遗漏时间张量设备迁移

四rank分别报告`cuda:0/1/2/3`与CPU设备不一致，错误发生在网络时间嵌入的Linear层。新增[validate_runtime.py](C:/Users/admin/Desktop/xishuciayang/experiments/e2_runtime_validation_20261105/validate_runtime.py:88)直接调用`generate_random_states`后，将返回的CPU时间张量传给CUDA模型。

历史[objective实现](C:/Users/admin/Desktop/xishuciayang/outputs/data_pair_audit_20261105/evidence/code/experiments/pam_source_rebuild_irsde_v1_20261011/study.py:42)在此处执行`t=t.to(gt.device)`；我新增的对照探针遗漏了这一步。**这是本次验证脚本缺陷，不能据此认定722k模型、历史管线或随机相位算子失效。** 模型前向未返回结果，因此也没有得到“不一致输出”的数值证据。

按照本轮“检查失败立即停止”的要求，launcher以非零状态退出后没有重跑，没有重置优化器、修改学习率、删减损失或改变EM协议来绕过问题。测试过的代码及哈希保持原样。必要修复已单独列在`proposed_device_transfer_fix.patch`，**未应用、未验证**；它仅恢复原流程已有的时间张量迁移。修复之后仍须重新通过全部运行时门槛，不能直接发布训练。

## 检查覆盖与未完成项

| 要求 | 本轮状态 |
|---|---|
| 完整权重、Lion、scheduler、原四rank RNG加载 | 通过 |
| 独立数据接线与Control phase00数据一致性 | 通过 |
| Control phase00实际模型前向 | 报错阻断；没有完成输出比较 |
| 原100步EM与冻结722k参考一致性 | 未执行 |
| Candidate关闭机制/强制phase00复现Control | 未执行 |
| 非零相位进入实际SDE mu及网络条件 | 未执行；此前CPU通过不能替代此检查 |
| 两组样本、时间、原始Gaussian噪声及LR配对 | 仅初始状态/LR恢复通过，运行时配对未执行 |
| 完整三项复合损失及有限梯度反向传播 | 未执行，仅配置与源码身份核对通过 |
| 零更新checkpoint落盘恢复及下一次前后向重放 | 未执行 |
| 四卡完整复合目标显存及工程兼容性 | NCCL/DDP初始化通过，完整工作负载峰值未测 |

实际发生四次顶层模型前向尝试，均在时间嵌入处失败；完整前向返回0次，EM终点计算0次，backward 0次。不得将未完成项写成通过。

## 资源、资产与发布状态

启动时四卡各有约6.1GB背景占用、约18GB剩余显存。本轮验证进程均已退出；背景任务没有被中断。共享负载下的初始化成功不证明完整反向传播显存满足要求，也不构成独占环境性能结果。

结束只读核对的18个冻结代码/输入/权重哈希均未变化，原GT/LQ、旧评价协议、722k权重未修改；未访问封存500/MAP，未生成图片或图表。所有写入仅限独立运行时目录，未生成新的模型训练checkpoint。

交付为本报告、`runtime_checks.json`、`training_release_status.json`及必要配置/独立代码/差异。测试代码保留首轮失败现场；建议修复补丁另列且未应用。**发布状态为BLOCKED，ready_for_training=false，释放训练预算为0。本轮停止，未进入正式训练。**
