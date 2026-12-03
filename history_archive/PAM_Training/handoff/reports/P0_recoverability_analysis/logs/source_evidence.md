## /data1/tw/xishu/PAM_NAFNet_DCR/data/sampling_operator.py

```text
import numpy as np
def observe(gt):
    if gt.ndim != 2 or any(n % 8 for n in gt.shape): raise ValueError("Expected 2D dimensions divisible by 8")
    return np.ascontiguousarray(gt[::8,::8])
def expand(obs): return obs.repeat(8,0).repeat(8,1)
def mask(shape):
    m=np.zeros(shape,dtype=bool);m[::8,::8]=True;return m

```

## /data1/tw/xishu/PAM_NAFNet_DCR/data/dataset.py

```text
import csv,hashlib,io
from pathlib import Path
import numpy as np
from PIL import Image
from .sampling_operator import observe,expand,mask
class Pairs:
    def __init__(self,manifest):
        self.rows=list(csv.DictReader(Path(manifest).open(encoding="utf-8")))
        if len({r['sample_id'] for r in self.rows})!=len(self.rows): raise ValueError("Duplicate sample IDs")
    def __len__(self):return len(self.rows)
    def __getitem__(self,i):
        r=self.rows[i];a={}
        for k,col in [('gt','gt_path'),('lq','lq_path'),('observed','raw_obs_path')]:
            raw=Path(r[col]).read_bytes()
            if hashlib.sha256(raw).hexdigest()!=r[k+'_sha256']:raise ValueError("Changed bytes")
            x=np.asarray(Image.open(io.BytesIO(raw)))
            if x.dtype!=np.uint8 or x.shape!=((32,32) if k=='observed' else (256,256)):raise ValueError("Bad image")
            a[k]=x
        if not np.array_equal(observe(a['gt']),a['observed']) or not np.array_equal(expand(a['observed']),a['lq']):raise ValueError("Bad pairing")
        return dict(lq=a['lq'][None].astype(np.float32)/255,gt=a['gt'][None].astype(np.float32)/255,mask=mask(a['gt'].shape),sample_id=r['sample_id'],source_id=r['source_id'],group=r['group'])

```

## /data1/tw/xishu/PAM_NAFNet_DCR/configs/nafnet_b0.yaml

```text
stage: engineering_preparation
formal_training_authorized: false
model:
  family: standard_NAFNet
  in_channels: 1
  out_channels: 1
  initialization: scratch
  architecture_version: null
  width: null
loss: L1
data:
  train_manifest: manifests/train.csv
  dev_manifest: manifests/dev.csv
  fixed26_role: development_subset_only
  normalization: uint8_div_255
  online_augmentation: none
  sampling_stride: 8
  sampling_phase: [0, 0]
training:
  max_steps: null
  optimizer: null
  seed: 12345
evaluation:
  report_raw_and_legacy_clip_separately: true
  data_range: 1
  aggregation: patch_then_source_then_equal_content_group
prohibited: [IR-SDE, diffusion, Hessian, edge_loss, FFL, DC, pretrained_weights]

```

## /data1/tw/xishu/PAM_NAFNet_DCR/audit/sampling_operator_audit.md

```text
# 采样算子

审查日期：2026-11-04。证据为服务器代码与本轮逐文件核验；未启动训练，未读取最终500张或封存MAP。

已由 sparse_pair、实际load路径和全部配对数组确认：

`A(x)=x[0::8,0::8]`，相位(0,0)，横纵间隔8，观测比例1/64=1.5625%，不是总采样率1/8。`LQ=repeat(repeat(A(GT),8,axis=0),8,axis=1)`，是最近邻上采样，不是零填充、不做块平均或抗混叠。

observed文件存在且与A(GT)逐元素相等，可作为本模拟协议的raw_obs；不是独立硬件原始观测。mask可由已证实的坐标精确构造 M[::8,::8]=1。mask_path留空表示程序生成，不能把整幅LQ像素都当作观测。

B0只接收LQ，输出HQ；mask只用于审计/指标，绝不作为新增输入、投影或损失。当前未实施DC。

```

## /data1/tw/xishu/PAM_NAFNet_DCR/audit/split_leakage_audit.md

```text
# 划分与泄漏审查

审查日期：2026-11-04。证据为服务器代码与本轮逐文件核验；未启动训练，未读取最终500张或封存MAP。

训练6768裁片/282来源/246检测内容组；开发84裁片/13来源/9内容组。manifest源划分先于重切片。source_id、检测content_group和解码GT哈希跨train/dev交集均为0；集合内GT精确哈希均唯一。

Fixed-26是84的子集，且已长期用于方案比较，必须标为开发子集，不能改名为独立test。新项目仅导出train.csv/dev.csv；test没有冻结，明确标记UNRESOLVED，不创建伪造测试清单。

content_group来自图像配准强重叠检测（相关阈值0.95等），不能证明不同动物/体数据/采集批次独立。历史near_duplicate_audit.json原记录随证据保存；本轮未再解码源MAP或重跑全量近重复匹配。其阴性结果也不保证不存在所有近重复。最终500及封存来源未读取，train/test泄漏因此未宣称核验通过。

```
