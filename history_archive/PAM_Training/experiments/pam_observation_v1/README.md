# Explicit observation-conditioning experiment

Decision on 2026-10-07: the user authorized all 4050 training patches, retaining
the same 185 low-brightness validation patches as the primary cohort. Two-seed
full-training NAFNet controls already exist and are reused as baseline.

Question: does explicit measurement information help more than an equal-parameter
image-only conditioning branch? This is a necessary control for further method
development, not a novelty claim.

- Same frozen NAFNet baseline, full-training loader and reconstruction objective.
- A zero-initialized 4-to-32, 3x3 convolution is added to the intro feature.
- `image_control`: four identical interpolated-image channels.
- `observation`: interpolation, zero-filled measured values, measurement mask,
  and the existing deterministic distance-to-measurement confidence map.
- Both add 1184 parameters. Initial backbone and predictions are identical.
- No directional module or auxiliary weak-mask loss. Hard observation replacement
  is identical for all methods. No target or weak label enters inference.
- Each variant uses seeds 12345 and 23456, 20000 steps, batch 4, FP32, the original
  Adam/cosine schedule, MSE + 0.01 SSIM loss, and D4 with fresh sampling.
- Best checkpoint selection and fixed 20k comparisons use the same 185 images.
  The 450-image cohort is reported as context. Final test images remain unused.

Interpretation: compare observation against image_control and the existing
no-branch full-training baseline for both seeds, including per-source results,
PSNR and missing-pixel MSE. Do not attribute a gain over only the no-branch model
to measurement information. Fixed phase-zero sampling does not establish
generalization to other grids, sampling rates or hardware data.

The runner is derived from the frozen native training loop; it changes only the
model constructor, full-training loader/protocol, output metadata, and code
hash contract. Old training files are not modified. Freeze this directory after
launch; analysis helpers belong in pam_vessel_tools_v1.
