# PAM下一阶段接续：阶段0完成，未新增训练

更新时间：2026-10-19T18:24:59.983247+08:00（快照，不是实时进程状态）。

先读 `/data1/tw/xishu/PAM_Training/handoff/CURRENT_STATE.json`，再读 `/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/density_stage0_v1_20261019/diagnostic_report.md`、`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/density_stage0_v1_20261019/routing_decision.json`、`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/density_stage0_v1_20261019/B单种子筛选方案.md`。不用依赖此电脑上的聊天记录，原计划DOCX也保存在本run/user_next_stage_plan.docx。

## 当前真实结论

- 旧10k新种子实验已经全部结束并独立复核。seed34567/45678 avgSSIM为0.6586188683/0.6609037632，MissingMSE相对raw降低2.9650%/1.8626%。第二种子不足预定2%，双种子数值门槛失败；六页固定9基础视觉通过，但弱细支遗漏和融合仍在。正式结论 `/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/weight_average10k_confirm_v1_20261019/final_review.json`，旧queue/decision的pending为历史快照，不能当作续跑指令。
- 上一轮20026次优化上限全部使用，剩余0。旧20k均值方案仍为已复核主基线（seed23456：SSIM0.6585634514，MissingMSE0.0055363827），不要用开发集里最高的中间点换主结果。
- 本次Stage0新增优化0、模型前向0，CPU诊断6768训练GT+84开发预测；GT哈希逐一核对。来源内前景占比和SSIM呈负相关，但简单阈值把大片高亮组织当高密度，弱细支又漏掉。高组已占训练71.03%，三组等比例会降到33.33%。因此A和C尚不放行。
- 推荐下一项B细节分支单种子筛选。已有具体设计，尚未实现或实测。建议新上限20013（正式20k+最多13预检），seed23456配对复用原初始化与采样序列，不自动第二种子。当前未确认这项新预算；必须以用户的新明确回复为准，不从文档建议推断无限预算。

## 后续执行顺序

1. 核查有没有后续用户授权/新run、实时GPU和进程，勿重复启动。
2. 若明确授权B20013，先在独立新run固化配置、代码、输入/初始化哈希、硬预算计数与互斥控制；仅使用空闲物理GPU2/3。预检和失败重试的optimizer.step全部计入20013，不能用旧预算。
3. 第一版只加16通道细节与多尺度门控融合，不改抽样、L1、Lion、batch2、20k/原700k调度前缀及5k:100:20k平均。细节见设计文档。零初始化残差头并验证初值输出一致；隔离新增模块RNG，主干初值与训练序列必须匹配。
4. 完成后独立数值与固定9看图。单种子仅筛选，达到既定整体门槛才提第二种子确认；未过就关闭该版本，不自动延长、堆模块或转C。

所有阶段禁止打开封存500/封存来源MAP，禁止GPU0/1和修改其他任务；不设本地自动化或通知。最终独立测试另定冻结与明确授权。

## 文件索引

`dev84_density.csv`、`all_models_per_image.csv`、`train6768_density.csv`、`density_summary.json`、`training_coverage.json`、`source_comparison.json`、`similar_density_cross_source_pairs.csv`、`input_hashes.json`均在本run。图册请用`train_mask_review_final_page1..4.png`；旧版第四列重复GT标签已修正并留收据，不能称训练集预测。开发掩膜三页、相近密度跨来源对照、四组难例和散点图也保留。

本次前的canonical快照在`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/density_stage0_v1_20261019/canonical_before`；原训练代码、冻结结果和封存测试未修改。
