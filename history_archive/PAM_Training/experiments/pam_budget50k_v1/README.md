# Budget-matched 50k study

Question: **was the 20,000-update budget the binding constraint?** The 20k screening
budget was chosen to save compute, and no run in this project has ever exceeded it under
the current data protocol. This study changes exactly one thing and measures what happens.

## What is held fixed (by import, not by copy)

The runner imports the frozen modules instead of duplicating them, so they cannot drift:

| element | source |
|---|---|
| training cohort, 4,050 patches | `runs/pam_vessel_v1/fulltrain_control_protocol/protocol_v1.json` |
| development validation, 185 patches | same protocol, unchanged names and order |
| full context, 450 patches | the frozen parent protocol |
| D4 augmentation, x8 phase-zero observation regeneration | `pam_vessel_tools_v1/fulltrain_control.py` |
| NAF architecture and initialization | `pam_vessel_v1/model.py` (`VesselModel('baseline')`) |
| EDSR architecture and initialization | `pam_sr_v1/sr_model.py` (official EDSR) |
| loss, hard replacement, metrics, checkpoint selection | `pam_vessel_v1/common.py`, `pam_objective_v1/core.py` |

**The dataset is byte-identical to the 20k baseline.** That matters because the only
historical long run (700k updates, `runs/pam_ssspam_duke_x8_700k_ddp`) used the older
`data/duke_ssspam_map_v1` corpus, not the cleaned `data/pam_lowbright_v1` corpus the main
line uses now. Its learning curve therefore cannot be transferred to the current data, and
this study does not rely on it.

## What changes

* cosine learning-rate horizon: 20,000 -> 50,000 updates
* number of optimizer updates: 20,000 -> 50,000

Everything else, including the first-step learning rate (2e-4) and `eta_min` (1e-6), is
unchanged.

## Tasks

| GPU | variant | seed | comparator (frozen 20k) |
|---|---|---|---|
| 0 | naf | 12345 | `fulltrain_control_s12345` |
| 1 | naf | 23456 | `fulltrain_control_s23456` |
| 2 | edsr | 12345 | `sr_v1/edsr_s12345` |
| 3 | edsr | 23456 | `sr_v1/edsr_s23456` |

## Gates, frozen before launch

* **G1 budget effect (NAF)**: per seed, 50k best selected SSIM minus 20k best selected SSIM
  >= +0.001. Both seeds and the mean are reported.
* **G2 detail recovery**: at the best checkpoint the frozen gradient-energy ratio (mean
  prediction gradient energy / mean GT gradient energy over the 185 patches) rises by
  >= +0.01 absolute over the 20k value of 0.3386. If it does not, the residual smoothing is
  **not** a training-budget artefact.
* **G3 no harm**: missing-pixel MSE increases by <= 1% relative, PSNR loses <= 0.05 dB, and
  the 450-patch full SSIM loses <= 0.001, per seed.
* **G4 ranking**: report whether the EDSR-vs-NAF ordering at 50k agrees with the 20k ordering.

These are engineering criteria, not significance tests. A pass on G1 alone does not
establish detail fidelity.

## Runner equivalence is verified, not assumed

`equivalence.py` runs each variant/seed for 2,000 updates under the **original 20,000-step
cosine horizon** and requires model, optimizer, scheduler and best-selection state to equal
the historical `step_002000.pt` exactly. Only then may the 50k jobs start. This isolates the
horizon and the update count as the sole differences.

## Scope limits

* No canonical six-phase grid evaluation here; it is outside the budget question.
* No learning-rate sweep: exactly one longer horizon is tested.
* No test images are decoded or evaluated (`test_access=false` throughout).

## Files

* `budget_adapter.py` - frozen imports, destination paths, architecture records, hashes.
* `train_budget50k.py` - the training loop; identical to the frozen loop except the horizon.
* `declare.py` - writes `runs/pam_vessel_v1/budget50k_v1/protocol.json` with code hashes.
* `preflight.py` - real GPU updates, deterministic resume, exact observations, no-GT-in-inference.
* `equivalence.py` - the 2000-step runner-equivalence gate.
* `launch.py` - launches the four tasks behind all of the above gates.
