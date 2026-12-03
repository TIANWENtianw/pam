# PAM residual feedback: one bounded alternative

The frequency branch did not pass its matched capacity control. This alternative tests feedback of previous-stage image residuals into otherwise identical correction heads. It borrows the progressive residual idea from LapSRN (arxiv1704.03915), retains the original full-resolution NAF32 backbone, and does not implement the official LapSRN architecture.

Both variants capture the same NAF decoder features at64/128/256 pixels, have the same three zero-output heads and residual aggregation, and mask corrections tozero at observed sites at every scale. Heads contain3x3(C+1)->32,GELU,3x3(32->1). The only variant difference is the image channel of heads2/3: original interpolation, or interpolation plus lifted previous correction. The linear lift preserves even-index sample coordinates and replicates the far boundary.

Original final-image MSE+0.01(1-SSIM), full4050 training data,185 fixed primary validation,450 contextual validation, batch4FP32,50k cosine schedule and seeds12345/23456 are retained. No additional intermediate supervision is used. Both start at the original NAF prediction and enforce the same measured values. Existing NAF50k scores are reused with hashed references to the separate same-weight full-cohort evaluation. The500 final test images remain sealed.

GPU2 runs independent; GPU3 runs feedback. Each worker runs seeds sequentially and waits if another compute process occupies its authorized card. It never stops other jobs. The coordinator automatically evaluates best/fixed checkpoints, retains raw loss/validation tables and applies the same engineering gates. It does not launch another method after completion.

Freeze every.py file in this directory once protocol and preflight are accepted. Keep later analysis repairs outside this directory. Smoke is implementation validation, not evidence of performance or novelty.
