BASELINE_REPLAY_PASS B0_777
BASELINE_REPLAY_PASS IR100k_d777
BASELINE_REPLAY_PASS IR100k_d888
FIXED_FUSION_SCORED IR100k_d777_a0p1
FIXED_FUSION_SCORED IR100k_d777_a0p25
FIXED_FUSION_SCORED IR100k_d777_a0p5
FIXED_FUSION_SCORED B0_P
FIXED_FUSION_SCORED IR100k_d777_a0p1_P
FIXED_FUSION_SCORED IR100k_d777_a0p25_P
FIXED_FUSION_SCORED IR100k_d777_a0p5_P
FIXED_FUSION_SCORED IR100k_d777_P
FIXED_FUSION_SCORED IR100k_d888_a0p1
FIXED_FUSION_SCORED IR100k_d888_a0p25
FIXED_FUSION_SCORED IR100k_d888_a0p5
FIXED_FUSION_SCORED IR100k_d888_a0p1_P
FIXED_FUSION_SCORED IR100k_d888_a0p25_P
FIXED_FUSION_SCORED IR100k_d888_a0p5_P
FIXED_FUSION_SCORED IR100k_d888_P
ORACLE_SCORED Pixel 777
ORACLE_SCORED GT_intensity_partition 777
Traceback (most recent call last):
  File "/data1/tw/xishu/PAM_Training/handoff/reports/naf_irsde_fusion_feasibility_20261111/scripts/fusion_grid.py", line 137, in <module>
    if __name__=="__main__":run()
                            ^^^^^
  File "/data1/tw/xishu/PAM_Training/handoff/reports/naf_irsde_fusion_feasibility_20261111/scripts/fusion_grid.py", line 105, in run
    g=gtall[i][slices].astype(np.float64)
      ~~~~~~~~^^^^^^^^
TypeError: slice indices must be integers or None or have an __index__ method
