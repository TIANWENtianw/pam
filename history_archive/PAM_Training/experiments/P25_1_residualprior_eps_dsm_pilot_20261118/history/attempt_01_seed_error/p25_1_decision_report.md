# P25.1 Pilot最终决策报告

状态：PARTIAL；完成成功更新100/1000。

科学问题：采样不足时，生成残差先验能否恢复与GT一致的微血管细节，并减少低GT支持区域的错误细节。主结果依赖配对Raw误差、高通误差、梯度方向和低支持区域代理；视觉锐利或高频能量增大不等于真实结构恢复。

范围严格限定为冻结39来源组各一张monitor；不代表完整936张验证，不含血管级人工/组织学真值，不能宣称每条生成血管在解剖学上真实存在。

|节点|路径|已测来源组/39|平均delta MAE|改善组|变差组|尺度异常组|
|---|---|---|---|---|---|---|
|100|Learned|0/39|None|0|0|0|
|100|Zero|0/39|None|0|0|0|
|300|Learned|0/39|None|0|0|0|
|300|Zero|0/39|None|0|0|0|
|1000|Learned|0/39|None|0|0|0|
|1000|Zero|0/39|None|0|0|0|

任务未全部完成，停止原因和已完成范围按日志原样记录，不把缺失结果标为PASS。

## 细节保真和误生结构风险代理

```json
[]
```

采用原样冻结的P21/P23指标与区域定义。strong_GT_gradient和low_GT_support均为既有定义；low_GT_support是图像强度/梯度代理，不是“无血管”的解剖学标签。

## 执行与完整性

GPU0、FP32、global batch4、累积1、seed777全新初始化；AdamW4e-5、原Cosine调度，无AMP/DDP/EMA/裁剪/增强。Oracle明确SKIPPED。Zero仅记录尺度超限，Learned保留10/100停止，任意路径非有限值停止；无clamp/alpha缩放/归一化或锐化。

实际停止状态：

```json
{
  "status": "PARTIAL",
  "execution_profile": "GPU0_SINGLE_CARD",
  "global_batch": 4,
  "gradient_accumulation": 1,
  "seed": 777,
  "precision": "FP32",
  "max_successful_updates": 1000,
  "successful_updates": 100,
  "real_pam_forward_executed": true,
  "optimizer_updates": 100,
  "old_20update_checkpoint_loaded": false,
  "monitor_manifest_hash_verified": true,
  "train_manifest_hash_verified": true,
  "four_gpu_ddp": false,
  "gpu_hour_budget": 6,
  "waiting_for_user_approval": false,
  "elapsed_GPU_hours": 0.026705635973355835,
  "stage": "MONITOR_EVALUATION",
  "checkpoint_under_evaluation": 100,
  "model_current_state_finite": true,
  "error": "ValueError('Seed must be between 0 and 2**32 - 1')",
  "at": "2026-11-18T23:42:48.405471+08:00"
}
```
