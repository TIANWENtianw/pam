# P26.6 提交目录模板

blank_forms 中为原始空表，供协调人备用。annotation/submissions 中只放实际签认后的表单与 PNG。不要把空表填入提交目录。按原规范保存原网格、盲号和相对路径。例如 rater_1/A001.json 中的 files.mask 可写 rasters/rater_1/A001_mask.png。

这份模板仅由协调人保管。每位标注者只接收对应角色的 HQ-only ZIP。共识阶段在收到独立标注后开展。使用离线工具导出的 ZIP 时，把里面的 rater_1 和 rasters 放入 annotation/submissions。保留原始导出包，后续修订另存新版本。

p266_submission_qc.py 与服务器原版逐字节一致。它依赖原 P26.6 runtime 和私有键，在服务器原位置运行，不随标注包发出。QC 只核验提交格式、身份字段一致性和 HQ 绑定。专家签认及独立性由负责人确认。
