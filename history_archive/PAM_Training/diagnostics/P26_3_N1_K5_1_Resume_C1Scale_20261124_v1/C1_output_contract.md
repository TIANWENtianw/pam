# C1 输出变量核验

ConditionalNAF 的 C1 输出在冻结源码中命名为 `noise`，推理中作为噪声量 εθ 使用。score 等于 `-εθ / sigma_bar(t)`。
训练监督是反向均值一步与解析 `reverse_optimum_step(xt, x0, t)` 的像素 L1。训练目标间接约束网络噪声预测。
冻结源码 `/data1/tw/xishu/SSS-PAM-main/IRSDE/IRSDE/utils/sde_utils.py`，SHA256 `b05778ef8be2e597ddadbf047481e71b3c6fe31e45638a63b3628dc2c1f0a924`。CPU 在 t=1、50、100 验证转换与反向更新公式。
