# B0 正式训练接续

服务器10.26.37.52，用户momi。项目 `/data1/tw/xishu/PAM_NAFNet_DCR`。不在文件中存SSH密码。

当前run：`runs/B0_formal_50k_seed12345_20261104`，独立控制器PID2958851，物理GPU2。启动后已核实159次更新有限，AMP scale65536，尚无异常。训练速度前100步约0.217秒/步；20k约1.2小时、50k约3小时，另加验证/导出，属于初始估计。

唯一正式任务：标准官方NAFNet width32、17,110,753参数，单输入，无时间条件，从头初始化；6768训练/84开发；L1、AdamW(.9,.9)、weight_decay0、batch2、AMP、lr2e-4→1e-6完整50k余弦。最多50000次成功优化器更新，每1k验证；raw content-group SSIM严格提高才更新best，连续10次不提高早停。禁止加载train16权重/优化器。

当前模型初始化哈希457178903cb842155203e938c81b245b927e7f5e50cda5f39a7c1ac2ae5061f8，初始化优化器状态条目0。新run frozen_files.json哈希710b8a2ea63cfb970994b7ca92c2312a4fc3c9b861f0c3f65fece36e7dc2646b。以服务器实际receipt为准。

先读run的status.json、launch_receipt.json、initialization.json、training.jsonl尾、validation.jsonl、controller.log、failure.json（若有）；不要重复启动。每个更新写training.jsonl；每1k写全84预测/逐图指标、latest完整状态和best。读PROJECT_STATE.json只定位run，实时状态以run/status.json为准。

服务器formal_workflow.py会在20k生成STAGE20K.md/stage20k.json/统一可视化；若早停先于20k，不为凑20k继续更新。结束时自动加载best生成final_best、source/group CSV、linear同样本评价、curves、final_visuals、train32固定训练探针和FINAL_REPORT.md。completion.json的pending_independent_visual_review明确表示仍需人工/独立视觉解释。没有本地定时任务。

原始float32预测NPZ保留；raw与legacy_clip指标分别输出。ROI在预测前已固定为9组各首样本的3×3空间网格，共81个，不能根据模型输出换图。最终可依据GT辨识其中细支/密集/交叉区域，按同坐标描述失配；不把自动指标或锐利外观当作真实解剖恢复。

后续读最终raw预测独立复算、检查完整学习曲线、统一灰度[0,1]/误差[0,.2]视觉，比较linear，分析训练探针与Dev差异但不把不同来源均值差直接作过拟合因果证明。没有访问Fixed26清单或500封存样本，没有旧项目写操作。不会自动加模块、延长预算或启动下一实验。

故障立即保留现场，禁止自动重启。完整恢复入口 `formal_workflow.py resume` 要求latest完整状态/receipt/配置/数据/代码一致且无未处理失败或超出断点的日志；否则明确失败，先核对未落盘更新/预算，不盲目回滚重跑。CUDA异常的failure_snapshot_unsafe.pt仅作取证，不能当成已验证断点。

正式训练完成前不得报告最终B0成功或把train16记忆成绩当正式结果。报告所称“真实对应”限定处理后二维GT的配对保真；独立test、动物批次和JPEG前的物理链仍未明确。

首轮1000步验证及latest/best保存已通过。raw group PSNR23.7124490208、SSIM0.6118481051、MAE0.0405814532、missing MSE0.00590306667；legacy_clip PSNR23.7176952831、SSIM0.6227137550；越界比例0.1565477422。本地独立CPU重算84/13来源/9组，最大指标差3.55e-15。仅为初始运行核验，不调参、不作终点结论。收据formal_first1k_independent_audit.json保存在本地与server run。1000步全流程约210.6秒，后续按此估计20k约1.2小时、50k约3小时（验证/可视化时长可能变化）。
