# B0 recipe differences

Retained E3-A architecture, Seed777 scratch initialization, AdamW/lr/betas/clipping, autocast/scaler implementation, no augmentation/EMA. Changed cohort from Train6768/Dev84 to P20 Train4296/Validation936; scheduler horizon and successful update budget from12k to50k; fixed checkpoints12k/25k/50k. No historical sample-order parity claim across different cohorts. E0 uses Lion/FP32 whereas B0 uses its own validated AdamW/FP16 recipe.
