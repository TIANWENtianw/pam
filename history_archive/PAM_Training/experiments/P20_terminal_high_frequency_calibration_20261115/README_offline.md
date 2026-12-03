# P2.0 服务器独立流水线

独立session、stdin=/dev/null，无本地回调；本机离线不影响。顺序为CPU资产配对预检→四卡单元测试→train-only128batch校准λ→E0/E1配对25k→完整100步monitor验证→25k自动门槛→E0继续50k，仅门槛通过E1才继续50k→共同候选936张full验证→来源组统计/报告/哈希→停止。

状态analysis_status.json，阶段logs/current_job.json，训练曲线training_curve_E0/E1.csv，日志run.log及logs/*_stdout.log。任何硬性失败自动停止，不修改批量/LR/λ、不重抽seed。禁止重复启动；所有checkpoint仅本轮scratch/本轮resume。
