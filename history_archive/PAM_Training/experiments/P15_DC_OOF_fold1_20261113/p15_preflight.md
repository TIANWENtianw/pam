# P1.5 资产预检

PASS。6,768 组 GT/LQ4/B0/IR 全部逐 ID、来源、尺寸和 SHA-256 通过；13,536 份预测收据通过。282 个 source_id、246 个 source_group。

GT/LQ4 为 uint8，预测为 Raw float32，256×256，无 NaN/Inf。全部 GT 与冻结 4×4 phase00 采样关系一致。归档协议为固定 /255，SSIM data_range=1；原生 0–255 单位另行保留。既有 ROI 为待人工核验的 GT 规则代理，不作为真实血管标注。

全部计算在服务器 CPU 上完成，未加载模型，未写入原始数据。详见 p15_preflight.json 与 p15_preflight_per_sample.csv。
