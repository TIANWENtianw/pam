# Source-group cross-fitting proposal

PLAN ONLY; no OOF models trained, no formal residual targets generated. Split all4296Train patches/157groups into5 balanced group-isolated folds. This is a proposed inner-Train cross-fit, not permission to access other original held-out folds. Entire source_id and identical-GT groups must remain together; existing Train/Validation separation remains frozen.

|planned fold|held-out groups|held-out patches|fit patches|
|---|---|---|---|
|1|29|864|3432|
|2|32|864|3432|
|3|32|864|3432|
|4|32|864|3432|
|5|32|840|3456|

Propose each base fold uses the exact50k successful-update B0 recipe from scratch. Measured current baseline time=153.50min on4GPUs; fivefold rough budget=12.792four-GPU wall hours or51.168GPU-hours, plus4296 total OOF predictions and I/O. This is an estimate, not a benchmark of smaller folds. Raw float32 OOF prediction bytes=1126170624; signed residual targets need another equal-sized set. Per-fold checkpoints do not yet exist; hashes are NOT_GENERATED, never invented. Baseline and smoke peak memory/timing receipts provide observed engineering budgets.

Validation base strategy must be selected before formal training: final all-Train B0 is efficient but differs from4/5-data fold models; averaging5fold predictions changes the residual distribution and cannot be silently mixed with single-fold OOF targets. A held-out calibration of this shift or a matched training/inference ensemble protocol is required. Do not fit a gate or choose alpha on Validation. Recommend A as the cleaner first route, conditional on these decisions and separate authorization; do not automatically execute it.
