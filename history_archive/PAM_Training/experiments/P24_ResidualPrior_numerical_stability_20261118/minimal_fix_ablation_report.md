# 最小修正候选：独立合成测试

当前生产代码未修改。候选只细分原100段固定theta/sigma区间，保持OU定义、总积分theta、maxsigma、终端初始化、alpha不变；在区间内用精确Gaussian边际score，每个子步调用真实IRSDE反向均值/随机项。仅在最终子步省略随机项。概率流ODE单独使用原实现的0.5score系数。

|case|每段子步|SDE方差/协方差相对误差|通过2%|
|---|---:|---:|---|
|1D_small|1|12.0657%|False|
|1D_small|2|5.7570%|False|
|1D_small|4|2.8087%|False|
|1D_small|8|1.3868%|True|
|1D_small|16|0.6890%|True|
|2D_correlated|1|10.1467%|False|
|2D_correlated|2|4.8982%|False|
|2D_correlated|4|2.4050%|False|
|2D_correlated|8|1.1914%|True|
|2D_correlated|16|0.5930%|True|
|1D_broad|1|1.4464%|True|
|1D_broad|2|0.7180%|True|
|1D_broad|4|0.3577%|True|
|1D_broad|8|0.1785%|True|
|1D_broad|16|0.0892%|True|

这证明固定SDE定义下能通过更细积分减小已发现误差，不证明T100 learned checkpoint在fractional time下可用。不能把子步测试通过写成原A1通过，也不能据此解除PAM门槛。

下一最小审计候选是统一epsilon参数化与exact OU posterior或Euler训练目标；需独立配置、推导和解析测试。不得事后乘经验系数。Train-only残差std可作为未来固定归一化候选，当前未应用；既有模型不能直接在推理时临时改变归一化。

本轮未实施PAM无训练修正验证，未评估learned score相关性/cosine/MSE：原100步解析门槛失败，按执行书先停。GT oracle和zero控制仅复用历史数值记录。最初历史轨迹导出脚本的重复字段错误已修复；失败脚本和日志保留在logs/，该错误发生在新的Gaussian候选运行前，没有模型更新或历史产物改写。
