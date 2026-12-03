# 2026-10-19 回家现场复核：B任务已停止，尚未恢复

完整训练日志到700步，status600为旧快照；没有正式训练断点。原账本713次保留，剩19300；保持20k至少需明确新增700（累计20713）。退出码/信号缺失，具体原因尚未证实。请先读 `/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/detail_multiscale20k_B_v1_20261019/home_failure_review_20261019/故障核查与恢复提案.md`。没有重启、没有扩大预算、没有方法终点结论。以下保留先前接续内容用于追溯。

---

# PAM B细节分支20k：回家接续入口

快照2026-10-19T18:48:56.149141+08:00；状态`failed_preserve_scene`。实时信息必须查看本run的queue.json、budget.json、seed23456/status.json和controller_failure.json（如有），不要凭快照重复启动。

run：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/detail_multiscale20k_B_v1_20261019`；代码：`/data1/tw/xishu/PAM_Training/experiments/pam_detail_multiscale20k_B_v1_20261019`。

## 授权与预算

用户2026-10-19明确授权“B，上限20013次”。仅seed23456：正式20000，预检最多13（含重放/计时步），旧预算不复用。当前已保留预算713，剩余19300；预算保留在优化前fsync落盘，失败或不确定步骤仍扣减，不得重置ledger。失败停止、无自动重启，不自动第二种子/额外训练。只选空闲物理GPU3（GPU2检查时被其他任务占用），不操作GPU0/1及其他进程。

## 唯一实验改动

在原ConditionalNAF上加入16通道全分辨率细节分支、最后两个解码尺度上下文投影、门控融合和零初始化残差头；新增6657参数，总76611586，690参数张量。两倍双线性插值使用等价可确定性切片实现，align_corners=False；初始输出须与主干逐像素一致。

主干初值、RNG、采样序列匹配原seed23456的20k run，不从训练后权重微调。6768/84样本、双轴×8、batch2、原Lion4e-5、L1、原700k余弦调度前缀、5000:100:20000的151状态平均不变。主终点20k；不改选5k/10k中间点。对照为原avg20k seed23456，SSIM0.6585634514，MissingMSE0.0055363827。

## 接续顺序

1. 查队列和进程，训练正在跑就等待服务器完成，不重复启动，也不用创建本地定时任务。
2. 若失败，读controller_failure.json与failure_*.json及对应日志，核对预算后再定修复；不得绕过上限自动重试。
3. 完成后读decision.json、numeric_result.md、review/independent_numeric_review.json、review/summaries.json、review/high_proxy_subset.json、review/efficiency.json。
4. 实际查看并核对三页`review/seed23456_fixed9_page1..3.png`，比较GT/稀疏输入/原基线avg20k/B raw/B avg/误差；检查弱分支遗漏、密集融合、偏移、伪亮线。图册生成不等于视觉审核完成。完成后另写final_review.json并更新canonical。
5. 筛选门槛：整体SSIM+0.003、MissingMSE降低≥2%、≥6/9组改善；25图高亮度前景代理子集SSIM不降且MissingMSE不升；固定9无严重新伪影。它不是人工血管密度分组，不能据此宣称拓扑真实。单种子通过也只作筛选；第二种子和消融需另定有限预算，不能自动运行。

阶段0报告在`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/density_stage0_v1_20261019/diagnostic_report.md`。A/C暂缓：阈值掩膜混入高亮组织又漏弱细支，高组已占训练71.03%，简单等比例抽样反降高组曝光。旧10k数值门槛失败、基础固定9视觉通过，正式结论见旧run/final_review.json。

封存500和封存来源MAP始终不访问；不设置本地自动化或通知。服务器控制器仅执行本轮有限流程，断开本地连接不影响它。
