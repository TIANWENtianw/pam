# IR-SDE S0/S1 paired continuation

Sequential GPU 0 pipeline in the tw virtual environment. Both arms start from formal IR-SDE Seed777 100k. Fresh, matched Lion states and one fixed 5000-update window per arm, four microbatches per step. Train phase00 LQ4 and the one-step mean target are frozen. S1 adds the calibrated bounded Train-only contrast weights. See calibration_frozen.json for coefficients, source groups, norms and the learning-rate anchors.

run_status.json tracks the server-side pipeline. S0_status.json and S1_status.json track optimization. Both fixed final checkpoints are scored on Dev84 once using draw777 and 100 reverse steps. The server process then writes S0S1_FINAL_REPORT.md, final_summary.json and paired CSVs. Intermediate recovery checkpoints are retained separately from final checkpoints. The original experiment is read-only.
