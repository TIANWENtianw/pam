# PAM SR baselines v1

Full training: 4,050 patches. Selected validation: the same 185 low-brightness patches.
Final test remains unopened. Two seeds (12345, 23456), 20,000 Adam updates, batch four,
FP32, D4 transforms and regenerated stride-eight phase-zero observations. Same MSE +
0.01 SSIM objective and cosine schedule (2e-4 to 1e-6) as the frozen full NAF baseline.

EDSR uses the vendored official EDSR, ResBlock and Upsampler classes, 16 blocks,
64 features, scale eight, one input/output channel. The RGB MeanShift becomes Identity
for normalized grayscale. Original initialization, no pretrained weights. The API
commit lookup was unavailable: `vendor/provenance.json` truthfully records null commit
and exact downloaded file hashes. MIT license is preserved.

LR-NAF uses the official NAFNet core on the 32x32 measured grid, a zero initialized
64-channel ending, PixelShuffle(8), and the same linear-interpolation HR residual skip.
The original broadcast LR skip is removed before rearrangement. Initial prediction is
exactly the same interpolation as the full-resolution baseline.

Both models receive measured values, retain them exactly in the output, and need a
known regular-grid origin. Six sampling origins are evaluated with coordinate alignment
after training; the missing top/left boundary is replicated. Full-frame metrics are
primary. Checkpoints are selected only by the original phase-zero validation SSIM.
Best and fixed 20k weights both receive six-phase evaluation before completion.

These are model baselines, not proposed thesis innovations. Parameter count, upsampler
and initialization differ, so comparisons do not isolate a single architectural factor.
Twenty thousand updates are a matched screening budget, not a convergence guarantee.
Once launched, this entire source directory and its imported frozen dependencies must
stay unchanged. Preflight verifies exact observations, real-data deterministic resume,
GT-independent forward computation and the evaluator on a GPU.
