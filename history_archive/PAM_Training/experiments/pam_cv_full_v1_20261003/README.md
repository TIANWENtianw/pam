# 完整训练集直接监督 ConditionalNAF 基线

## 当前运行

训练、数据审查、计算等价性检查、吞吐测试和 GPU 断点恢复测试均在服务器完成/执行。

- Python：`/data1/tw/xishu/.venv/bin/python`，与原 B0/B1 和上一轮实验一致。
- 服务器代码：`/data1/tw/xishu/PAM_Training/experiments/pam_cv_full_v1_20261003/`
- 输出根目录：`/data1/tw/xishu/PAM_Training/runs/pam_cv_full_v1_20261003/`
- 正式训练：`direct_full20k_seed12345/`，GPU 0，2026-10-03 22:06（北京时间）启动。
- 数据：冻结 train4050 / valid450；不读取 test 图像。
- 模型：原 width64 ConditionalNAF，76,604,929 参数，时间固定为 0，输入 `[0,linear]`，输出插值残差，末层零初始化，从头训练。
- Adam：lr=2e-4，betas=(0.9,0.999)，weight_decay=0；cosine 至 1e-6，20k 步；seed12345；MSE；无增强、无混合精度。
- 有效 batch=4，物理 microbatch=4；每步按确定种子有放回取样。
- 每 2k 步完整验证 450 张并保存完整训练状态；按未投影输出的完整验证 SSIM 记录最佳权重。

这是一项固定时间 ConditionalNAF 的直接监督对照，不是原版 NAFNet 的严格复现。20k 是起步预算，不保证已收敛。正式成绩应读取完整验证结果，不能用训练损失推断。

## 文件功能

- `core.py`：复用前轮已核对的模型、LQ 特征、协议/哈希检查和指标函数。
- `train_direct.py`：完整数据训练、批量验证、断点保存/恢复。
- `audit_distribution.py`：4500 对 train/valid 图像哈希与采样关系复核，按来源、日期、归档文件统计强度与插值误差。
- `benchmark.py`：批量与逐张累积的 MSE 更新等价性检查；实际完整模型在 microbatch 1/2/4 下测时、测显存。
- `smoke_check.py`：在服务器 GPU 上使用实际图像的 32/2 子集测试两步训练、批量验证、保存/恢复；工程结果不得混入正式指标。

## 已完成验证

- CPU 数值检查在服务器执行：有效 batch3，microbatch1 与 microbatch2（包括最后不足一批的样本），loss 差为 0，最大参数差约 4.66e-10。
- GPU 完整模型 benchmark：microbatch1/2/4 分别约 0.523/0.280/0.227 秒每更新；对应峰值张量显存约 3.67/6.15/10.80 GiB。测时不含文件读取、存盘与验证。
- GPU smoke：完整模型训练与验证成功，恢复后的下一步全部权重逐值相等，验证汇总也完全相同。
- 正式运行前 100 步含数据读取约 0.27 秒/步。预计整轮含验证约 1.5–2 小时，负载变化可能影响实际时间。

改变物理 microbatch 会导致浮点计算顺序变化，数值可能有细微差异；数学上的 MSE 目标和有效 batch 保持相同。代码用无限阈值梯度范数检查非有限数，不缩放有限梯度。

## 查询结果

正式目录中的：

- `status.json`：training / validating_full / complete / failed。
- `training.jsonl`：训练进度、loss、梯度范数、显存、样本名。
- `metrics_full_002000.json` 等：每 2k 步完整验证及逐图、日期、来源分组结果。
- `step_002000.pt` 等：模型、优化器、调度器及恢复约束。
- `best_full.json`：最佳完整验证 SSIM 对应的实际检查点文件名。
- `metadata.json`：协议与代码哈希、环境版本、完整实验定义。

末端实测点投影成绩另行记录，不用于挑选最佳权重。若最终 20k 不如较早检查点，以预先规定的完整验证 SSIM 选择规则报告，同时保留学习曲线。

## 启动命令

仅供复核，不要对已运行目录再次执行：

```bash
CUDA_VISIBLE_DEVICES=0 /data1/tw/xishu/.venv/bin/python \
  /data1/tw/xishu/PAM_Training/experiments/pam_cv_full_v1_20261003/train_direct.py \
  --project /data1/tw/xishu/PAM_Training \
  --protocol /data1/tw/xishu/PAM_Training/runs/structure_condition_v1_20260928/protocol/protocol_v1.json \
  --output /data1/tw/xishu/PAM_Training/runs/pam_cv_full_v1_20261003/direct_full20k_seed12345 \
  --steps 20000 --batch 4 --microbatch 4 --eval-batch 4 --validate-every 2000 --seed 12345
```

恢复使用同一代码及全部原参数，增加 `--resume <本脚本保存的 checkpoint>`，输出改成新目录。原始总预算保持 20k，不是额外训练 20k。只有自己的可信训练文件可以用于恢复。
