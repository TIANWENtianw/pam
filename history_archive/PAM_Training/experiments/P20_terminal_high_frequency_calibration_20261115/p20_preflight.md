# P2.0 预检

PASS：P1.9全部1664项交付哈希及实际split通过；训练157组4296张，验证39组936张，三类ID交集均0；5232张GT/observed4/LQ4逐项核验。monitor每验证组按sample_id排序前3张，共117张，结果产生前冻结。

原P1.5实际四卡global batch=4，每卡1张，accumulation1；本轮复用而非增大批量。四卡均空闲。FP32/backend、Lion、LR、无梯度裁剪、无EMA和无增强沿用源码；两臂同一50k余弦调度和相同更新预算。原100k checkpoint不作为初始化。

终态公式与unit tests通过后才校准lambda；校准只读train。训练/验证和25k/50k门槛由冻结配置约束；不训练其他Fold/F1/NAFNet、不替换OOF。
