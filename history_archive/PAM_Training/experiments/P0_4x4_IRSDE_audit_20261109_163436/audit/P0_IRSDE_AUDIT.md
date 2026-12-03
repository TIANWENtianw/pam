# 4×4 IR-SDE 公平对照 P0 审计

**P0_PASS_ADAPTATION_REQUIRED**。冻结 LQ4 可以用于原版 IR-SDE 的条件输入。建议 Seed 777 从头训练，主比较使用与 4×4 B0 相同的 61,440 像素未观测域。旧 checkpoint 仅用于历史溯源和另列探索。本报告停在 P0 确认点。

## 对照方案审阅

相同输入、划分、Raw 指标和组权重可控制数据与评价差异。IR-SDE 的容量、目标、采样和训练预算与 B0 不同。结果对应整套恢复方法在相同输入下的差异，无法单独归因于生成先验。先看同种子未观测域 MSE、弱带 MAE 和固定剖面 MAE，再核对峰谷有效率、暗区和 GT<63 高响应，按冻结规则决定是否复核第二个训练种子。

## 代码与历史权重

- 训练入口 `PAM_Training/train_ddp.py:47,179`，单进程旧入口 `train.py`。已有 torchrun/NCCL、每卡 batch、DistributedSampler、set_epoch 与 rank0 保存。旧 resume 读取 model/optimizer/scheduler/step 后从 epoch 0 创建数据迭代器。完整续训须补每 rank RNG、sampler epoch/offset 和一致性校验。
- `pam_common.py:37–77` 载入同级 `SSS-PAM-main/IRSDE/IRSDE`。真实主干 `ConditionalNAFNet`，单通道、width 64、编码 [1,1,1,28]、中层 1、解码 [1,1,1,1]。700k 原版 checkpoint 的模型状态核对为 76,604,929 参数，输入噪声状态、LQ 条件和时间嵌入。B0 为 17,110,753 参数。
- 老 Duke DDP 权重的配置和日志对应 4,050/450 配对、8×8。现有 `server_ssspam_x4.yaml` 是旧数据的 x4 配方，核验时其指定的运行目录不存在。2026-10-09 的 x4 实验是 NAF 基线，另含旧数据插值和硬约束。
- 同源 6768/Original84 的 identity/D4 700k 历史运行使用 8×8。历史协议保留训练亮度增益，D4 臂先变换 GT 后重采样。这些权重无法替代本次冻结 LQ4 的独立训练。Control、skip gate、状态回放、I2SB 和直接回归分支分别保留原始身份。
- 权重盘点列出 235 个独立文件路径，226 个不同 SHA-256 内容。追溯字段状态为 provenance_unknown=40, documented=32, partial=163。CSV 包含 IR-SDE 权重、工程探针和有条件时间嵌入特征的相关候选。旧权重采用 weights-only 元数据检查和限定的 NumPy RNG 类型白名单，不能确认训练条件的字段保留 provenance_unknown。来源清单覆盖项目运行和上游 IR-SDE 代码树的独立文件，回放缓存、封存数据与打包归档不作为权重文件扫描。

## 核心训练与推理契约

- `train_ddp.py:308–324` 以冻结 LQ 为均值 µ 和网络条件。`utils/sde_utils.py:83,315–333` 均匀采样 t∈[1,100]，以 GT 和 LQ 构造前向状态并加高斯噪声。网络估计噪声，转换 score，比较预测与 GT 对应的最优反向一步，使用一步状态 L1。
- SDE 沿用 max_sigma 50/255、cosine、eps 0.005、T=100。`pam_common.py:139–145` 从 LQ 加高斯噪声起步，按 T→1 执行 100 步随机反向 Euler–Maruyama。`train_ddp.py:94–115` 有固定样本名派生推理种子并隔离 RNG。
- 旧 x4 配方为 Lion，lr 4e-5、betas (0.9,0.99)、weight decay 0、cosine 到 1e-7、Batch 4、100,000 更新、每 5,000 步保存。已有 DDP 路径以 FP32 执行，未找到 autocast 或 GradScaler。
- `metrics.py:13–17` 旧 PSNR/SSIM 调用会裁剪。`reconstruct.py:90` 显式 clamp，`pam_common.py:148–153` 预览另有裁剪和 uint8 量化。`irsde_full_d4_700k_v1_20261022/study.py:384–386` 历史统计也裁剪，该研究另有 Raw NPZ。reconstruct.py:36,42–70 可选择分块和重叠平均，默认整 Patch。历史 study.py 的 linear 是独立插值基线，非对 IR-SDE 预测做线性映射。源数据 rebuild.py:14,16–19 的亮度参数与高斯质量代理属于数据准备和 QC。主对照将从无额外处理的 Raw 数组计分。

## 冻结数据和环境

6,852/6,852 对通过，Train 6,768、Dev84 84。所有 28,065,792 个 O4 与 GT 逐位一致，最大与平均误差均为 0。单通道 256×256 uint8，原灰度范围 0–255，phase=(0,0)，4×4 冻结最近邻展开。五项 Train/Dev 交集均为 0。与两轮 B0 的清单及四份审计文件 SHA-256 相同。`pam_dataset.py:21–23` 的 /255 与 B0 一致，旧目录交集和裁剪入口须换成冻结 manifest 读取。冻结读取关闭 D4、额外裁剪与亮度增益。
tw 环境 `/data1/tw/xishu/.venv/bin/python`，Python 3.12.2、PyTorch 2.6.0+cu124、CUDA 12.4、NCCL 2.21.5。CPU 依赖导入通过。检查时 GPU 四张 RTX 3090 空闲。NCCL 后端编译可用与实际四 rank 启动分开验证。

## 提请确认的 P1 最小改造

1. 独立目录复用原版 ConditionalNAFNet、IRSDE、Lion 和 NCCL 入口，以冻结 Train6768/Dev84 清单读 GT/LQ4。沿用单通道原始归一化、关闭增强、按相位检查观测。
2. 使用 Seed 777、4 卡各 1、Global Batch 4、FP32。保留原损失与反向链。补四 rank 更新前的有限性同步，记录成功更新、样本序列、噪声时间步与训练吞吐。rank0 保存完整状态和 SHA-256，恢复时校验 rank RNG 和采样位置。
3. 复用冻结 ROI/掩膜/结构函数，以独立 Raw 推理入口和共同离线评分增加未观测 MAE、低信号背景诊断。补跑 B0 只读评价以对齐缺失的新增指标。阈值和噪声种子方案见评价审计。
4. 四卡 smoke 建议先 10 步、完整状态续至 20 步。核对 rank 绑定、样本、loss、梯度、Raw 输出和断点恢复。通过后提交实测显存、吞吐和配置，进入正式训练前再次确认。
5. 建议将旧 x4 配方的 100k 作为首个固定正式预算，12k 保留等曝光量快照。Global Batch 4 下分别为 400,000 和 48,000 次样本曝光，训练预算约 8.33 倍。12k 快照在 100k cosine 轨迹上，等曝光量但调度和计算成本有差异。100k 的 4×4 收敛程度须靠训练曲线判断。历史同源 x8 identity 从 100k 到 700k 仍有小幅变化，此证据仅用于规划。预算以 smoke 实测时长及下一阶段确认为准。

P0 交付物在本目录。后续待确认项包括上述最小改造、四卡试跑和新增背景阈值。
