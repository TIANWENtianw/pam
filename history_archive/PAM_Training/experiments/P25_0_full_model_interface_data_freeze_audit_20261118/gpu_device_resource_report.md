# GPU与资源核查

当前审计按GPU0单卡配置运行，CUDA_VISIBLE_DEVICES仅为GPU-c0e81bba-3f0b-d6fc-e619-5b2e97377660，逻辑cuda:0对应物理GPU0；torch.cuda.device_count实测1。未启动torch.distributed，不占用/干预GPU1–3，其他作业PID在只读快照中保留。

CPU数据冻结和loader审计为nice10、两线程。GPU0运行合成B1/B4及odd-padding forward、一次B4 backward和一次mock K16；没有optimizer或真实PAM forward。实测峰值allocated约10.113 GiB；该值不包含AdamW优化器状态，也不是P25训练显存保证。

少量合成forward耗时逐项记录在synthetic_full_model_forward_test.json，仅作接口审计参考，包含首次运行开销；没有据此声称能准确预测完整pilot时间。GPU进程结束后资源重新检查，GPU0没有本任务遗留计算进程。
