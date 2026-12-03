# P26.3-N1 K0–K4 执行报告

完成：2026-11-24T01:20:23+08:00。**K0–K4 已完成并通过复核，K5 pilot 未启动。**

## K0：真实结构与设计修订

原ConditionalNAF有76,604,929参数，四级encoder/decoder、36个NAFBlock，256²输入对应1024@16² bottleneck和64@256²高分辨率decoder特征。原模型已有多级尺度及全局通道汇聚；不能把MSC称作首次添加多尺度或全局上下文。原输出为ending(feature)，未加回LQ。新增模型保持该输出语义、时间条件、skip、padding/cropping；独立forward省略了原来未使用的inp_res clone，不改变数学输出，也不将此冗余运算清理归为恢复收益。

MSC插在middle_blks之后，以三条dilation1/2/4的1024通道depthwise3×3分支拼接，再用零初始化1×1融合后残差回注。DRH接64通道全分辨率decoder feature，使用depthwise3×3、pointwise、SiLU和零初始化3×3输出signed correction，只加到原ending输出。两个版本分开实现，没有组合门控或新增损失。历史B3/B4均已CPU strict加载确认骨干兼容；[结构审查](architecture_audit.md)。

## K1：native训练版本

独立native_data保留144个既有训练ID、72个坐标父裁片与原D4。全部从6张原始train source_png裁剪，按原bit编码翻转/转置后重新按x8 phase(0,0)采样及nearest展开；去除旧m52/m61锐化，48张HQ变化，96张与旧版像素一致。PNG写读哈希、坐标、shape、mask和配对逐一通过，独立实现重放144张以及在线D4全部8种变换。

实际采样单位是72个d4=0父图，离线存档144视图不作为144个独立采集样本。valid24继续引用外部已审计native文件；保留冻结6/3/3视野边界，test只有已有ID元数据，没有像素、源图或模型访问。动物/采集session独立性仍未知。见[native清单](native_manifest.json)、[逐图核验](pair_check.csv)和[重建说明](rebuild_report.md)。旧数据、checkpoint和既有结果没有覆盖；233个被引用原输入的哈希、大小与mtime结项复核均未变。

## K2–K3：单模块、复杂度与有界预检

15项CPU单元测试、双seed初始化一致、历史B3零修正兼容、实际梯度和4组完整状态精确恢复均通过。独立几何/MAC核对通过。参数、延迟、显存和训练/验证/存取耗时见[预检报告](smoke_report.md)及[复杂度JSON](model_complexity.json)。

| 模型 | 参数 | 增量 | 单次网络 GMAC | batch1 推理 median / P95 | 训练更新 P95 | 峰值 allocated GiB |
|---|---:|---:|---:|---:|---:|---:|
| N0 | 76,604,929 | 0.000000% | 62.950416 | 40.263 / 40.373 ms | 0.292240 s | 5.538 |
| C1 | 76,604,929 | 0.000000% | 62.950416 | 5009.997 / 5016.281 ms | 0.293265 s | 5.539 |
| N1A | 79,782,401 | 4.147869% | 63.762801 | 40.519 / 40.652 ms | 0.248780 s | 5.570 |
| N1B | 76,610,306 | 0.007019% | 63.294349 | 40.612 / 40.753 ms | 0.249997 s | 5.602 |

本次确实发生**428次一次性诊断优化器更新**，不应写成“全程零更新”；权重已丢弃，1000步pilot和正式训练更新均为0。另有交错测速120次forward，无backward/optimizer。累计保守GPU记账0.098611GPU-hours（约5.92单卡分钟），上限0.5。GPU进程已退出；没有据诊断权重的验证指标挑选模块、checkpoint或声称恢复改善。

## K4：冻结配置与后续预算

[protocol.json](protocol.json)及[配置哈希](config_hashes.json)已冻结：N0/C0为同一个直接监督基线，C1、N1A、N1B各配训练seed12345/23456，共8个唯一run。两seed各有3600步父裁片+D4序列，四方法共享同seed序列和骨干初始权重；创建新增模块后统一reset训练RNG为seed+202，消除额外初始化对随机流的影响。优化器为新Lion，batch2、FP32、无DDP/AMP/TF32、无EMA/权重平均/投影/TTA；N0/N1使用相同pixel L1，C1仅原reverse-step L1。

未来pilot固定1000步，在0/250/500/1000评价及保存，采用固定终点Raw权重。C1另用777/888采样，不能替代训练seed。3600步约100 parent-pass仅是正式训练设计上限，仍需pilot后确定并冻结；不自动续训。

| 模型 | 未来每个 seed 的 pilot 上限 | 2 个训练 seed 合计 |
|---|---:|---:|
| N0 | 0.133333 GPU-hours | 0.266667 GPU-hours |
| C1 | 0.283333 GPU-hours | 0.566667 GPU-hours |
| N1A | 0.116667 GPU-hours | 0.233333 GPU-hours |
| N1B | 0.116667 GPU-hours | 0.233333 GPU-hours |

总计上限为 **1.300000 GPU-hours**，尚未使用。预算逐组依据实测训练P95×1000，4轮完整验证、4轮保存/恢复、60秒加载余量，再加20%并向上取整到分钟；N0/C0不重复记账。该预算是将来的硬上限，不能保证并发条件下全部任务必然在上限内结束；若需缩短步数，须对所有匹配组共同重新冻结。存储空间也已核对有足够余量，未预分配训练权重。

晋级口径明确为两个训练seed的MissingMAE均不劣于N0、合并标量均值至少改善2%、同样至少两个field在两seed改善，其余MissingMSE/SSIM/PSNR、强梯度、缺失区梯度幅值误差、新增高梯度与Unsupported像素守卫不恶化（仅1e-12舍入容差），还需固定六难例核查。NewCandidatePixels统一映射为原NewHighGradPixels，避免更换指标定义；新增GradientMagnitudeMissingMSE/MAE明确使用缺失中心的梯度幅值误差。Raw主分析，Clip补充；无p值/动物级泛化声明。

数值/哈希异常立即停；梯度范数>10000、参数绝对值>100停。开发验证相对自身step0的MissingMAE>1.20倍或SSIM下降>0.02连续两检查点触发停止。N0不稳定时不启动N1；不据短pilot判最终模型优劣。

8份配置、7200步计划的JSON/CSV一致性、代码/数据哈希和预算公式已实际验证。只读检查命令（不启动训练）：

```bash
cd /data1/tw/xishu/PAM_Training/diagnostics/P26_3_N1_K0_K4_20261124_v1
CUDA_VISIBLE_DEVICES='' /data1/tw/xishu/.venv/bin/python -B runtime/n1_validate_config.py configs/N1A_seed12345.json
```

## 当前边界

K0–K4完成；K5及正式训练未启动。没有组合N1-C/N1-D、没有损失改动或C2生成分支，也没有图集/PDF/绘图脚本。后续先在单独授权的pilot内确认N0稳定与匹配，再评价MSC或DRH的固定终点收益。当前没有任何模块获得性能晋级。

服务器版本目录：`/data1/tw/xishu/PAM_Training/diagnostics/P26_3_N1_K0_K4_20261124_v1`。独立验证见[independent_verification.json](independent_verification.json)，最终验收见[K4_acceptance.json](K4_acceptance.json)。
