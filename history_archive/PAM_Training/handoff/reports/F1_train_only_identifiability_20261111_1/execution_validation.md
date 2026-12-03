# Execution validation

Initial execution in the unsuffixed report directory stopped at a decoded-GT hash assertion: the audit implementation initially omitted the shape/dtype prefix used by the historical generator. After reading generate_frozen_gt_stride4.py, this implementation error was corrected. A fresh _1 directory was created and the complete audit passed; original inputs and the failed attempt were preserved. This was not an input-data mismatch.

Independent verification checked byte sizes and SHA-256 of all 14 artifacts in delivery_manifest.json, 6768 unique Train IDs, 20304 input-file receipts, no frozen-input hash mismatches, and the actual IR100k checkpoint SHA against the historical completion receipt. No model, training or GPU job was invoked. Historical identity metadata was used only to check ID/role coverage; no Dev pixel payload was decoded or used for feature selection. This validation file supplements delivery_manifest.json.
