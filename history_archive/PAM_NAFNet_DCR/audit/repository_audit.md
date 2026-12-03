# 旧项目审查

审查日期：2026-11-04。证据为服务器代码与本轮逐文件核验；未启动训练，未读取最终500张或封存MAP。

当前权威状态为 PAM_Training/handoff/CURRENT_STATE.json：clean_fidelity2k_v1_20261104 已结束且质量门槛未通过，无自动追加训练。冻结代码清单本轮全部匹配。旧目录不作修改。

旧网络不是普通单输入NAFNet：DenoisingNAFNet_arch.py 的 ConditionalNAFNet.forward(inp,cond,time) 实际输入拼接 [inp-cond,cond]，带时间条件，输出噪声预测；没有原版NAFNet的输入图全局残差输出。旧直接GT实验的 model(lq,lq,1) 则是 [0,lq] 加固定时间条件，仍不等于标准NAFNet。

IR-SDE训练以GT构建随机前向状态，反向一步均值L1监督；推理只用LQ作mu，从带噪LQ走100步EM，不输入GT。source722k还经过端点像素/频谱训练，并非纯原始L1模型。control2k只更新解码器；fidelity2k增加低时间解析HQ监督；二者均从source继承，不是从头训练的新B0。

证据：evidence/code_read.txt、code_more.txt、model_metrics.txt、upstream.txt；旧checkpoint及评估收据路径记录在旧protocol和最终报告，不复制巨大权重。本轮核验代码和数据哈希，未重新遍历巨大权重的字节；权重身份依据已有冻结收据，不声称本轮重算了权重哈希。

新项目位于 /data1/tw/xishu/PAM_NAFNet_DCR，与旧项目并列。当前建立审查、manifest、数据读取/采样测试和B0合同；尚未实现/验证正式模型及训练器，不将项目骨架称为B0训练完成。
