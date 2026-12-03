# PAM 光声图像稀疏采样重建训练工程

这个文件夹把 `SSS-PAM-main` 中的 IRSDE/ConditionalNAFNet 核心实现整理成一个更容易运行的训练入口，并配套杜克大学 PAM 数据集的准备脚本。

它默认对应论文代码里的 Refusion 配置：

- 输入和 GT 保持相同空间尺寸；
- LQ 是规则稀疏采样后零填充的图像；
- 训练时使用 IRSDE 的前向随机状态和反向采样；
- 网络使用公开代码中的 `ConditionalNAFNet`。

## 1. 安装环境

建议使用 Python 3.9/3.10、CUDA 11.x 和 PyTorch 1.13 或更高版本：

```powershell
cd C:\Users\24377\Desktop\xishu\PAM_Training
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

如果已经有可用的 PyTorch 环境，只需要补齐 `requirements.txt` 中缺少的包即可。

## 2. 准备杜克 PAM 数据

脚本读取现有的：

```text
..\pam_dataset-master\data_clean\train.zip
..\pam_dataset-master\data_clean\valid.zip
```

`data_clean` 已经是灰度、清洗后的 MAP 图像。脚本会把每张 GT 转成规则稀疏采样输入，默认采样间隔为 8，即保留 `row/col = 0, 8, 16, ...` 的像素，其余位置置零：

```powershell
python prepare_dataset.py `
  --source ..\pam_dataset-master `
  --output data `
  --sampling-stride 8
```

生成的目录为：

```text
data/
  gt/train, gt/valid
  lq/stride8/train, lq/stride8/valid
  manifest.json
```

采样间隔 8 表示两个轴分别每隔 8 个像素取一个点，即保留约 1/64（1.5625%）的像素，并非保留 1/8 的像素。本工程明确采用零填充 LQ；原仓库的 `data\8\59.png` 示例呈现放大后的低分辨率块状图像，因此这里的退化方式不能视为作者原始配对数据的精确复现。若要模拟其他间隔，将 `--sampling-stride` 改为 4 或 16，并在配置中把 `data.lq_train`/`data.lq_valid` 改到对应目录。

## 3. 开始训练

```powershell
python train.py --config config\default.yaml
```

配置中的 `gpus: auto` 会自动使用所有可见 GPU。四张 3090 服务器上等价于使用 `0,1,2,3`，默认全局 batch size 已设置为 4：

```powershell
python train.py --config config\default.yaml --gpus 0,1,2,3 --batch-size 4
```

这里使用单进程 `DataParallel`，不需要 `torchrun`。如果服务器通过 `CUDA_VISIBLE_DEVICES` 限制了可见卡，编号以限制后的编号为准。单卡测试可以使用 `--gpus 0 --batch-size 1`。

默认配置是一个可修改的起点，不代表已经训练完毕的论文权重。训练输出写入：

```text
runs/pam_refusion/
  checkpoints/latest.pt
  checkpoints/step_*.pt
  previews/
  train.log
```

常用覆盖参数：

```powershell
# 先做 10 步冒烟测试
python train.py --config config\default.yaml --max-steps 10 --device cpu --batch-size 1

# 使用 GPU 训练，并覆盖输出目录
python train.py --config config\default.yaml --device cuda --output-dir runs\pam_stride8
```

真正复现实验时，建议根据显存把 `patch_size`、`batch_size` 调整好，再把 `train.steps` 增大到论文代码使用的数量级。

## 4. 重建一张 LQ 图像

```powershell
python reconstruct.py `
  --config config\default.yaml `
  --checkpoint runs\pam_refusion\checkpoints\latest.pt `
  --input data\lq\stride8\valid\00000_xxx.png `
  --output runs\pam_refusion\results\00000_xxx_recon.png `
  --tile 256 `
  --overlap 32
```

重建单张图像时建议指定 `--gpus 0`，因为 batch size 为 1 时多卡无法充分并行：

```powershell
python reconstruct.py --config config\default.yaml --gpus 0 `
  --checkpoint runs\pam_refusion\checkpoints\latest.pt `
  --input data\lq\stride8\valid\00000_xxx.png `
  --output result.png
```

大图建议使用 `--tile` 分块推理；`--tile 0` 表示整图推理。若有对应 GT，可额外传 `--gt`，脚本会输出 PSNR。

## 5. 与原始代码的关系

新工程不会复制一份容易漂移的网络实现，而是从相邻目录加载：

```text
SSS-PAM-main\IRSDE\IRSDE\config\models\modules\DenoisingNAFNet_arch.py
SSS-PAM-main\IRSDE\IRSDE\utils\sde_utils.py
```

因此请保留 `PAM_Training` 与 `SSS-PAM-main` 的同级关系。如果以后要完全脱离原目录，再把这两个公开实现复制进本工程即可。

注意：杜克数据集是自然采集的高质量 PAM 图像，数据集本身不包含论文配置里的 `55um_15db` / `55um_35db` 成对 LQ 数据。这里的 `prepare_dataset.py` 明确采用规则零填充稀疏采样生成 LQ；若要严格复现作者实验，应将作者对应的成对 LQ/GT 数据放入相同目录结构，并在配置中替换 LQ 路径。
