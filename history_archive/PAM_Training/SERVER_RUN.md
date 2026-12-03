# 实验室服务器运行记录

SSH 地址：`10.26.37.52`。直接使用 `ssh 10.26.37.52`，本机 SSH 配置为该地址选择账号 `momi`。

工程根目录：`/data1/tw/xishu`。

- 训练入口和配置：`PAM_Training/`
- 复用的公开模型与 IRSDE 核心：`SSS-PAM-main/`
- 杜克公开数据：`pam_dataset-master/`
- 生成的 GT/LQ：`PAM_Training/data/`
- 虚拟环境：`.venv/`
- 环境版本清单：`environment.freeze.txt`

虚拟环境通过 `python3 -m venv --system-site-packages .venv` 创建，复用服务器已有的 PyTorch/CUDA 依赖。实际入口使用 `.venv/bin/python`；未修改服务器基础 Python 环境。

运行环境为 Python 3.12.2、PyTorch 2.6.0+cu124、torchvision 0.21.0+cu124、NumPy 1.26.4，GPU 为四张 RTX 3090（每张 24 GB）。

已通过实际网络的两步四卡训练、验证采样、checkpoint 保存以及四卡 checkpoint 的单卡推理加载测试。两步测试用于确认执行链路，不能用于评价最终重建质量。

正式训练使用 `config/server_3090.yaml`，参数为全局 batch size 4、256×256 图块、100,000 步；每 20 步打印日志，每 5,000 步验证和保存权重。数据包含 337 张训练图与 38 张验证图，使用 stride=8 的二维规则网格采样后零填充作为训练 LQ（约保留 1/64 像素）。这是一版可运行基线，不能宣称精确复现作者的实验退化方式。

训练已经在 tmux 会话 `pam_xishu` 中启动：

```bash
tmux attach -t pam_xishu
```

查看日志：

```bash
tail -f /data1/tw/xishu/PAM_Training/runs/pam_refusion_3090/train.log
```

正式 checkpoint 目录：

```text
/data1/tw/xishu/PAM_Training/runs/pam_refusion_3090/checkpoints/
```

结束 tmux 的附着视图但保持训练运行：按 `Ctrl-b`，再按 `d`。

若需要从 checkpoint 恢复，先确认没有重复运行的训练进程，然后激活虚拟环境：

```bash
source /data1/tw/xishu/.venv/bin/activate
cd /data1/tw/xishu/PAM_Training
python train.py --config config/server_3090.yaml \
  --resume runs/pam_refusion_3090/checkpoints/latest.pt
```
