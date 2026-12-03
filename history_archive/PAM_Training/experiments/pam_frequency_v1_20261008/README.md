# PAM 频带特征 50k 对照

用户授权 GPU 2、3；每个配置两个种子 12345/23456，从零开始 50,000 步，余弦学习率周期同为 50k。4,050 全量训练、185 固定低亮开发验证、450 全量开发验证；500 测试封存。

- GPU2：`rearrange` / C0，子像素重排的同容量特征分支。
- GPU3：`wavelet` / W1，正交 Haar 频带分支。
- 学习层、参数、初始权重相同；只改固定基变换。共享门控 W0 已实现但不在本轮启动。
- 每2k保存权重和验证；保存 loss 原始日志。最终补齐最佳权重的450图评分，以及最佳/20k/50k参考高通误差。
- 已有 NAF50k 最佳权重在新结果目录中重新评分，不修改原始运行记录。
- `declare.py` 冻结协议并校验历史源码；`preflight.py` 检查可逆性、目标独立、观测一致、初始化、恢复与计时；`launch.py start` 运行两组串行种子队列；`analyze.py` 全部完成后自动汇总。

服务器：`/data1/tw/xishu/PAM_Training/experiments/pam_frequency_v1_20261008`。
结果：`/data1/tw/xishu/PAM_Training/runs/pam_vessel_v1/frequency_v1_20261008`。
环境：`/data1/tw/xishu/.venv/bin/python`。

这是候选方法筛查。工程门槛、自动细节代理不代表显著性或解剖恢复；未确立创新。启动后源码冻结。
