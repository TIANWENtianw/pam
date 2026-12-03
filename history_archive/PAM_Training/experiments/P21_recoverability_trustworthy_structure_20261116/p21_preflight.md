# P2.1 预检

PASS：P20/P19完整交付SHA核验，E0 25k/50k原始权重同一scratch训练轨迹、配置/backend/模型源代码一致，CPU核验model state fingerprint。P20完整25k/E1已有预测及E050k monitor三draw均完整、float32/finite、SHA一致。

复用原validation936张/39组和monitor117张，三类ID零泄漏；已有50k draw777的117张直接复用，补齐819张，另固定1张重放一致性探针，最多新增82000 forward。

4/8配对通过936/936；不通过的仅列异常，不造配对、不用4x4模型推理8x8。沿用S4同GT无噪点采样协议并逐值读回验证。所有阈值/分箱/代理区域已写入analysis_parameters_preregistered.json，先于新结果冻结。只用单张空闲GPU，90分钟软上限；无空闲卡只做CPU已有结果分析，不排队或干扰其他任务。

不训练、不改模型/损失/环境，不访问其他Fold heldout GT；梯度/距离/高频区域只是代理，不是血管分割或拓扑标签。
