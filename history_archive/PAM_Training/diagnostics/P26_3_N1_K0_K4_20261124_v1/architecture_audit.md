# K0 ConditionalNAF 源码审查

实测参数76,604,929，无运行buffer；encoder blocks=[1,1,1,28]、middle=1、decoder=[1,1,1,1]，共36个NAFBlock。256输入时依次为64@256²、128@128²、256@64²、512@32²、1024@16²，再解码至64@256²。

接口是forward(inp,cond,time)，首先拼接inp-cond与cond；Direct调用model(LQ,LQ,1)，第一组图像通道因此为零。原输出为ending(feature)，没有把LQ加回。inp_res只被clone，未用于返回值。

原模型已经具备多级尺度、局部depthwise卷积和全局空间均值通道门控。不能将新设计描述为首次赋予网络多尺度/全局上下文。新增MSC是并行dilation上下文消融，插在1024通道bottleneck之后；DRH接64通道全分辨率decoder特征，只对原ending输出附加signed correction。旧主干的条件/time调制、skip、padding/cropping和输出语义全部保留。

历史B3和B4权重均已CPU strict=True加载，键名和张量形状兼容同一原骨干。K0没有GPU调用或optimizer更新。动态shape及源文件哈希见JSON。
