# Auxiliary supervision diagnostic experiments

The two completed seeds did not establish a stable best-checkpoint SSIM benefit
for the direction module or joint prototype. These are troubleshooting controls,
not a new method claim. Keep the low-brightness selected cohort as the main scope.

- `bce_only`: identical NAFNet plus 33-parameter auxiliary weak-mask head; weighted
  BCE weight 0.01, no clDice, active from step 1.
- `structure_ramp`: identical original structure model and full auxiliary loss;
  zero auxiliary weight through step 2000, linearly increase to full weight at
  step 4000. Reconstruction objective is active throughout.
- Full-training baseline seed 23456: same original NAFNet training loop and 4050
  parent training patches. Paired with the selected-training baseline of that
  seed; identical selected-validation names, update budget and checkpoints.

Two auxiliary runs use 1125 training and 185 selected-validation patches, seed
12345, 20000 steps, batch 4, original FP32/Adam/schedule/augmentation. They reuse
the frozen models, data and metric helpers; candidate changes are recorded in a
new code directory and checkpoint contract. All directly observed pixels remain
identical. Weak labels remain automatic proxies, not anatomical annotations.

Checkpoint selection remains highest selected-validation SSIM; compare both best
and fixed 20000-step outputs. No final test access. Do not keep a modification
solely because it beats a degraded final baseline while losing to its best model.

Preflight checks warmup updates are bitwise equal to baseline, boundary weights,
BCE-only objective, delayed-head gradients, and exact resumed next update.
After launch freeze this directory and put analysis helpers elsewhere.
