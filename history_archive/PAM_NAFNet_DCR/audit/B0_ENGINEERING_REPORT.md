# NAFNet-B0 工程验收（2026-11-04）

本轮只完成工程验证，未启动正式训练。独立项目：/data1/tw/xishu/PAM_NAFNet_DCR。

## 数据协议

本轮重新通过Dataset解码6768训练+84开发全部配对，检查PNG字节哈希、uint8形状与observed=GT[::8,::8]、LQ=observed最近邻重复。source/content-group跨train/dev交集为零。test来源仍未核验，最终500未读取。Fixed-26是已反复使用的开发子集。

模型接收256×256单通道最近邻LQ；float32/255；横纵x8、phase00、观测比例1/64。GT上游有旋转双三次、亮度增益与量化；不是原始物理强度。无新增在线增强或逐图拉伸。

## 模型与系统

来自官方Megvii NAFNet，源码、许可证和本地提取版本SHA在models/provenance.json；提取类体保持原样，移除无关BasicSR依赖。标准NAFNet原有SimpleGate、通道注意力、全局输入残差均保留；没有新增血管注意力或结构模块。

width32，encoder[1,1,1,28]、middle1、decoder[1,1,1,1]。参数量 **17,110,753**，输入输出[B,1,H,W]，无时间条件，无噪声输入，单次前向。官方零padding到16倍数并裁回；259×263验证通过。从头初始化，仅全图原始输出L1。

独立训练器支持AdamW、余弦学习率、AMP、梯度/参数有限性、日志、Dev最佳与latest、完整模型/优化器/调度器/Scaler/采样器/Python+NumPy+CPU+CUDA随机状态恢复。checkpoint保存数据清单哈希和配置；运行另存源码哈希与环境。推理保存float32 NPY，不锐化或逐图归一化。

指标包含raw及legacy_clip两套PSNR/SSIM/MAE/MSE、missing/observed MSE和越界比例；按patch/source/content-group输出。原始预测保留。所有mask取真实phase00；B0没有DC。指标中的完美PSNR为inf（旧工具上限99，完美情形需说明，普通预测不受影响）。

## 实测测试结果

{
  "state": "complete",
  "parameters": 17110753,
  "input": "B,1,H,W",
  "output": "B,1,H,W",
  "padding": "official zero padding to multiple16; crop to original",
  "data_checks": true,
  "forward_backward": true,
  "nondivisible_shape_pass": true,
  "fp32_exact_resume_model_optimizer_scheduler_sampler_rng": true,
  "amp_forward_backward": true,
  "single_image_exact": true,
  "overfit_initial_raw_mae": 0.2048563217139332,
  "overfit_final_raw_mae": 0.008730324181672078,
  "overfit_ratio": 0.042616816062251345,
  "overfit_pass": true,
  "unit_tests_pass": true,
  "formal_training_started": false,
  "physical_optimizer_updates": 804,
  "memorization_cases": 16,
  "full_test_access": false,
  "unit_tests_count": 7,
  "test_environment": "MKL_THREADING_LAYER=GNU",
  "artifact_fix": "Post-training missing dump helper repaired without optimizer execution",
  "independent_dev84_inference_pipeline_pass": true,
  "dev84_pipeline_smoke_raw_group": {
    "raw_mse": 0.006480622481597208,
    "raw_mae": 0.044005278892329254,
    "raw_psnr": 23.127033592320423,
    "raw_ssim": 0.5793332779167313,
    "raw_missing_mse": 0.006583159047775887,
    "raw_observed_mse": 2.0818812340513968e-05,
    "legacy_clip_mse": 0.0064744255854649446,
    "legacy_clip_mae": 0.043841279809854576,
    "legacy_clip_psnr": 23.13296596584502,
    "legacy_clip_ssim": 0.5827433423994215,
    "legacy_clip_missing_mse": 0.00657686979707757,
    "legacy_clip_observed_mse": 2.0440253869526384e-05,
    "outside_fraction": 0.07803923188063203
  }
}

固定16个训练内容组各选1裁片，800正式记忆更新，另4个工程诊断更新，总804。本次记忆曲线raw MAE从 **0.204856** 到 **0.008730**，比值 **0.0426**；通过门槛为不超过初始0.5。没有因结果追加步数或改样本。该曲线不是独立Dev表现，best_dev名称在本工程run中指train16记忆验证；正式配置才使用独立84。

FP32恢复测试比较连续下一步与保存/恢复下一步，loss、batch名单、模型、优化器、scheduler完全一致；完整随机状态通过重演下一步验证。AMP单次更新有限并成功，AMP长链精确复现未声称验证。单图推理与保存批量预测逐元素一致。7项unittest记录在unit_tests.txt。

首轮环境记录调用了不存在的python别名，在800步记忆训练开始前停止；修复为sys.executable，保留overfit_setup_failure，未重复4个已通过探针，也未重置/续训旧模型。800步完成后曲线导出脚本缺少dump函数，已补齐并仅重新导出，无新增更新。最终unittest在GNU线程层下7项通过；服务器默认MKL线程层与OpenMP冲突，需要上述环境变量。初始审查报告中“尚未实现模型”的描述是历史阶段记录，以本报告为当前状态。

## 推荐正式配置（尚未启动）

configs/nafnet_b0_recommended.yaml：单GPU、batch2、AMP、AdamW betas(.9,.9)、weight_decay0、lr2e-4→1e-6、完整50k余弦上限、每1k验证84、连续10次raw group SSIM无改善早停。20k作为预先固定阶段观察点，最终按Dev best选模型。初始建议未经最优性验证；当前800步使用较高1e-3专门检验记忆能力，不直接当正式配置。

尚未解决：独立test/动物批次身份；JPEG前的物理处理；全量训练收敛与泛化；全幅滑窗推理和接缝（当前只承诺单图原尺寸padding推理，未实现滑窗）；AMP长期恢复稳定性。另用固定800步记忆权重对原84开发样本完成一次零更新推理，确认独立验证器与逐图指标链能运行；其raw组均PSNR23.1270、SSIM0.57933只作流程记录，不作正式B0结果、不据此选模型或调整配置。没有用Fixed-26选模型，也没有计算/宣称B0正式PSNR收益。

## 可复现命令

在项目根目录执行 `MKL_THREADING_LAYER=GNU /data1/tw/xishu/.venv/bin/python -m unittest discover -v`。
正式训练接口为 `python -m engine.trainer --config configs/nafnet_b0_recommended.yaml --run runs/B0_formal_NAME`，仅供未来用户确认后使用，当前未执行。
恢复接口追加 `--resume runs/B0_formal_NAME/latest.pt`，要求同配置/manifest；只能恢复本run最新有效断点，旧断点与已存在的后续验证目录冲突会明确失败，不自动覆盖。
推理：`python -m inference.predict --checkpoint CHECKPOINT --input LQ.png --output prediction.npy --device cuda:0`。
