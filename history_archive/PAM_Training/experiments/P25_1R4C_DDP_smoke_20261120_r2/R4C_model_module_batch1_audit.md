# Local Batch=1 CPU 审计

两组均严格加载，FP32、四通道，BatchNorm 和活跃 Dropout 均为 0。已核对 NAFNet 每像素通道归一化、逐样本池化和时间条件。固定尺寸全元素 mean MSE 在四 rank 梯度平均后等价于全局 Batch=4。所有可训练参数是否参与前后向由 Stage B 动态验证。
