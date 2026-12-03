# Completion of the frozen 50k study

`analyze_budget.py` reuses all trained weights and original GPU metric records.
It does not retrain, access test images, or modify the frozen training sources.
All input records and source files used by the analysis are hashed into its manifest.

The original failed `analysis_queue.json` is retained for provenance. New progress,
primary comparisons, paired per-image/per-source deltas, learning curves, CPU detail
diagnostics, and the nine preselected review examples are saved in
`runs/pam_vessel_v1/budget50k_v1/analysis/`.

Run with the original environment, GPU visibility empty, two CPU threads and nice 19:

```
env CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 nice -n 19 /data1/tw/xishu/.venv/bin/python /data1/tw/xishu/PAM_Training/experiments/pam_budget50k_tools_v1/analyze_budget.py
```

CPU convolutions can differ from GPU FP32 kernels. Original GPU scores remain the
primary evidence; CPU diagnostics are secondary. Per-image differences are recorded,
and assertions bound them (SSIM 1e-4, PSNR .005 dB, missing MSE 5e-6). The original
selected batch grouping including its final singleton is preserved.

Engineering criteria are evaluated as declared, with an explicit scope: G1/G2 use
the original selected-validation best checkpoint; G3 uses best selected PSNR/MSE and
fixed-final full450 SSIM. Fixed-final selected comparisons are also retained. Energy
ratios are descriptors rather than anatomical fidelity, and passing or failing the
energy threshold is not a causal proof that all budget effects have been exhausted.
Two seeds are training replicates; the 18 source IDs are not established animal IDs.
There are no p-values or biological independence claims. Visual review is marked
pending until inspected separately.
