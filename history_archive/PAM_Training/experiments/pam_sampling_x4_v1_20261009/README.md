# x4 sampling-density diagnostic

Keep all4050 training images and the original185 primary/450 contextual validation images, source IDs, decoded GT, order, D4 augmentation RNG, NAF5897953 parameters, initialization, seeds12345/23456, batch4 FP32, Adam2e-4→1e-6 cosine50k and MSE+0.01(1−SSIM) unchanged.

The only experimental variable is regular-grid phase0 sampling stride8→4 in both axes:32×32→64×64 measurements for256×256 GT, sample fraction1/64→1/16. Confidence follows the same spacing-normalized rule and is unused by the baseline backbone. Every augmented GT is resampled after D4. Hard replacement uses the actual x4 mask.

Data protocols copy the original manifests byte-for-byte; lists and GT hashes remain unchanged. Existing lq/x8 files are verified by the inherited loader but x4 observations/interpolation are generated from the same GT. No x8 folders, source images or historic code are modified. Final test images cannot be loaded by the dataset.

This tests the benefit of more measurement information. It is not a fair equal-input model contest. Report both full-image metrics and common-unobserved-site error using the complement of the x4 mask for both methods. High-frequency energy is not an anatomical correctness measure; highpass error and fixed-sample inspection are needed together.

Two jobs run concurrently on GPU2/3 if free. The coordinator finishes best/fixed50k selected/full450 evaluations, re-evaluates frozen NAF50k x8 weights on the same support, exports the pre-existing6 fixed+3 failure samples and applies predeclared diagnostic targets. It does not start another training method.

Freeze this directory's Python sources after protocol/preflight acceptance. Later plotting and analysis repairs belong outside it. Source and data hashes are checked at training start, postprocessing and analysis. No automatic recurring monitor is created.
