# R4C-C-B PASS_BENCHMARK_COMPLETE

四卡窗口 206.58 秒，预留 0.2295 GPU-hours。
两份正式权重哈希一致 True，正式训练更新 0。
- scratch 50 个计时步，Median 0.2281 秒，P90 0.2292 秒，P95 0.2359 秒。
- synthetic_pretrained 50 个计时步，Median 0.2227 秒，P90 0.2285 秒，P95 0.2294 秒。
- scratch 936 张完整验证耗时 68.06 秒。
- synthetic_pretrained 936 张完整验证耗时 67.02 秒。
- `scratch` 代表 Checkpoint 920148370 bytes，保存 11.98 秒，恢复 3.63 秒。

预算表按每 500 步及最后一步各验证和保存一次，并显式叠加 20% 余量。两组 I/O 采用 Scratch 代表组实测。情景步数是估算输入，正式训练步数和停止标准待确认。
