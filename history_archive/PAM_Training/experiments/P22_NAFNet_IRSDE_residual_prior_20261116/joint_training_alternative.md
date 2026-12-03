# Joint-training alternative design only

No joint training executed. A moving base changes r0=GT−B0 at every update. A candidate must explicitly choose detach vs joint gradients: detach(r0) and detach(B0 condition) separates base from residual gradients but retains moving-target shift; allowing residual gradients intoB0 requires separately logged base-loss, residual-loss and total gradient norms and pairwise gradient cosine, not only loss ratios. A warm-up/freeze schedule and update order would be part of a future preregistration. No HP/gradient/perceptual/segmentation loss is introduced here.

|aspect|A group cross-fit|B joint training|
|---|---|---|
|compute|five extraB0 fits, OOF generation, separate residual fit|two trainable branches, larger activation/optimizer memory|
|data efficiency|each base sees4/5Train, residual sees allOOF|allTrain used jointly but targets move|
|distribution risk|fold vs final/ensemble base output shift|moving targets and gradient competition|
|implementation|fold ledger/hash/source isolation; frozen base|joint optimizer schedule, detach and branch-gradient accounting|
|response control|signed residuals, frozenalpha1, Raw/DC separate, no gate|same evaluation plus explicit branch-gradient safeguards|

Recommend evaluating A first because source-isolated base errors are auditable. Neither scheme is automatically selected for formal training. P22 smoke has a frozen B0 and one residual objective; it is NOT the proposed joint optimization.
