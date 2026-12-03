# NAFNet-B0 AMP修复后续训继承

记录时间（新加坡时间）：2026-11-04T18:00:01.602263+08:00。记录时步骤5700；实时状态以PROJECT_STATE.json指向的status.json及分段training.jsonl为准。

唯一项目：`/data1/tw/xishu/PAM_NAFNet_DCR`，新标准NAFNet直接监督B0；`/data1/tw/xishu/PAM_Training`是旧扩散项目，只供历史推理读取，严禁混成B0训练工程。

## 已完成

- 原失败现场2518步保留；方案A重建safe checkpoint，不重放或丢弃任何已成功更新。
- A高scale正常skip/backoff，B同批65536成功更新，C跳过期间model/AdamW/scheduler/global_step及RNG不变，D完整恢复与下一次更新bit-exact；3次回退上限测试通过。工程副本共2次更新，正式轨迹不含这2次。
- 安全恢复点：`/data1/tw/xishu/PAM_NAFNet_DCR/recovery/amp_retry_v1/resume_from_2518_ampfix.pt`；SHA256 `0725d4f364b1993aedc7d894cae872d8b0ad8b75d403a26fa3c20ae5fd32aae3`。
- 正式2519是原失败batch（s2d0f197a5494_new009.png, s0290b0703a3f_new004.png），其model/optimizer/scheduler/scaler/sampler/RNG与测试指纹完全相同。
- 已通过3000步常规验证，包含Gradient MSE；下一节点按每1000步成功更新验证。
- 原代码、配置、2000步latest/best、unsafe现场及审计证据均保留。新checkpoint在原run的独立segments/amp_retry_v1/checkpoints下，每500步及首个2519另存；常规每1000步验证后更新独立latest/best JSON指针。

## 先读取

1. `/data1/tw/xishu/PAM_NAFNet_DCR/PROJECT_STATE.json`。
2. `/data1/tw/xishu/PAM_NAFNet_DCR/recovery/amp_retry_v1/ENGINEERING_REPORT.md`、test_results.json、recovery_checkpoint.json、implementation_manifest.json。
3. `/data1/tw/xishu/PAM_NAFNet_DCR/runs/B0_formal_50k_seed12345_20261104/segments/amp_retry_v1/status.json`、first_2519_verified.json、latest_checkpoint.json、best_checkpoint.json（若已生成）。
4. `/data1/tw/xishu/PAM_NAFNet_DCR/runs/B0_formal_50k_seed12345_20261104/segments/amp_retry_v1/training.jsonl`、validation.jsonl、overflow.jsonl（若存在）、failure.json（若存在）。
5. `/data1/tw/xishu/PAM_NAFNet_DCR/recovery/amp_retry_v1/postprocessing_manifest.json`、export_selfcheck.json和controller.stdout.log。

## 当前服务器任务

PID `2997350`；物理GPU2；原run `/data1/tw/xishu/PAM_NAFNet_DCR/runs/B0_formal_50k_seed12345_20261104`；分段目录 `/data1/tw/xishu/PAM_NAFNet_DCR/runs/B0_formal_50k_seed12345_20261104/segments/amp_retry_v1`。

不能只看PID存在就判断健康，需核对cmdline、日志时间、实际GPU进程与步骤。不要重复启动原formal_workflow.py，也不要重新运行continue_b0.py创建第二份分段。当前控制器持有原run/controller.lock，且没有自动重启。

## 冻结实验规则

Standard NAFNet width32、17,110,753参数、L1、AdamW betas(.9,.9)/wd0、batch2、AMP、clip1、初始lr2e-4→1e-6余弦、seed12345/采样器12446；Train6768/Dev84，phase00x8，无新增数据或模块。

50k是从原step1起累计成功更新上限；每1000步验证，10次连续raw group SSIM无严格改善早停。跳过/重试不推进optimizer/scheduler/global_step，也不换batch，最多3次scale回退。模型选择不改为PSNR或事后最好的单图。raw与legacy clip分别报告，Patch→Source→Group等权。

## 训练结束后的已配置服务器流程

控制器在结束后调用`finalize_b0_results.py`：完整B0/Linear评价、合并原1..2518与续训日志、曲线及固定81ROI/全84图，按统一84输入与指标推理D4raw/average及722k。历史worker独立进程、只推理、不构建优化器，不向旧目录写pycache；722k固定100EM、draw777/888逐图指标平均，不能把两张预测平均。D4average为固定101权重均值，须和raw及预算差异一起披露。

结果在`/data1/tw/xishu/PAM_NAFNet_DCR/runs/B0_formal_50k_seed12345_20261104/segments/amp_retry_v1/final_results`，自动数值草稿为`/data1/tw/xishu/PAM_NAFNet_DCR/runs/B0_formal_50k_seed12345_20261104/NUMERIC_REPORT_DRAFT.md`；独立视觉等复核完成后才生成`/data1/tw/xishu/PAM_NAFNet_DCR/runs/B0_formal_50k_seed12345_20261104/FINAL_REPORT.md`。图像以灰度0..1、raw误差0...2统一显示，无锐化/局部增强。仅图形QA使用独立figure_deps，训练环境依赖未替换。

**自动数值报告会明确标记视觉复核待完成。不得将它当成整个研究阶段完成。** 必须查看figure_status.json、historical_evaluation_status.json及export_completion.json；任何失败都要处理并保留证据。

## 后续Codex必须完成

训练运行时只核查现有进程，不再发起模型训练。若异常，先保留新failure/日志和最后已验证checkpoint，停止并核对优化器实际步数、pending batch及采样器，不能盲目从旧2000步或原unsafe重启。本版本对首次2518恢复完成证明，后续任何新异常需要针对新现场验证。

训练结束后独立复算最终逐patch/source/group指标，核查完整日志步数和最佳checkpoint选择；检查统一历史推理是否成功。逐图填写固定ROI的visual_review_checklist.csv，重点判读弱细支遗漏/断裂、密集融合/宽化、暗间隙填平、错误连接、假血管和亮度/背景保真，明确成功与失败案例的ID与坐标，再完善最终报告。SSIM或Gradient MSE均不能替代这些判断。自动PDF/布局检查也不能替代图像结构复核。

所有B0证据完整且视觉/历史比较落实后停止，等待用户的下一阶段研究决定；本阶段不开发创新模块、不追加种子、不扩大50k上限、不访问封存500/MAP、不启动新扩散训练。不设置本地自动化或通知。
