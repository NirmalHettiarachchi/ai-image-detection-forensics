# Exploratory perturbation protocol

Written before any of the inputs below was scored. The eleven photographs, both detectors, and the AHD and VNG scores were already known, so everything here is exploratory. It does not alter the original locked comparison (1 agreement, 3 oppositions, 7 ties at 1e-6 on the sigmoid scale).

## Fixed

- Photographs: the 11 rows marked `include` in `followup/manifest.csv`. No replacements. Failures are recorded in the output, not dropped.
- Renders: rawpy 0.25.1, LibRaw 0.21.4, the `fixed` settings in `raw_sensitivity.py`. Re-rendered AHD and VNG frames and their centre crops must match the archived SHA-256 values. A mismatch is a failure for that photograph.
- Crop size 224 x 224, checkpoints, normalization, evaluation mode, CPU, batch size 1, two torch threads. No resize.
- The unshifted AHD and VNG logits must equal the archived logits before new results are read.

## Reference perturbation: one-pixel crop shift

- Primary: move the crop window +1 pixel in x (one column to the right, image coordinates after orientation), in the AHD render.
- Boundary handling: none needed. The window is cut from the full-resolution render, so real pixels enter on one side and leave on the other. No padding, wrapping or interpolation. If a window would leave the frame the row is a failure.
- Secondary: the other three unit shifts (-1,0), (0,+1), (0,-1) in AHD, and all four in VNG. Also (+2,0) in AHD, which keeps the 2 x 2 colour-filter phase under the crop window; one-pixel shifts change it.
- The shift is a reference perturbation. It is not assumed equivalent to a demosaicing change: it moves content across the network's sampling grid, whereas demosaicing changes values at fixed positions.

## Secondary comparison: other demosaicing settings

LibRaw's remaining supported Bayer settings in this build, LINEAR 0, PPG 2, DCB 4, DHT 11 and AAHD 12, at the original crop with every other option unchanged. The purpose is to see if AHD versus VNG is unusual among available choices. Native dispatch was traced earlier for AHD and VNG only.

## Metrics

- Pixel difference: RGB RMSE over all 224 x 224 x 3 values in 8-bit code values (range 0-255), and PSNR = 20 log10(255 / RMSE) in dB.
- Score: signed and absolute logit change within a detector. Sigmoid values are retained in the output.
- Per photograph and detector: |dz| for AHD to VNG, |dz| for the primary shift, and the count of photographs where rendering exceeds the shift. Secondary: the same against the largest of the four AHD unit shifts.
- Medians over photographs within a detector. Logits are never pooled or compared in size across detectors.
- Spearman rank correlation between AHD/VNG RMSE and |dz| within each detector, n = 11, descriptive, no p-value.
- Across the seven settings: logit range per photograph and detector.
- Crossings of sigmoid 0.5 (strictly above counts as synthetic-leaning) for AHD to VNG, each shift, and across all seven settings.
- No confidence intervals, tests, error rates or accuracy.
