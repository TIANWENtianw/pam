# PAM服务器空间清理结果（2026-10-27）

按用户“删除没用/太久/无提升、用于反复方向验证的参数”授权，已完成一次性清理。香港时间2026-10-27 17:06:21核验结束。**删除1666个明确列出的旧`.pt`文件，释放441.52GiB，约474.1GB。** 没有删除训练数据、代码、日志、指标、预测NPZ、样例图或其他tw项目。

|空间指标（GiB）|清理前|清理后|
|---|---:|---:|
|tw总占用|586.07|144.54|
|PAM_Training占用|535.03|93.51|
|/data1可用空间|229.26|670.78|

磁盘使用率94%→81%。执行期间训练仍在正常产生日志/断点，少量新文件会使目录占用持续变化。

## 删除内容

|类别|文件数|释放GiB|
|---|---:|---:|
|已结束实验的冗余中间断点|738|165.57|
|已通过预检/恢复测试快照|93|91.02|
|已淘汰方向的参数|814|164.92|
|已有正式终点的旧滚动备份|6|6.86|
|课程/退火等已淘汰候选分支|15|13.14|

旧700k DDP每5k保存的140份密集模型已精简，保留最终700k、关键里程碑和既有最新别名；该运行释放约75.97GiB。已独立确认无提升的宽度32、课程候选、B细节、梯度、相位/自适应路径、旧质量子集等退役方向参数按清单移除，结果证据保留。其他已结束方向保留最终、最佳或用途未明的代表权重。Net、llm目录保持原状。

## 保留的关键模型

当前endpoint_frequency_match2k实验目录和irsde_full_d4_700k源模型目录完整保留。强D4 direct50k的完整终点包含原始模型、优化器/随机状态和参数平均累积器，仍可恢复平均模型；没有把强平均模型删掉。

- runs/pam_vessel_v1/direct_d4_extend50k_v1_20261025/prefix_seed12345/checkpoint_50000.pt（文件SHA256核验通过）
- runs/pam_vessel_v1/direct_full_d4_match20k_v1_20261024/d4_seed12345/checkpoint_20000.pt（文件SHA256核验通过）
- runs/pam_vessel_v1/direct_full_d4_match20k_v1_20261024/identity_seed12345/checkpoint_20000.pt（文件SHA256核验通过）
- runs/pam_vessel_v1/sampling_curriculum20k_v1_20261026/control_seed12345/checkpoint_20000.pt（文件SHA256核验通过）
- runs/pam_vessel_v1/sampling_curriculum20k_v1_20261026/control_seed23456/checkpoint_20000.pt（文件SHA256核验通过）
- runs/pam_vessel_v1/direct_d4_extend200k_v1_20261025/prefix_seed12345/checkpoint_200000.pt（文件SHA256核验通过）
- runs/pam_ssspam_duke_x8_700k_ddp/checkpoints/step_700000.pt（保留原文件）

计划中保留183份已有参数，清单见deletion_plan.json的retain；运行期间新生成的断点也完整保留。当前训练源700k文件SHA再次通过；当前冻结输入/代码全部未变化，所有保留路径存在，非活跃保留权重的inode/大小/mtime均未改变。

## 当前训练

control：complete，2000/2000；endpoint4：training，550/2000。未发送任何停止训练信号，没有操作GPU任务。独立复核3332条删除意图/完成日志，恰好对应1666项审核计划，无额外路径、无跳过项。旧参数为永久清理，不是移到同盘临时目录；退役方向不能再直接依赖被删权重恢复训练。原冻结协议、权重哈希收据、超参数、指标和预测证据保持原样，不篡改历史以掩盖缺失。

## 后续保留规则

后续新实验建议默认只保留一份最新滚动完整断点、正式终点、明确选中的强基线/最佳模型；必要里程碑在启动前列出，不长期保存每500/1000/5000步的全部参数。参数平均使用累积器，不另存每次完整快照。

预检完成、精确恢复通过且正式源重新加载确认后，保留JSON证据、哈希和日志，清理成功预检的expected等临时权重。失败现场在问题查清前保留。退役路线保留结果和代码，不继续囤积全套参数。

正在运行实验的冻结代码、协议和保存逻辑未修改，以上规则是后续设计与结项清理依据；没有设置定时清理或本地安排任务。再次清理须先更新活动任务及依赖保护清单，不能直接重跑本次删除脚本。

## 接续定位

服务器记录：/data1/tw/xishu/PAM_Training/maintenance/storage_cleanup_20261027。重要文件为deletion_plan.json、execution_journal.jsonl、cleanup_receipt.json；仅计划中的runs/**/*.pt允许删除。

本地证据：[逐文件计划/保留清单](../maintenance/storage_cleanup_20261027/deletion_plan.json)、[执行收据](../maintenance/storage_cleanup_20261027/cleanup_receipt.json)、[独立日志复核](../maintenance/storage_cleanup_20261027/independent_cleanup_review.json)、[清理后训练状态](../maintenance/storage_cleanup_20261027/training_after_cleanup.json)。
