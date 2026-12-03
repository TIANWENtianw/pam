# Isolated gradient-objective pilot

The previous model/data/metric code remains frozen. This pilot copies the frozen
training loop and adds a single forward-difference L1 objective on reconstructed
intensity. It uses the full 4,050 training patches and unchanged 185-patch primary
development validation cohort, batch four, 20k updates, FP32, D4 resampling,
Adam and the original cosine schedule. Seeds are 12345 and 23456.

The coefficient is chosen before candidate training using 64 training source IDs,
one randomly selected patch per source (seed 20261008). At the initial linear
prediction, its output-gradient norm is calibrated to 10% of the original loss's
norm using the median ratio across 16 batches. No validation scores enter this
calibration. The measured coefficient is saved in calibration.json.

preflight.py checks unchanged baseline updates, deterministic resume, exact
observations, initial linear prediction, and GT/weak-label-independent inference.
Two additional --control-check runs stop at step 2,000 and require model,
optimizer, scheduler and best state to equal the historical controls exactly.
They use the original 20k learning-rate schedule. Successful checks allow reuse
of the historical 20k controls; they are not candidate results.

Candidate launch is conditional on completed error diagnostics supporting an
under-recovered image-detail hypothesis. Automatic weak masks are diagnostic
proxies and are not used in the new training objective. Existing test images
remain outside the dataset API.

Predeclared screening gate (an engineering criterion, not a significance test):
both seeds improve best-checkpoint primary SSIM, the mean gain is at least 0.001,
at least 12 of 18 sources improve in each seed, primary PSNR loses no more than
0.05 dB per seed and missing-pixel MSE increases no more than 1% per seed. The
full 450-patch final SSIM should lose no more than 0.001 per seed. Report all
criteria and fixed-20k scores, and inspect the unchanged fixed visual examples
for false texture. Numerical success alone does not establish anatomical fidelity
or scientific novelty. Failure stops expansion of this exact objective.

Do not change Python files after launching candidates: every local Python file
and frozen imported dependency is hashed into each checkpoint contract.
