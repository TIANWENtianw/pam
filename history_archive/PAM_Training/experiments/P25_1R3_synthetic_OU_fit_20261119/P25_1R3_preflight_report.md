# P25.1-R3 Stage A预检报告

预检PASS。用户最新明确指令“允许GPU0实验”授权先预检后StageB；没有把文档本身当作训练授权。GPU模型尚未初始化，GPU forward/backward/optimizer.step均0。

节点定义：tau_nodes[0]=0，正物理节点1..100；采用物理t39/t95，即数组索引39/95、正节点列表zero-based38/94。精确值见mappingCSV，与冻结Stage2节点及P24.1 clock一致。

训练种子20261120、独立验证种子20261121，各4个固定Gaussian FP32空间场，各自在两个tau下形成8个输入。模型seed777全新初始化；不读取任何历史权重或optimizer state。条件为LQ4=B0=0，CPU构造stride4 phase00 mask。每步B4两个节点各2个，奇偶步交换使每字段两节点平衡。

100训练forward+20评估forward，100backward和100optimizer更新上限；0/10/25/50/100同时评估固定训练与独立验证集。600GPU秒包括初始化、训练、评估及本实验checkpoint写入。预计5个本实验checkpoint约4GB；源CP100只hash封存，绝不反序列化或加载。

验证判据按每个tau4噪声场联合像素统计，两个tau均须达到MSE≤0.25、Pearson≥0.90、beta1/stdRatio在[0.8,1.2]、absbeta0≤0.05及解析基线/finite检查。逐样本另报；几乎无相关性的FAIL操作定义为两个节点absPearson均<0.1。所有规则在GPU调用前冻结，不按结果调整。

CPU解析恒等式通过；容差MSE≤1e-12、maxabs≤1e-6，实测误差见identityJSON。参考仅是Synthetic R=0数学映射，不是PAM Oracle。AdamW betas(.9,.9)、wd0、CosineT1000至1e-7及opt→scheduler顺序沿用源配置，不把Tmax改为100。

资源与模型配置来源哈希已核验。没有真实PAM数组读取，GPU0资源无冲突。StageB只能按本次frozenconfig运行，不自动重试、改batch/精度/lr/预算，也不进入K16或PAM。
