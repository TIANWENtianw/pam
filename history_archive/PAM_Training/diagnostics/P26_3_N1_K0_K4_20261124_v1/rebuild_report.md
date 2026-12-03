# K1 Native 数据重建

在独立native_data目录从6张train原始source_png重建144个既有ID，保留72个坐标父裁片、原D4、视野归属。先按原图坐标裁剪，再按bit0水平翻转、bit1垂直翻转、bit2转置，最后重新phase(0,0)采样及nearest展开；无锐化、亮度增益或额外噪声。训练实际采样单位是72个d4=0父图，在线D4序列将另行冻结。

144张逐图source crop、PNG写读哈希、shape及x8配对通过；96张HQ像素与旧版相同，48张原mild_sharpen HQ恢复为native采集灰度。共享观测mask为1024点，缺失64512点。旧数据未覆盖。

valid24继续引用已审计的外部只读native文件，不复制或更换；test只保留已有ID元数据，不读取像素或源图。新增文件和原始输入身份见native_manifest.json与source_input_manifest.json。
