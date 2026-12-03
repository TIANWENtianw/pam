# Random sampling-phase training: matched two-seed control

The fixed-grid observation-input models completed training. Best-checkpoint SSIM
increased only 0.000326 over the no-branch full-training baseline on average.
Six-grid-position development evaluation showed strong shifted-grid degradation,
including for explicit observation inputs, while interpolation SSIM stayed near
0.652 across positions. This motivates a sampling-position training control.

Train all 4050 patches with the same D4 spatial augmentation; then independently
draw each patch's observation origin uniformly from the 64 positions in an 8x8
cell. The stride stays eight on both axes and each 256x256 patch has 1024 measured
pixels. All input channels are regenerated from those measured values and their
locations. Targets remain unchanged. Sampling is simulated from dense MAP images.

Two variants are unchanged from pam_observation_v1: image_control and observation.
Each has 5899137 parameters and uses seeds 12345 and 23456, batch4, FP32, 20000
steps, the original Adam/cosine schedule and MSE+0.01 SSIM objective. The spatial
augmentation RNG matches the old runs; phase RNG has a separate deterministic
stream. Thus the paired variant runs see identical samples and phases.

Select best checkpoints using the original phase-zero 185-patch validation set
every 2000 steps. Also report fixed-20k results. After training, automatically
evaluate both checkpoints at (0,0),(1,1),(0,4),(4,0),(4,4),(7,7), on those same
185 development patches. Original 450-patch validation remains contextual.
Final test images are not read. Shifted-grid results are development diagnostics,
not independent test evidence or proof about irregular grids/other sample rates.

Compare random-phase and fixed-phase training for both variants; compare
observation against equal-parameter image_control within each training scheme.
Do not attribute gains shared by both architectures to the observation branch.
Neither this common augmentation nor the simple conditioning branch is currently
an established thesis novelty. Freeze this code directory after launch.
