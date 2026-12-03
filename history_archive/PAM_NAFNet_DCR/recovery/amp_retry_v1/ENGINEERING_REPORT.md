# B0 AMP修复与2518步安全恢复验证

原始训练代码、配置、checkpoint、冻结评价均未改写。唯一正式实验仍为B0_formal_50k_seed12345_20261104。

方案A通过：模型与AdamW状态保留2518次成功更新；采样器按seed12446逐条核对2518条日志，回到原2519批次之前。GradScaler使用真实失败batch完成标准step-skip/update，导出scale65536、growth tracker0的合法状态；未手写猜测tracker。

测试A：131072溢出，模型/优化器/调度器/采样器/RNG/global_step保持不变，scale正常回退。

测试B/C：同批次65536重试只完成一次更新，所有AdamW内部步数和scheduler都变为2519。

测试D：安全checkpoint完整恢复后的model/optimizer/scheduler/scaler/sampler/Python/NumPy/Torch CPU/CUDA RNG均逐字段内容哈希完全一致；下一次更新结果与未中断的成功重试逐字段bit-exact。

额外边界测试：强制梯度溢出仅允许3次回退，第4次溢出停止，不更新模型/优化器/调度器或成功计数。

工程测试共执行2次可丢弃优化更新，均未纳入正式训练轨迹。正式续训必须重新从已验证的2518步safe checkpoint加载，首个正式2519结果要再次匹配测试指纹。

见test_results.json、recovery_checkpoint.json、implementation_manifest.json和amp_engine_vs_original.diff。逐轮溢出事件单独记录，最多3次回退；loss或参数/动量真实异常继续停止。本版本没有网络、损失、数据、种子、学习率、优化器或50k预算变更。
