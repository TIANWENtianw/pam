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

## Learned尺度停止

```json
{
  "step": 100,
  "sample_id": "s062651cae759_new000.png",
  "source_group": "s062651cae759",
  "path": "Learned",
  "status": "SCALE_BLOCKED",
  "finite_output": true,
  "predicted_residual_std": 15.366984284395174,
  "target_residual_std": 0.015153956095890595,
  "ratio": 1014.0575957298931,
  "Raw_unobserved_MAE": 12.074599191538978,
  "matching_B0_unobserved_MAE": 0.008851821974728107,
  "network_NFE": 1600,
  "not_a_completed_39_group_result": true
}
```

本设置在该节点/固定样本触发预先规定的尺度停止，不支持将当前模型认定为可信微血管恢复模型。训练loss下降与已知forward-state得分学习，不足以保证off-distribution逆向采样稳定。未执行的节点和其余monitor仍为未完成，不作外推。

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
  "execution_attempt": 2,
  "stage": "MONITOR_EVALUATION_RECOVERY",
  "checkpoint_under_evaluation": 100,
  "model_current_state_finite": true,
  "error": "ScaleStop('{\"status\": \"SCALE_BLOCKED\", \"mode\": \"Learned\", \"interval\": 1, \"substep\": 1, \"network_NFE\": 1600, \"residual_std\": 15.366984284395174, \"target_residual_std\": 0.015153956095890595, \"ratio\": 1014.0575957298931, \"region\": \"full_patch\", \"population_std\": true}')",
  "at": "2026-11-19T00:03:02.164221+08:00",
  "elapsed_GPU_hours": 0.059490876899540635
}
```

## 实现兼容性恢复与执行版本

首次100步训练完成后，首次monitor因NumPy只接受32位seed而退出，尚无Learned/Zero采样输出。已保留原始日志、模型和代码，并从原100步完整状态恢复，未重训或增加更新数。Torch/Python的63位采样种子及所有训练参数不变；仅对未用于OU噪声的NumPy初始化取seed mod2^32。累计预算包括失败尝试。

一次执行后检查文件修订曾在归档期间发生；已依据100步checkpoint的代码manifest恢复实际执行版本，原授权receipt SHA与启动记录逐位一致。原代码及该次修订均归档，见execution_version_restoration_audit.json和history目录；权重及原始训练日志未修改。
