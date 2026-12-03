# 划分与泄漏审计

Train 为 4296 个 patch、179 个源图、157 个内容组。Validation 为 936 个 patch、39 个源图、39 个内容组。冻结 monitor 取每组最小 sample_id，共 39 张。

逐行追到源图归档和裁剪坐标。当前两集合的 patch ID、源图 ID、内容组、GT 文件和解码哈希，以及源图文件和解码哈希交集均为 0。Train 五折 fit/held-out 内容组隔离通过。这个检查覆盖完全相同的源图及已分组的近重复。

复查历史源图配准结果，已有命中 9 对跨划分，其中历史 strong_overlap 标记 0 对。历史配准的检出率未知，不能用零强命中证明没有空间重叠。

根据带日期且含 _Image 编号的归档文件名，检出 8 个跨划分采集前缀。这是序列归属线索，需要原采集记录确认。未发现可直接核验的动物编号、体数据编号、物理 spacing 或扫描方向。

已有 GT 是归档二维 PAM 图经裁剪和部分旋转、翻转、亮度处理得到的密集图像参考。稀疏输入在图像域从该参考取点。现有清单未提供原始采样信号、物理完整采样基准或人工血管标签。

Stage B 现行方案需要先解决采集归属。若只能确认一个独立采集体，应按可配准空间块划分并设置隔离带。若继续使用现有内容分组，仅能做该冻结图像域基准上的描述性比较。独立来源比较应先核实采集单位并锁定受影响样本的处理策略。实际划分没有改动。

|文件名前缀线索|Train 源图 ID|Validation 源图 ID|
|---|---|---|
|190314_brainpractice 4|sf187b0c4f6b7, sf3842523e9a0|s8c89e74b67aa|
|190322_brainpractice 3|s5ec9f5d2fc96, sa0362883f6ff|sa62ad5c3a586|
|20190412_epiinj_thinnedskull 3|sae6ca8680625|sf4d22ada339e|
|20190418_thinnedskull_epi_mousemovement_imgblurr 9|s8f57ebc4050a, sbe5d8fec5c55, sfdfab24d0dbf|s2d0f197a5494, safc8b4294875|
|20190425_thinnedskull_epi 19|s0b9e42501d43, s13d4e78c35aa, s3130570d7d05, s39375e9b8c1e, s5ca6ec4d5554, s655b9af1165e, s767c80bdb2e4, s825ebd84c1d5, s9a498a38ebb3, sa8413ba337ee, sc9d793377249, scaf925913c1c, sda44b10696b3, sf3b254f2006d|s33a0097e3a93, sa6562d8178a6|
|20190503_thinnedskull_epi_prethin1day 5|s075d2e1987d0, s1fd9bcd70b88, s2e3510ec7a2a, sab721ca4dfc5|s861856d295aa|
|20190508_thinnedskull_epi_by 2 3|s499e9311b799|s8df2faccc1a0|
|20190524_ear_drug 8|s3de46671f112, s46fdd2d38f09, s537c79257214, sa62c376619ab, sc17fd91aa7a2|sb24c288026cc, sfebe236e9657|

|源图 A|源图 B|历史 strong_overlap|配准像素相关|
|---|---|---|---:|
|s052051c7f523|s7bcf55ce5386|False|0.9018461281284719|
|s062651cae759|s4c09a4d13200|False|0.9486690582849477|
|s46fdd2d38f09|sb24c288026cc|False|0.9336671806206835|
|s4a787cf8d493|s6dd41cfb68da|False|0.9029556415224204|
|s4a787cf8d493|s874e3dde78c5|False|0.940841870706354|
|s4a787cf8d493|sb1ce8cdb21f5|False|0.9371983738019604|
|s4c09a4d13200|s91facf8784a1|False|0.9110372381074878|
|s537c79257214|sb24c288026cc|False|0.9474640362098173|
|sa62c376619ab|sb24c288026cc|False|0.9043331034718308|
