# PAM 区域误差诊断

仅使用已有权重与固定 train/valid 名单，不训练、不改目标、不使用最终测试集。

- `audit.py`：既有检查点推理，逐图保存官方指标、梯度/频带描述量、三种预先固定阈值的亮区诊断。
- `summarize_regions.py`：复核完整名单和分区覆盖，汇总区域、采集日期及探索性亮区覆盖率分组。只用 Python 标准库。
- `plot_regions.py`：将全部固定验证队列的区域占比绘制为科研图。

服务器复算统计：

```bash
cd /data1/tw/xishu/PAM_Training
/data1/tw/xishu/.venv/bin/python experiments/pam_error_audit_v1/summarize_regions.py \
  --input runs/pam_error_audit_v1 --output runs/pam_error_audit_v1
```

不要重复运行 `prepare`，它要求输出目录不存在。已有诊断可以直接汇总，无须再次训练或推理。

本地汇总输入为 `outputs/pam_error_audit_v1/completed`。完整结果解释与上游筛选证据位于 `outputs/pam_error_audit_v1`，服务器对应 `runs/pam_error_audit_v1`。

亮区阈值在推理前固定；覆盖率分组在查看结果后加入，仅用于探索内容差异。未来使用其作为评估分层时应冻结当前规则，并保留全队列指标。该分组没有产生新的官方测试结果。
