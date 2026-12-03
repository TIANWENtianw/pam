# PAM 稀疏采样恢复：诊断、直接监督对照与 CV 条件适配

## 当前交付状态

代码在本地准备，尚未部署到服务器或启动真实训练。独立入口为 `run.py`，不会管理、停止或接管已有 B0/B1 任务。

已用本地 CPU 和小型合成数据跑通训练、验证、诊断、旧格式权重加载、冻结骨干训练、精确断点恢复。测试直接调用审查快照中的 ConditionalNAFNet 和 IRSDE，未重写它们的公式。测试采用 width=8、两级编码器、T=4；正式配置默认读取项目的 width=64、四级编码器、T=100。真实权重、完整模型在服务器 GPU 上的兼容性、显存和速度仍待运行验证。

**这些是工程验证，不是 PAM 性能结果。当前没有证据说明新增分支会提高 PSNR、SSIM 或血管恢复质量。**

## 文件

| 文件 | 内容 |
|---|---|
| `core.py` | 数据与哈希核验、参考模型包装、条件分支、原始损失/采样、指标 |
| `run.py` | 单卡训练、验证、时间步诊断入口 |
| `test_cpu.py` | 6 组 CPU 测试，包含真实子进程端到端流程 |
| `CV迁移路线.md` | CV 方法迁移的理由、优先级、实验设计及参考来源 |

程序依赖服务器现有项目结构：

```text
/data1/tw/xishu/
├── PAM_Training/
│   ├── config/server_ssspam_x8.yaml
│   ├── data/duke_ssspam_map_v1/{hq,lq/x8}/{train,valid,...}
│   └── experiments/pam_cv_v1/{core.py,run.py,test_cpu.py,...}  # 待部署
└── SSS-PAM-main/IRSDE/IRSDE/
    ├── config/models/modules/{DenoisingNAFNet_arch.py,module_util.py}
    ├── config/models/optimizer.py
    └── utils/sde_utils.py
```

## 实验含义

### 1. IR-SDE 诊断

保持原参考实现的 reverse-step L1、噪声日程和 100 次逆向更新。默认使用冻结协议中 48 张诊断训练图的固定随机子集 32 张（seed=12345），用于检验是否能拟合训练集。

`diagnose` 在指定时间步从 GT 构造前向加噪状态，记录噪声 MSE、逆向一步 L1、闭式 x0 估计误差及取值范围。闭式估计为：

\[
\hat x_0=\mu+\frac{x_t-\mu-\bar\sigma_t\hat\epsilon_\theta}{a_t},\quad
a_t=\exp(-\bar\theta_t\Delta t).
\]

高噪声时间步会放大噪声预测误差，所以原始 x0 MSE 大不能直接认定模型故障。这是“已知 GT 的前向状态诊断”，不能代替从稀疏输入起步的完整推理成绩。

验证可对比两种采样：`original` 完全沿用原始每步随机采样；`last_mean` 只去掉最后一步随机项，仍执行全部 T 步。后者只是定位最后一步噪声影响的诊断，不称为 DDIM、后验采样或新扩散方法。两种采样按图像名和种子共享随机起点与前 T−1 步噪声。

### 2. 直接图像监督的 ConditionalNAF 对照

`--mode direct` 保留相同 ConditionalNAFNet 宽度、深度和时间分支，将时间固定为 0、输入设为 `[0, mu]`，输出 `mu + residual`，末层零初始化，MSE 图像监督。其初始输出严格等于插值输入。

准确名称是“固定时间条件的 ConditionalNAF 直接监督对照”，不是官方原版 NAFNet 复现。它用于判断当前骨干直接回归能否恢复结构。采用 Adam 2e-4 的命令属于适合回归任务的独立基线，不能据此把全部差异归因于扩散机制：优化器、目标、初始化、学习率也不同。若要归因到目标函数，需追加匹配这些因素的实验；正式论文的外部方法比较仍应补充官方 NAFNet 或其他标准基线。

### 3. 零初始化条件分支

结构为 `Conv(3→16,3×3) → SiLU → Conv(16→16,3×3) → SiLU → ZeroConv(16→width,1×1)`，加在原骨干 `intro` 输出上。原骨干文件不修改。加入分支后，第一次前向输出与原模型严格相同，训练后分支逐步产生影响。可用 `--freeze-backbone` 只训练分支，也可联合微调。

这是借鉴 ControlNet 零初始化连接思想的轻量适配器；没有复制完整编码器，不是完整 ControlNet 复现，也没有加载 Stable Diffusion 或自然图像生成权重。

| `--condition` | 三通道输入 | 用途 |
|---|---|---|
| `none` | 无分支 | 原骨干对照 |
| `linear` | 线性插值重复三次 | 控制新增参数量 |
| `denoised` | 轻微双边去噪结果重复三次 | 分离去噪贡献 |
| `vessel` | 去噪后 Frangi 尺度 1/2/3 响应 | 检验结构条件 |
| `observation` | 线性插值、零填充实测值、采样掩码 | 检验观测位置与强度条件 |

特征只接受 LQ，不接受 GT。双边滤波与 Frangi 参数沿用已有冻结方案，Frangi 不做逐图拉伸。`linear/denoised/vessel/observation` 分支结构和参数量相同。固定 x8、固定起点的掩码是常量，可能带来很少额外信息；不能仅因加入 mask 就宣称方法创新。

## 数据、指标与复现约束

- 仅支持当前 x8、采样起点 (0,0)、256×256 灰度图；不是任意降采样模型。
- 加载冻结 `protocol_v1.json` 和相邻 `manifest.jsonl`，验证清单哈希、子集归属、source/GT 哈希跨集重叠。第一次使用每张图时验证文件哈希，读取时验证采样配对关系。
- 训练从 train 取样；验证有 `train32`（拟合诊断）、`quick`（48 张日期均衡验证图）和 `full`（全部 450 张验证图）。不提供 test 入口。协议清单可含 test 元数据，程序不读取 test 图像文件。
- `quick` 与 `full` 的群体权重不同，应比较相同 scope 的成对结果。train32 成绩不可用作泛化证据。
- 不做在线增强、混合精度或中间状态硬投影。单卡以 1 张微批次累积至 `--batch`，每步按固定种子有放回抽样。这与旧 DataLoader 的 epoch shuffle 不同，不属于原训练轨迹的逐步复现。
- PSNR/SSIM 与已有实现一致：裁剪输出至 [0,1]，不裁边，SSIM 高斯 sigma=1.5、总体协方差。另记原始输出的实测点 MAE、越界比例、缺失位置 MSE。
- 每次验证同时记录末端实测点投影结果。投影仅在最终输出上将实测点替换为 LQ 的实测值，不在噪声状态中插入干净像素。它对“缺失位置 MSE”应无影响；SSIM 可能因窗口覆盖关系变化。该投影以当前模拟配对中实测点与 GT 精确一致为前提；有测量噪声时需要重新设计约束。
- 输出包含逐图、按日期组、按 source 汇总和 source 等权均值。source 尚不等于动物个体。多随机种子结果逐份保留，不将其当成独立生物样本。
- 输出目录必须不存在。保存权重、优化器、调度器、原始配置、代码/清单/初始权重哈希。每步独立确定训练随机数，续训必须匹配原预算、超参数、代码与协议；本地 CPU 已验证恢复后的下一步逐参数相等。不同硬件/依赖环境不承诺逐位相等。
- 仅加载自己的可信训练 checkpoint。`torch.load(weights_only=False)` 是为现有训练状态格式保留的，不用于来源不明的下载文件。

## 使用方法（待 GPU 空闲后执行）

以下是 Bash 命令模板。先将这个目录放到项目 `experiments/pam_cv_v1`；使用现有 PAM Python 环境。常用依赖为 torch、torchvision、numpy、scipy、scikit-image、Pillow、einops、PyYAML、tqdm、opencv；本地测试版本记录在验证报告。不要将本地 CPU 版 PyTorch 安装到服务器训练环境。

```bash
cd /data1/tw/xishu/PAM_Training
PROJECT=/data1/tw/xishu/PAM_Training
PROTOCOL="$PROJECT/runs/structure_condition_v1_20260928/protocol/protocol_v1.json"
SCRIPT="$PROJECT/experiments/pam_cv_v1/run.py"
BASE="$PROJECT/runs/pam_ssspam_duke_x8_700k_ddp/checkpoints/step_650000.pt"
OUT="$PROJECT/runs/pam_cv_v1"
# 先确认资源空闲，再将下面变量设为那一张物理 GPU 编号。
export CUDA_VISIBLE_DEVICES="${PAM_FREE_GPU:?请先设置已确认空闲的 GPU 编号}"
```

### 第一步：旧权重诊断，不训练

650k 权重原来对应 nearest 均值；先用 nearest，避免把输入均值变化混进诊断。

```bash
python "$SCRIPT" diagnose --project "$PROJECT" --protocol "$PROTOCOL" \
  --checkpoint "$BASE" --mean nearest --scope train32 --diagnostic-count 8 \
  --device cuda:0 --output "$OUT/diag_650k_nearest_train32"

python "$SCRIPT" evaluate --project "$PROJECT" --protocol "$PROTOCOL" \
  --checkpoint "$BASE" --mean nearest --scope quick \
  --samplers original last_mean --inference-seeds 12345 12346 12347 \
  --device cuda:0 --output "$OUT/eval_650k_nearest_quick_3seeds"
```

若需诊断 B0/B1，新目录中的 `latest.pt` 仍属于原始格式；手动选择与训练一致的 `--mean nearest/linear`。不要对正在写入的 checkpoint 读取；优先用已经完成保存的 step 权重或任务结束后的权重。

### 第二步：32 张训练图的过拟合实验

```bash
python "$SCRIPT" train --project "$PROJECT" --protocol "$PROTOCOL" \
  --init "$BASE" --mode diffusion --mean nearest --subset overfit32 \
  --steps 2000 --batch 4 --optimizer lion --lr 1e-5 --eta-min 1e-6 \
  --device cuda:0 --output "$OUT/overfit32_diffusion_nearest"

python "$SCRIPT" evaluate --project "$PROJECT" --protocol "$PROTOCOL" \
  --checkpoint "$OUT/overfit32_diffusion_nearest/step_002000.pt" --scope train32 \
  --device cuda:0 --output "$OUT/overfit32_diffusion_nearest_eval"
```

再对同一 32 张训练图做 direct 对照。若希望比较相同输入，用 `--mean nearest`；若要建立实用插值残差基线，使用下面的 linear 命令，并清楚记录输入差别。

```bash
python "$SCRIPT" train --project "$PROJECT" --protocol "$PROTOCOL" \
  --mode direct --mean linear --subset overfit32 --steps 2000 --batch 4 \
  --optimizer adam --lr 2e-4 --eta-min 1e-6 \
  --device cuda:0 --output "$OUT/overfit32_direct_linear"
```

如果训练损失下降但完整推理仍差，优先比较时间步诊断和 original/last_mean，而不是继续叠模块。未达到拟合目标时，检查优化预算和可视化，不能仅凭 2000 步不佳就宣布无法拟合。

### 第三步：直接监督基线与条件消融

全训练集 direct 起步预算为 20k；这是实验预算，不是已验证充分收敛。运行中应按已保存权重检查 quick，再用 full 验证候选权重。

```bash
python "$SCRIPT" train --project "$PROJECT" --protocol "$PROTOCOL" \
  --mode direct --mean linear --subset full --steps 20000 --save-every 2000 \
  --batch 4 --optimizer adam --lr 2e-4 --eta-min 1e-6 \
  --device cuda:0 --output "$OUT/direct_linear_full20k"

python "$SCRIPT" evaluate --project "$PROJECT" --protocol "$PROTOCOL" \
  --checkpoint "$OUT/direct_linear_full20k/step_020000.pt" --scope full \
  --device cuda:0 --output "$OUT/direct_linear_full20k_valid450"
```

条件分支实验应等 B0/B1 结果和上述诊断明确后再选一个完成训练的起点。以该起点的相同均值，依次比较 `none → linear → denoised → vessel`，再比较 observation；使用相同预算、种子、优化器和起点。先联合微调；冻结骨干作为额外消融时，各条件都使用同样冻结策略。

```bash
# BASE 与 MEAN 必须对应同一个已完成的基线训练方案。
MEAN=nearest
python "$SCRIPT" train --project "$PROJECT" --protocol "$PROTOCOL" \
  --init "$BASE" --mode diffusion --mean "$MEAN" --condition linear \
  --subset full --steps 5000 --save-every 1000 --batch 4 \
  --optimizer lion --lr 1e-5 --eta-min 1e-6 \
  --device cuda:0 --output "$OUT/condition_linear_5k"
```

更换 `--condition` 时使用新输出目录。仅有 vessel 优于 none 不足以说明血管条件有效；至少要优于同参数量 linear/denoised 对照，并检查缺失像素、细血管、日期组稳定性和推理时间。Frangi 图不是血管分割真值，不能用模型条件自身作为独立评价标准。

训练入口只负责训练及保存，不自动验证或按 validation 挑 best。使用独立 `evaluate` 对指定权重评估；不能把未经验证的最后一步叫作最优模型。若要检验训练收敛，应预先约定相同的检查时间点，避免不同模型拥有不同的挑选机会。

### 断点恢复

重复原训练的 mode/condition/mean/subset/steps/batch/optimizer/lr/eta-min/seed/freeze-backbone 参数，将 `--init` 替换为 `--resume <本脚本生成的权重>`，输出设为新目录。`--steps` 是原始总预算，不是新增步数。更改预算属于新训练方案，不允许以精确恢复名义静默修改。

## 本地验证复现

在本地工作区 PowerShell：

```powershell
& .\tmp\pam_cpu_env\Scripts\python.exe experiments/pam_cv_v1/test_cpu.py `
  --project outputs/thesis_audit_20261002/server_snapshot/PAM_Training `
  --output outputs/pam_cv_v1_local_checks
```

验证结果见 `outputs/pam_cv_v1_local_checks/test_result.json`。局部测试夹具与临时 checkpoint 在结束后清理；代码不删除任何现有实验目录。
