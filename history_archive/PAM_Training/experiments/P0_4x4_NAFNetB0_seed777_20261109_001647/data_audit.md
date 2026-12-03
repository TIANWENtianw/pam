# P0 4×4 data audit

**PASS** · 6852/6852 pairs passed.

S4 simulated 4×4 from the frozen E3 GT at phase (0,0), with nearest-neighbor expansion.
Decoded GT, O4, O8, both expanded LQs, file hashes, split identities and the 4×4/8×8 nesting were checked for every patch.

Train 6768, Dev84 84. Orphan files 0. Overlap counts are in split_overlap.csv.

Observed 4×4 / 8×8 / added positions per patch are 4096 / 1024 / 3072.
Counts and original intensity extrema are in sampling_audit.json.
Raw uint8 values are converted to float32 / 255 by the unchanged training normalization.

All 28,065,792 O4 samples match their GT values exactly. Maximum and mean absolute error are both 0 raw uint8 units. The per-patch dimensions and error supplement joins to pair_audit.csv by split and patch_id.
