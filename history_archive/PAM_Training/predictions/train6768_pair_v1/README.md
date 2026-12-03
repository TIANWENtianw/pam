# Train6768 paired prediction assets

Frozen B0 Seed777 12k + IR Seed777 100k, one draw777, GPU0 only. Original manifest order and LQ4 bytes preserved. Raw float32 arrays are saved per sample in b0_seed777_12k and ir_seed777_100k with adjacent immutable JSON receipts. No GT/Dev/test payloads are read. Outputs are in-sample, not OOF or generalization evidence.

status.json is authoritative for progress/completion. Each model emits progress and start/complete receipts; run.log records stages and resource checks. Successful completion automatically validates all 6768 pairs and writes paired_prediction_manifest.csv, prediction_summary.json, integrity_report.md and delivery_manifest.json.

Resume: run this same immutable controller with the same environment. Input/config/code and existing per-ID output/receipt hashes are checked before reuse. No prediction is silently overwritten. Orphan/mismatched files cause a stop. The deployment has no Git metadata; code SHA-256 receipts provide the version identity.
