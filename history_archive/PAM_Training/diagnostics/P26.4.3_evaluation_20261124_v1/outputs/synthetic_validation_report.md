# P26.4.3 合成扰动质检

服务器及本地共用同一组 19 项测试。覆盖完全一致、细分支删除、断裂、额外与重复分支、膨胀和腐蚀、平移、裁切末端、reviewed 排除、不确定连接、闭合环和空 ROI。信号测试检查同一横截面的零差异、CNR、峰位和多峰截面排除。独立临时合成包验证 24 张契约、网格拒绝、逐图 CSV、逐视野和配对汇总。

骨架使用 2D Zhang 实现。管径使用 2×欧氏距离变换，仅保留最近真实背景比未评区域更近的骨架点。宽度误差比较通过中心线匹配的点，并排除不确定或不适用位置。 [scikit-image 骨架定义](https://scikit-image.org/docs/0.23.x/api/skimage.morphology.html#skimage.morphology.skeletonize) · [SciPy 距离变换](https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.distance_transform_edt.html)

边界 F1 测试使用单条细线，避免粗血管的两侧边界在较大偏移时偶然贴合。遇到此几何情况，应联读中心线和宽度误差。clDice 用骨架对对侧区域的重叠构成。 [Shit 等，CVPR 2021](https://openaccess.thecvf.com/content/CVPR2021/html/Shit_clDice_-_A_Novel_Topology-Preserving_Loss_Function_for_Tubular_Structure_Segmentation_CVPR_2021_paper.html)

连接检测采用保守口径。错误桥接仅在专家已复核连通性、预测含可定位的无支持连接路径、两端有支持且对应两个完全可评的专家分量时认定。靠近裁切或不确定区的候选保留为 unresolved。直接贴合而无可定位无支持跨度的连接仍需专家审查。FWHM 仅对固定 HQ 截面和有明确单峰的对应恢复截面报告，并保留配对支持数。

抽样网格不一致的真实样本须先用独立冻结的共同流程配准并提供证据。当前执行入口支持已确认同一网格的输入。合成通过证明实现响应符合指定案例，真实血管分数和可辨识尺度仍需专家回件验证。
