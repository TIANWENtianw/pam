# PAM 稀疏采样微血管重建科研文档与论文图库（私有仓库）

本仓库用于持续沉淀、版本管理与同步服务器 `/data1/tw/xishu`（项目主线 `PAM_Training / PAM_VFNet / CAS-PAM`）的科研进展总结、实验核心表格、LaTeX 三线表、统计检验结果与论文高清图件。

> **安全与隐私约定**：本仓库严格排除服务器密码、密钥、模型权重（`*.pt`）、大规模预测数组（`*.npz`）与原始图像数据集，仅同步轻量化科研文档与最终绘制的科研图件，并设置为 **GitHub Private（仅私人查看）**。

---

## 最新核心结论速览（2026-12-07 · 毕业论文第 4 章已定稿收官）

> 详见最新完整报告与五图在线预览：[**2026-12-07_PAM_VFNet_最新终局结果与论文图库汇总.md**](docs/2026-12-07_PAM_VFNet_最新终局结果与论文图库汇总.md)

| 研究主线 | 当前状态 | 最终冻结模型 | 封存盲测核心表现（524 图：Duke 500 + Lab 24） | 推理加速与物理保真 |
|---|---|---|---|---|
| **×4 稀疏采样（6.25%，4,096 点）** | **已定稿**（Round 14 / 终版 Fig 2） | **`PAM-VFNet ×4`** | **Duke 500**：PSNR **31.27 dB** / SSIM **0.8977**（+0.63 dB vs FD-UNet，+2.07 dB vs IR-SDE）；**Lab 24**：PSNR **34.98 dB** / SSIM **0.9253**（+1.73 dB vs FD-UNet，+2.99 dB vs IR-SDE） | 快 IR-SDE **86.8×**；观测点误差严格 `0.000000` |
| **×8 极端稀疏采样（1.56%，1,024 点）** | **已定稿冻结**（Round 16.1 / 终版 Fig 1, 3–5） | **`PAM-VFNet ×8`**（NAFNet-B0 + CleanNormConv 5ch + S2 密行交错 + MDSA + ×4→×8 特征蒸馏 + Hard-DC + Low-LR Stage 2，**零 GAN 伪影**） | **Duke 500（35 来源）**：PSNR **25.68 dB**（+1.12 dB ★★★ vs FD，+2.10 dB ★★★ vs IR）、SSIM **0.7192**（★★★）、细线 **39.46%**（★★★）、双线分离 **40.06%**（+20.69 pp ★★★ vs FD）、假骨架 **4.10**（全学习方法最低 ★★★）；**2×2 正交消融 24/24 全正**<br>**Lab 24（3 视野跨设备）**：PSNR **26.64 dB**（+0.42 dB vs FD，+2.09 dB vs IR）、SSIM **0.7612**、2 px 对比 **25.81%**（最高）、假骨架 **5.07**（全学习方法最低） | 单图 **56.67 ms**（快 IR-SDE **73.8×**）；观测点误差严格 `0.000000` |
| **Round 17 开发集前瞻探索** | **已完成验证**（12-06，零接触测试集） | 蓝噪声 / CAS / FFC-Unroll / CharbGrad 4 臂对比 | 无分支在双域上稳定超越 V16.1，正式确认 **Round 16.1** 为毕业论文最终冻结主模型 | 严格遵守封存纪律（`test_pixels_read = 0`） |

---

## 目录结构

```text
xishu-research-docs/
├── README.md                                              # 本文件（科研总览与同步说明）
├── docs/
│   ├── 2026-12-07_PAM_VFNet_最新终局结果与论文图库汇总.md   # ★ 最新终局汇总 + 论文终版 Fig1-Fig5 在线图库
│   ├── 2026-12-03_PAM_VFNet_研究进展汇总与下一步规划.md     # 早期阶段统计、代码审计与研究路线
│   ├── 2026-12-03_FD-UNet对比深度诊断与破局思考.md         # FD-UNet 对比诊断与破局方案
│   ├── 2026-12-03_6张展示图_FD-UNet_PatchGAN_CAS_x8对比分析.md
│   ├── 2026-12-03_全视野大图143_x8整图对比分析.md
│   ├── PAM_VFNet_Codex执行任务书_V8_S2PatchGAN进阶_20261203.md
│   ├── 2026-12-03_Round8_结果深度解读与毕业论文最优收敛方案.md
│   └── 历史研究分支图谱与接续索引.md
├── figures/                                               # ★ 已同步至 GitHub 的论文高清图件与各轮次图集
│   ├── PAM_VFNet_PaperFigures_Final_20261206/             # 终版论文五图 Fig1-Fig5（PNG + 矢量 PDF + 绘图脚本）
│   ├── PAM_VFNet_Round16_1_LowLRStage2_x8_20261206/       # Round 16.1 中英文全套图件（PNG + PDF）
│   ├── PAM_VFNet_Round15_UnifiedFactorial_x8_20261205/    # Round 15 统一高保真模型中文图件
│   ├── PAM_VFNet_Round14_ThesisFinalPack_20261204/        # Round 14 ×4/×8 中文全套图件与 Pareto 图
│   ├── PAM_VFNet_Round12_x8_FinalBlindTest_20261204/      # Round 12 首次 ×8 盲测图
│   ├── PAM_VFNet_Round11_FairFD_NAFNet5GAN_20261204/      # Round 11 公平对照图
│   ├── PAM_VFNet_Round10_IsoTTUR_x8_20261204/             # Round 10 各向同性修复图
│   ├── PAM_VFNet_Round9_NAFNet_FullConv_x8_20261203_191502/ # Round 9 NAFNet 24k 消融图
│   └── PAM_VFNet_Round8_S2GAN_Upgrade_20261203/           # Round 8 帕累托与全视野 143 对比图
├── server_snapshots/                                      # Round 2–17 核心报告、LaTeX 表、CSV、统计检验与冻结清单
├── history_archive/                                       # 服务器 /data1/tw/xishu 全量去重历史文档（750 份）
└── scripts/
    ├── sync_from_server.py                                # 从服务器拉取最新 Markdown/CSV/JSON 报告（不含密码）
    └── sync_to_github.ps1                                 # 一键拉取并同步推送至 GitHub 私有仓库
```

---

## 日常一键同步到私人 GitHub 仓库

### 1. 已绑定私有仓库
本仓库已通过本地 SSH Key 绑定至私人仓库 `git@github.com:TIANWENtianw/pam.git`（分支 `main`）。

### 2. 后续随时同步服务器最新科研文档到 GitHub
```powershell
# 方式一：仅将本地更新的文档/图件推送到 GitHub
.\scripts\sync_to_github.ps1 -Message "docs: update research notes and figures"

# 方式二：先从服务器拉取最新实验报告快照，再自动提交并推送到 GitHub
.\scripts\sync_to_github.ps1 -PullFromServer -Message "sync: update latest server results"
```
