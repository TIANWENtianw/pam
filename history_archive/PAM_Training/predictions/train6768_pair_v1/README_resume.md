# Train6768 IR-only 恢复说明（2026-11-12）

目标：复用 B0 Seed777 12k 的 6768 份原始预测，仅补齐 IR-SDE Seed777 100k、draw777、100 反向步的 Train6768 冻结推理。

- 环境：/data1/tw/xishu/.venv/bin/python；固定 GPU0 UUID。GPU0 有其他作业或资源不满足时停止，不换卡。
- B0 不进入 worker，预测及相邻 JSON 收据保持原样。恢复前逐 ID、输入身份及哈希已核验。
- 原 status.json 的 PARTIAL 为历史状态，原 run_config.json、run.log、B0 完成收据等原资产不覆盖。
- 新状态：resume_status.json；恢复日志：resume_ir_20261112.log，追加写入。
- 实际入口：resume_20261112/resume_ir_controller.py，只允许 IR 分支。
- 原 train6768_pair_v1.py 保持不变。运行时副本 logger_patched_runtime.py 仅修改 log 函数；非日志 AST 相同，证明见 code_compatibility.json。
- 原收据 runner_sha256 标识未变的原推理源码。实际日志修补运行时哈希和恢复控制器哈希另列于 resume_execution_record.json；不将新代码哈希冒充 B0 原推理身份。
- 模型前向、LQ4 归一化、随机策略、采样器、精度及 Raw float32 保存严格复用原实现。全部原输入哈希检查保留。
- 控制器全程持有原 .run.lock。父进程使用 CPU，子进程仅用 GPU0；会话脱离终端，本机离线不终止服务器任务。
- IR 完成后自动启动 CPU 逐 ID 验收：B0 原文件及收据不变，IR 6768/6768、ID/来源/输入/形状/dtype/有限值/输出哈希和冻结状态均通过后才标记 COMPLETE。

## 交付与复核

恢复前证据：resume_preflight.md/.json、resume_b0_assets.csv、resume_original_assets.json。
日志测试：logger_patch_test.json（4 项 CPU 测试）。
启动记录：resume_execution_record.json。
运行状态：resume_status.json、ir_progress.json、ir_worker_start.json。
最终交付：ir_worker_complete.json、paired_prediction_manifest.csv、final_verification.json/.md。
若失败，resume_status.json 记录 PARTIAL 或 BLOCKED 和准确已完成数；不静默跳过异常 ID。

本轮不训练、不更新参数、不运行第二 draw、不读取 GT 作为推理输入、不作图。
COMPLETE 仅代表 in-sample 配对资产完整，不代表 F1/OOF 或独立验证完成。
