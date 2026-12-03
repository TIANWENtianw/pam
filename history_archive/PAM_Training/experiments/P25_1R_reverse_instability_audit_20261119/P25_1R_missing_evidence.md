# P25.1-R 缺失证据

- 固定Validation GT条件forward-score质量：未测量。
- 原轨迹逐步epsilon_hat/score/drift/noise数组和分项统计：未记录，不能从std唯一反演。
- 同初态同RNG真实Zero路径：原Pilot未执行；解析Zero矩递推不替代该证据。
- GPU逐位重放：未获本阶段授权，未执行。
- 血管级人工/组织学标签：不存在；lowGTsupport不能称为解剖学无血管。
- 400个训练tau原日志未逐样本保存，但本次已从CPU RNG完整精确恢复并逐位核验，不再列为数值不可恢复。

缺失内容未伪造，未以模型猜测或训练loss替代。
