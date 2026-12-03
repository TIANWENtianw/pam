# P1.8 CPU 预检

PASS。冻结100张、50组，按规定hash每组最多2张，在GT/误差payload读取前完成选择。原始Fold1 5232/1536三类ID交集为零。12k/50k/100k中合格节点：[12000, 50000, 100000]，CPU安全读取checkpoint核验config、step、scope、键/shape、原始模型fingerprint及文件SHA。

仅使用一张GPU：0，NVIDIA GeForce RTX 3090，UUID `GPU-c0e81bba-3f0b-d6fc-e619-5b2e97377660`；预检无compute进程，GPU utilization=0，可用显存24110MiB。资源授权沿用用户已允许0–3的服务器GPU范围，本轮进一步限制为该一张。每样本复查他人GPU进程，冲突则停止，不占用或终止他人任务。

预计33.7 GPU分钟，最多300条100步轨迹；A1零额外网络前向。派生预测约104.9MB，磁盘可用565.0GB。100k A0供B复用，不额外计算。

原始采样t=100→1，最后一步仍加Gaussian；同一终步状态只算一次score/mean，再分A0/A1。历史回放容差max_abs≤1e−5，配对噪声恒等容差5e−7，均在GPU前冻结。当前库版本和原numeric_backend记录齐全，历史库版本缺少归档，因此不预先保证历史逐位复现。

本轮为已参与决策Fold1的事后机制诊断，不训练、不选优替换OOF权重、不启动其他折或F1、不生成图片。
