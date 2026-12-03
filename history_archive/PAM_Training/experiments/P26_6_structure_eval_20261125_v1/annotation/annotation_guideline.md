# P26.6 HQ-only 标注说明

本包仅含已冻结的训练A集36张和开发B集24张HQ，以及空白提交表；没有LQ、模型预测或测试集。只把本zip交给标注者，不提供分析包中的private_case_key。

第一标注者完成60张；第二标注者按forms/rater_2的24张名单独立完成（A12、B12）。consensus表用于之后的分歧复核。包内DRAFT表不是专家标签，也不是空血管图。

每张至少提交两幅原网格256×256、8位单通道PNG：mask=血管前景255/背景0；reviewed=已确认的前景及背景255/未审查或不能判断0。不得把未审查区域默认当背景。mask正像素必须在reviewed内；不能旋转、缩放、自动对齐或逐图归一化。

以HQ可见结构为参考，不作为组织学金标准。沿血管描绘连续区域，可另附中心线修订文件；正式宽度分层和clDice的参考中心线由人工mask经统一算法得到。无像素标定前只使用像素宽度及相对宽度组，不标记微米级直径。

manual_nodes.branch与endpoint填写完整[y,x]坐标清单，左上为[0,0]，第一项是行y。靠近的同一连接区域只记一次。二维投影交叉但无法确定连接时，标uncertain区域，不强判分叉。越出裁片边缘的断端标crop_exit，不当生理末端。低信噪、重叠、遮挡或边界不清的局部区域可标uncertain；局部宽度不可靠处标width_exclusion。

crop_exit/uncertain/width_exclusion有两种明确状态：RASTER_PROVIDED（提供0/255 PNG）或REVIEWED_NONE（人工检查后确认没有）；初始null必须填写，不能自动视为无。manual_nodes.complete只有完成可评价区域内全量节点检查后才设true；不能用自动骨架节点直接充当人工节点清单。无法完成时保留false并说明，主分叉终点不会发布。

填写真实annotator_id、标注日期、软件版本、HQ-only声明；正式提交才将status从DRAFT改为SUBMITTED_HUMAN_HQ_ONLY。自动候选只能辅助，必须逐条人工修订并注明使用情况。第二标注者在独立提交前不查看第一人的结果；共识阶段保留两份原始标注和争议记录，不覆盖它们。

图片在HQ/；每个角色在forms/下有自己的表。提交目录应为rater_1、rater_2、consensus及可选rasters，各表files中的路径相对整个提交目录，例如rasters/A001_mask.png。提交表不是签名或身份认证，仍需负责人确认标注者与共识来源。
