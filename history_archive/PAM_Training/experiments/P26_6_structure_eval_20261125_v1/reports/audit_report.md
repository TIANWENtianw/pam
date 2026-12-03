# P26.6 准备阶段执行报告

完成时间：2026-11-25T01:13:56.092+08:00。**按用户最新范围完成准备工作；真实专家结构评价与测试推理未执行。**

- 五份权重：B3、两FT、两匹配N0，文件SHA及模型状态SHA核验、76,604,929参数CPU strict load全部通过。未运行任何网络推理或optimizer update。
- 训练144存档视图/72父坐标/6视野；开发24/3视野；test24/3视野（field_01/03/04，每个8张），清单、来源、field、父坐标跨split交叉为0。共192条配对元数据，x8相关576份PNG读取字节作哈希/IHDR核查，未解码测试图像。
- 同split内重叠父裁片对数：train=155、valid=2、test=8。它们并非独立生物样本。近重复隔离依赖历史42源配准记录，本次没有重新用测试像素做SIFT。
- HQ/LQ文件哈希匹配冻结清单；sampled PNG缺少既有文件SHA的只作本次身份固定。测试像素配对相等性及完整解码损坏检查尚未完成，不将元数据通过写成像素检验通过。
- B3文档SHA只有62位，已与正式权重清单核对更正。五份正式文件均匹配，不修改任何原权重。
- 历史source_groups包含42原图预览/筛选记录，三test源保留decoded_sha256；P26.5的false状态只证明该阶段报告的访问范围。本次未发现test命名预测NPZ，不能据此断定全部历史模型访问为零。当前证据只支持经筛选的视野隔离留出，不能声称完全未触碰外部测试。
- 保留并逐字节复制P26.4.3实现；19项原测试通过。新增B3/Z0与对应N0配对、人工节点参考及缺失视野接口，11项通过；专家提交的I/O、草稿拒绝、错误HQ、非二值和越界路径等9项通过。合计**39项合成测试通过**，没有真实结构分数。
- 盲标包60张HQ（A36/B24），沿用冻结盲号；第一标注者60表、第二24表、共识60表。包内不含test、LQ、预测、field映射或模型身份；private_case_key只留给分析者。
- 结项再次核验682个引用原输入的SHA、大小和mtime，均未改变。0GPU秒，0训练更新，0测试解码，0测试推理，0专家标签。

## 交付与使用

[方案审查与修订](P26.6_plan_review_and_revision_V1.1.md) · [待补条件](protocol_gaps.md) · [下一阶段决策](P26.7_decision_memo.md)

标注者只接收 `annotation/P26.6_HQ_only_annotator_packet.zip`。整个准备交付包含private_case_key，不应直接转交标注者。完成后，将角色表放入annotation/submissions/rater_1、rater_2、consensus，rasters按表单相对路径放置。

服务器可用CPU命令（再次检查时选择新的report名称，避免覆盖记录）：

```sh
CUDA_VISIBLE_DEVICES='' /data1/tw/xishu/.venv/bin/python -B /data1/tw/xishu/PAM_Training/experiments/P26_6_structure_eval_20261125_v1/runtime/p266_submission_qc.py --submission /data1/tw/xishu/PAM_Training/experiments/P26_6_structure_eval_20261125_v1/annotation/submissions --report annotation/submission_qc_next.json
```

程序只检查格式与身份一致性，不替代专家/共识签认。protocol/metric_config_DRAFT.json不可直接用于真实评价；protocol/metric_code_hash.json固定的是接口源码版本。正式参数和专家release仍未完成。

服务器目录：`/data1/tw/xishu/PAM_Training/experiments/P26_6_structure_eval_20261125_v1`。
