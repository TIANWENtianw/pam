# 单卡草案与四卡DDP配置差异

本轮有效profile为GPU0_SINGLE_CARD_DRAFT：world_size1、每卡batch4、global batch4、accumulation1。当前用户仅批准P25.0审计，未批准P25.1训练。

此前四张RTX3090配置与该草案不同，不能直接套用。四卡若保持global batch4，算术上是world_size4×local batch1×accumulation1；若每卡batch4，global batch将变成16。两者仅为配置推演，不是已批准设置。

四卡需独立审查DistributedSampler、每rank RNG、梯度同步、loss归约、恢复与成功更新计数。本轮未运行DDP测试、未改变batch或使用GPU1–3。训练前须由用户明确批准单卡/四卡profile及预算；不会依据技术审计PASS自动启动。
