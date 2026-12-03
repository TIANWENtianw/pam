# P25.1启动前报告

完成时间：2026-11-18T21:45:23.287572+08:00。技术预检PASS；正式训练NOT_AUTHORIZED。

独立正式训练/评估入口已实现并冻结；P25.0、P24.1和P23历史资产未改。4296/157 OOF12k和39固定B12k monitor沿用原冻结路径与SHA。

合成B4前后向通过，参数76,606,081、668个梯度均finite；FP32无AMP。唯一loss来自冻结的unweighted mean BCHW epsilon MSE。新模型初始哈希与P25.0相同，前后向后权重不变。

合成epsilon MSE=0.9957501888275146仅为计算图测试，不是PAM性能；峰值allocated=10.112GiB。optimizer/scheduler配置及checkpoint全状态读写核验通过；AdamW moments只人工物化为规范零缓冲、step0，从未调用optimizer.step。合成I/O文件scope为DISCARD，不是训练checkpoint，也不能warmstart。

正式采样器的合成Gaussian mock检查1600次调用/1599随机项及Raw/DC通过；真实网络只做合成B4计算，没有真实PAM forward。

## 必须在正式启动前确认的执行约定

MSE reduction已有明确冻结定义，无需另选。Train完整4296数据尚无独立P25训练sampler，候选采用randperm(seed777+epoch)、每epoch无放回、batch4，等价沿用P23逻辑全局batch顺序规则。

验证采样seed候选20261118，forward诊断seed20261119；sample子种子按SHA派生，同sample所有路径及checkpoint共享，训练RNG在评价前后原样恢复。

辅助HP/gradient/direction/coverage候选原样复用P23使用的P21指标实现；forward-state score采用未观测域flatten Pearson/cosine/L2范数比，单列为GT条件诊断。这些聚合细节写入配置待确认，不会在未经批准时跑真实数据。

Oracle冻结真实PAM方案没有可执行公式，因此SKIPPED，不自行创造Oracle。

## 尺度停止与Zero对照的冲突

当前保持原阈值std>10或ratio>100；候选统计域为完整Raw残差patch的population std，ratio分母为同sample目标残差std。最终采样残差触发尺度阈值；中间状态记录std、NaN/Inf每步停止。统计域及触发时点均在配置列为待确认执行约定。

合成Zero对照触发了以下严格停止：

```json
{
  "status": "SCALE_BLOCKED",
  "mode": "Zero",
  "interval": 1,
  "substep": 1,
  "network_NFE": 0,
  "residual_std": 54.78344224202442,
  "target_residual_std": 0.04,
  "ratio": 1369.5860560506105,
  "region": "full_patch",
  "population_std": true
}
```

因此即使Learned正常，Zero也可能在首个checkpoint触发SCALE_BLOCKED并停止整个pilot，无法完成原定三节点39组。这不是待批准模型的性能失败，是零score负对照与全pilot尺度停止范围的方案冲突。本轮没有把Zero豁免，也未调阈值或clamp。正式批准前需要明确：保持严格全路径停止并接受可能只得到部分pilot，还是另行明确授权Zero尺度仅记录、Learned仍按原阈值停止。

## 当前停止点

真实PAM forward=0，optimizer.step=0，成功训练更新=0，旧20-update权重加载=0，无正式训练checkpoint。没有PAM MAE/结构恢复结果。GPU1–3未干预。正式训练需用户明确批准本配置、预算及上述执行约定；当前没有授权receipt或训练进程。

准备产物1–7和状态/manifest已生成。合成checkpoint文件仅用于I/O演练、约0.9GB，明确不可用于正式warmstart。

补充核验：在CPU上从不同初始权重构造独立完整网络，实际执行load_state_dict恢复合成checkpoint，全部参数及core SHA精确一致，CUDA未初始化，optimizer.step仍为0。详见prelaunch/model_module_restore_supplement.json。
