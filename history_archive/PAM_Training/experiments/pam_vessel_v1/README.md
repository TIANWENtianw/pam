# Low-brightness PAM vessel restoration prototype

User-authorized dataset scope: GT broad-region threshold 0.35 and coverage < 1%,
using the exact earlier validation grouping. Source splits and image target bytes
remain traceable to the parent protocol. 1125 training and 185 validation patches.

## Data

`prepare.py` creates a selected protocol, linked GT/LQ dataset, full selection
inventory and algorithmic weak vessel labels. Labels come from fixed-parameter
Frangi responses and are training/evaluation proxies, not anatomical annotations.
The final parent test images are never decoded, selected or evaluated here.

## Four matched experiments

- `baseline`: official single-channel compact NAFNet architecture.
- `structure`: baseline plus auxiliary weak-mask BCE and soft-clDice supervision.
- `evidence`: baseline plus observation-gated four-direction feature refinement
  at the two finest decoder levels.
- `joint`: both experimental mechanisms.

All start from the same backbone weights, zero output residual, regenerated D4
x8 observations, Adam 2e-4, cosine schedule to 1e-6, batch 4, FP32, 20000 steps,
seed 12345. All preserve directly observed pixels identically. This is a first
mechanism screen; promising outcomes require another seed and stronger baselines
before claiming a method contribution.

The architecture core is loaded from exact upstream class bodies at the recorded
NAFNet commit, with its license and source hashes retained in `vendor/`.
This compact grayscale configuration is not an official pretrained NAFNet model.
The novel code is an experimental prototype, not an established original method.

## Evaluation

Selected validation is evaluated every 2000 steps. Checkpoint selection uses
selected-validation SSIM, and fixed final-step scores are retained. At 20000,
evaluate the full parent 450-image validation cohort as context and the frozen
training probe. Weak-label metrics are named explicitly and require manual
review; they cannot alone establish anatomical fidelity or true vessel topology.
Do not compare the new selected mean directly with the old full-cohort mean as
if their difference were a method gain.

## Reproducibility

`preflight.py` checks official normalization gradients, equal initial backbone
weights, observation regeneration, inference independence from GT, directional
branch gradients, continuity sanity and exact optimizer/model resume.
`launch.py` starts one job per idle GPU using `/data1/tw/xishu/.venv/bin/python`.

Checkpoint contracts include all local Python/vendor file hashes, parent helper
hashes, dataset and label hashes. Once launched, freeze these files. Put future
analysis scripts in a separate folder. Resume the existing output directory with
`train.py --kind KIND --seed 12345 --steps 20000 --output RUN --resume CHECKPOINT`
and select its GPU through `CUDA_VISIBLE_DEVICES`.

Automatic labels and content eligibility require a separate visual review.
