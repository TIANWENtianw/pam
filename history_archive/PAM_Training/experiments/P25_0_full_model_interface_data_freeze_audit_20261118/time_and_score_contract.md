# 时间、单位和score契约

使用P24.1原100段theta、dt和sigma，tau是累计theta时钟，H固定。a=exp(-tau)，b=(50/255)*sqrt(1-exp(-2tau))；epsilon=-b*score、score=-epsilon/b，符号和单位与OU扰动相同。没有额外255、scale、sigma²误用。tau0显式拒绝。

tau扰动广播为B×1×1×1，模型时间为100tau/H、shape B、float32连续值；内部物理时钟允许float64累计以保留P24.1精度，未整数化。B4各样本采用不同非整数tau，CPU/GPU扰动和score往返一致。

P24.1原适配器的GPU构造分支因CPU零张量与GPUtheta拼接而失败，已停止并记录；只在P25.0 DeviceSafeClock副本把canonical时钟表留在CPU，实际SDE系数仍在GPU。其余十个数学/采样方法原样继承，CPU101个时钟节点与原适配器逐位一致，GPU同theta时钟和H一致。未修补任何历史文件。

K16实际在GPU0合成输入上调用真实IRSDE反向均值与dispersion，mock给解析Gaussian epsilon，实测NFE1600、随机项1599；仅t1,j1关闭随机项，无score0调用。真实网络仅少量代表性合成forward/backward，未执行1600次真实网络采样或任何PAM图像推理。Raw/DC分开、alpha1，观察与未观察位置的逐元素逻辑均通过。
