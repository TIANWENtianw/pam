> 已更新：用户已认可本候选集并授权增强训练，且明确取消项目训练预算限制。当前GPU3首轮20k正在运行。请先读 /data1/tw/xishu/PAM_Training/handoff/PAM_CLEANBRANCH_D4_TRAIN_HANDOFF_20261022.md 与 CURRENT_STATE.json；下文仅为训练前筛选历史，不再代表当前授权状态。

# PAM接续：用户原1/4/5风格的血管数据复筛候选已生成

最新用户指示是“背景更干净，连续分支清楚”，同时适度稀疏且信息充分。不是旧2758质控，也不是继续旧训练。

先读：
1. /data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/moderate_sparse_vessel_qc_v3_20261022/clean_background_v1/清晰分支血管复筛结果与接续.md
2. /data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/moderate_sparse_vessel_qc_v3_20261022/clean_background_v1/selection_protocol.json
3. /data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/moderate_sparse_vessel_qc_v3_20261022/clean_background_v1/CANDIDATE_READY.json和build_receipt.json
4. /data1/tw/xishu/PAM_Training/handoff/CURRENT_STATE.json

当前独立候选数据目录：/data1/tw/xishu/PAM_Training/data/pam_cleanbranch_v3_candidate_20261022。训练252=233主集+19边界（80来源/66组），验证26=24主集+2边界（9来源/6组）。本轮2840画像、729张GT实际目视、278对配对/哈希/隔离检查通过。全量候选GT图册及逐图决策都在/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/moderate_sparse_vessel_qc_v3_20261022/clean_background_v1。

用户原图册1/4/5正向参照已记录，上一级USER_TARGET_REFINEMENT_CLEAN_BG.json含精确文件名；2/3/6对应非目标风格未纳入。本版修正了宽度误排；旧116/15候选保留追溯，不是当前候选。上一级旧PREVIEW_READY/progress/CANDIDATE_READY不能覆盖本轮clean_background_v1。

目前没有任何训练任务，本轮0前向/0更新/0GPU；新训练没有授权，旧双种子20k预算40026已全部用完。不要自动启动、续训或追加种子。当前是小规模候选，还没证明训练有效或足以构成方法创新。

继续数据工作时检查召回遗漏和来源覆盖，保留当前版本后再扩充；保持训练/验证来源组隔离、原灰度与x8配对；不以预测/SSIM筛选GT。不把旧开发子集当新独立测试集。原84仅保留回归；封存500与源MAP不得访问。

只安排服务器任务；不建本地自动化或通知。GPU仅将来获准训练时使用空闲2/3。旧数据、旧训练、旧候选均保持原样。完整实验背景与旧结果见本轮结果报告和旧qc_baseline20k_v1_20261021/final_review.json。
