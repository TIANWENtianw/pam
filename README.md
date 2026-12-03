# PAM 稀疏采样微血管重建科研文档库（私有仓库）

本仓库用于持续沉淀、版本管理与同步服务器 `/data1/tw/xishu`（项目主线 `PAM_Training / PAM_VFNet / CAS-PAM`）的科研进展总结、实验核心表格、代码审计记录与下一步研究规划。

> **安全与隐私约定**：本仓库仅同步轻量化科研文档（Markdown / CSV / JSON）与同步脚本，严格排除服务器密码、密钥、模型权重（`*.pt`）、大规模预测数组（`*.npz`）与原始图像数据，并设置为 **GitHub Private（仅私人查看）**。

---

## 最新核心结论速览（2026-12-03）

| 研究主线 | 当前状态 | 推荐冻结方案 | 核心量化表现 | 封存盲测状态 |
|---|---|---|---|---|
| **×4 固定稀疏采样（6.25%，4,096 点）** | **已闭环**（Round 3–4） | `NAFNet-B0 + 复合损失 + DC + 5% PatchGAN`（清晰度帕累托前沿） / `FD-UNet` & `NAFNet-B0 纯 L1`（保真基座） | Lab 封存盲测：2px 对比度/HQ **86.21%**（+12.97 pp vs FD-UNet），双线分离 **94.97%**，PSNR **34.71 dB**，单图 **31.10 ms**（快 100 步 SSS-PAM **102.3×**） | **已完成**（Lab 24 图 / 3 视野 + Duke 500 图） |
| **×8 因果自适应采样（1.5625%，1,024 点）** | **验证收官冻结**（Round 7.1，2026-12-03 14:07） | **`V7.1 FineScout + 蒸馏`**（512 交错预扫 + FineScoutNet_512 + 512 B-scan 行段补采 + CleanNorm + 均匀 L1 + ×4 跨倍率特征蒸馏） | Lab 验证：细线保持 **35.83% ± 0.42%**（+10.63 pp vs 规则 ×8，+6.89 pp vs S2，+13.22 pp vs V6），双线分离 **34.04% ± 3.44%**（追平非因果 Oracle 33.91%），假骨架 **5.60**（全组最低），针刺伪影归零；Duke 验证 5/5 指标优于纯 L1 | **尚未启封**（`test_pixels_read: false`，待决定先盲测或先做 V7.2 改进后再一次性启封） |

---

## 目录结构

```text
xishu-research-docs/
├── README.md                                              # 本文件（科研总览与同步说明）
├── docs/
│   ├── 2026-12-03_PAM_VFNet_研究进展汇总与下一步规划.md     # 完整阶段统计、代码审计与下一步研究路线
│   ├── 2026-12-03_FD-UNet对比深度诊断与破局思考.md         # 针对干净GT与全域下FD-UNet对比的深度诊断与破局方案
│   ├── 2026-12-03_6张展示图_FD-UNet_PatchGAN_CAS_x8对比分析.md # 6张验证图上FD-UNet/PatchGAN/CAS同口径对比
│   ├── 2026-12-03_全视野大图143_x8整图对比分析.md           # 原始1000x979全视野大图143.png的6模型整图对比
│   ├── PAM_VFNet_Codex执行任务书_V8_S2PatchGAN进阶_20261203.md # V8.1 Codex实操任务书
│   ├── 2026-12-03_Round8_结果深度解读与毕业论文最优收敛方案.md # Round 8 帕累托解读与 CAS-FDUNet 终局收敛方案
│   └── 历史研究分支图谱与接续索引.md                       # 2026-09至12全分支时间轴与历史文档快速入口
├── server_snapshots/                                      # Round 2–7.1 核心报告、表格 CSV 与冻结协议快照
├── history_archive/                                       # 服务器 /data1/tw/xishu 全量去重历史训练与分支文档（750份）
│   ├── PAM_Training/                                      # experiments / handoff / runs / diagnostics / predictions
│   └── PAM_NAFNet_DCR/                                    # 独立工程化 B0 + DCR 审计与恢复文档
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
# 方式一：仅将本地更新的文档推送到 GitHub
.\scripts\sync_to_github.ps1 -Message "docs: update research notes"

# 方式二：先从服务器拉取最新实验报告快照，再自动提交并推送到 GitHub
# （如服务器尚未配置免密 SSH，将安全提示输入密码或读取环境变量 MOMI_SSH_PASSWORD）
.\scripts\sync_to_github.ps1 -PullFromServer -Message "sync: update latest server results"
```
