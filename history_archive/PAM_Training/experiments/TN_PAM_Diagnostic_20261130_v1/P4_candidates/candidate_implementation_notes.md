# 新骨干预研判定

E3 历史数据来自同一组 ×8 phase00 Duke 训练和 Dev84 开发协议。E3 的 NAFNet-B0 是 17.11M 参数的确定性骨干。当前 Lab D4+75% 使用的是 76.60M 参数的 ConditionalNAF，因此历史 E3 数字只用于选择公平对照候选。

Restormer-Small 两个种子均改善共同有效单峰宽度和固定谷值。两种子的等权 Missing MSE 增加 5.77%、5.56%，故可用于有针对性的备选对照。已有源码与权重归档，正式比较需统一 Lab 适配、输入信息和训练预算。

MambaIRv2-S 的服务器源码与单通道旧训练产物已找到。上游项目使用 Apache-2.0，历史适配使用 CUDA Selective Scan，E3 参数量约为 0.77M，训练显存和延迟较高。归档内的复现版本需要保留原固定依赖。 [MambaIR 上游](https://github.com/csguoh/MambaIR)

AFDU-Net 在随机掩膜稀疏 PAM 中使用显式掩膜和多尺度特征。当前服务器路径搜索和论文附带资源未核到官方源码及权重。若自行实现，记录为受 AFDU-Net 启发的候选，保持 ×8 phase00 与条件信息一致，并将结构改动与新增掩膜信息分开消融。 [IE-PAM 原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12365337/)
