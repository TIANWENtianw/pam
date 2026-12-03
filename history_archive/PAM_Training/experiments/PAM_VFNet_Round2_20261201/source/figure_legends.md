# Figure definitions and audit notes

The figure series is an experimental report, with larger canvases to preserve readable seven-column case comparisons; it is not claimed to meet a particular journal's final production dimensions. PNG output is 300 dpi as requested. PDF and SVG retain editable text. Raster TIFF was not requested. These explain the three nonblocking source-audit warnings.

G0: original NAFNet-B0 with true full-pixel L1. G1: original model with composite loss. G2: complete PAM-VFNet architecture with true L1. G3: complete architecture and composite loss. A1: mask input, exact observed-site writeback and high-resolution decoder, with composite loss. A2: A1 plus directional decoder blocks. Composite weights are fixed at gradient 0.25, Fourier 0.08, valley 0.15 in both stages.

Figure 1 establishes HQ-only case, 96x96 ROI and normal-profile provenance. Image panels preserve square pixels and a common grayscale [0,1]. HQ denoising with sigma0.7 is used only for quality/peak selection. Displayed HQ profiles sample the original HQ image with bilinear interpolation on the fixed 0.25-pixel coordinate grid. Secondary profiles that fell outside the fixed crop were removed during HQ-only visual QA, before new-model inference.

Figures 2 and 3 show the same preregistered cases, sampling phase (0,0), grayscale [0,1], absolute-error range [0,0.15], crops and profile coordinates for all methods. Images and model-profile predictions use seed12345; the full numerical tables retain both seeds. No local sharpening or display normalization is applied. Orange unfilled circles in Figure3 indicate HQ dark-valley locations with no x8 site in the explicitly defined dark tube (tangential half-width 2px). These annotations describe the frozen showcased profiles, not all vessels in the full validation set.

Figure 4 shows lab field-equal means. For x4/x8, the center is the mean of two independently trained seeds and the bar spans their minimum to maximum, not a confidence interval. x2 has one seed; interpolation is not used. Bilinear interpolation is deterministic and has no training variability.

The appendix retains the original blurry and tissue-dominated cases. Weak or absent geometry support is retained as missing, not replaced by zero. Pixel scale is given in pixels because no physical pixel calibration was supplied. A missing TierA field is documented rather than reclassified to satisfy display counts.

Intentional image overlays (ROI boxes, profile lines, dark-valley markers) are scientific annotations; collision-audit WARNs caused by these overlays must be visually reviewed. Comparable axes have final measured alignment JSON; final PDFs are checked for text collisions and a 5pt glyph floor. The automated checks do not replace case-by-case visual review.
