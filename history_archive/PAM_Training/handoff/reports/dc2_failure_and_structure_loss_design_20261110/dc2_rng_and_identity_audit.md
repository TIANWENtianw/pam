# DC-2 随机数与恒等性审计

## 已核验的路径

- 归档两臂在同一物理 RTX 3090（GPU 0、同一 UUID）运行，均以逻辑 cuda:0 为单可见设备。权重、冻结 Dev84、顺序、draw=777、100 反向步与记录的数值后端一致。参见 `/data1/tw/xishu/PAM_Training/experiments/P1_4x4_IRSDE_seed777_formal_20261109_172219/logs/IR100k_d777_command.json`、`/data1/tw/xishu/PAM_Training/experiments/P1_4x4_IRSDE_seed777_formal_20261109_172219/config_frozen.yaml` 和 `/data1/tw/xishu/PAM_Training/experiments/P1_4x4_IRSDE_DC_ablation_20261110/dc2_status.json`。
- 两臂执行相同的 `predict` 函数体，先 `fork_rng`，再由 `validation_seed(777, patch_id)` 派生 CPU/CUDA 种子。LQ 加 batch 维转至同一 CUDA 设备，得到 [1,1,256,256] 的 float32。独立调用原 seed 纯函数重算了 84 个日志种子，全部匹配。参见 `/data1/tw/xishu/PAM_Training/experiments/P1_4x4_IRSDE_seed777_formal_20261109_172219/scripts/eval_runtime.py:135–142`、`/data1/tw/xishu/PAM_Training/train_ddp.py:94–96` 和 `archive_mechanism_checks.json`。
- 初始化 `noise_state` 在 LQ 形状和设备上调用一次 `randn_like`。每个 t 从 100 到 1 的反向循环先调用网络，再调用一次 `dispersion(x,t)`。每步 `dispersion` 的 `randn_like` 形状、dtype 和设备均沿用当前状态。新增的 `bridge`、观测切片、乘法、加法和拷贝没有随机调用。网络为 `eval()`，推理无梯度。参见 `/data1/tw/xishu/PAM_Training/pam_common.py:139–145`、`/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/utils/sde_utils.py:187–188`、`/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/utils/sde_utils.py:332–333`、`/data1/tw/xishu/PAM_Training/experiments/P1_4x4_IRSDE_DC_ablation_20261110/scripts/dc2.py:4–23`。

同一 Patch 的代码随机调用顺序为初态一次，再按降序调用 100 次步噪声。记录支持在相同运行环境下比较同一随机设计的两条链。两臂的 score、状态值随均值干预发生差异，不能用状态不等来推断随机数流变化。

## CPU 恒等性与证据边界

成功执行的 `check_math` 使用 [1,1,12,12] 的 CPU 张量，对 t=100…1 的每个独立测试点保存、恢复和比较 RNG 状态。λ=0 与原 `reverse_sde_step` 输出逐位一致且随机状态一致。λ=1 的观测均值与 `reverse_optimum_step` 相容，同一输入时未观测输出逐位一致，消耗随机状态相同。比对了成功执行代码哈希、`DC2_MATH_PASS` 与结构化 PASS 收据。首个历史启动在 CPU 数值等式检查处停止，未进入 GPU。成功版本改用与原代码同型的方差表达式，本轮依据它的日志和哈希。

这些是代码级高置信对齐和 CPU 恒等性证据。归档没有 GPU 逐步 generator 状态、噪声张量或 λ=0 GPU 复跑的逐位记录，因此无法报告已实测两条 GPU 随机流逐元素相等，也无法把一个 draw 的方向当作独立训练方差。此次仅对已有记录及 seed 纯函数做只读核查。

- 测试代码 `/data1/tw/xishu/PAM_Training/experiments/P1_4x4_IRSDE_DC_ablation_20261110/scripts/dc2.py:25–55`。
- 成功记录 `/data1/tw/xishu/PAM_Training/experiments/P1_4x4_IRSDE_DC_ablation_20261110/logs/dc2_retry.log:3–15`、`/data1/tw/xishu/PAM_Training/experiments/P1_4x4_IRSDE_DC_ablation_20261110/dc2_math_checks.json`。
