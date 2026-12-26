# Response to the reviewer feedback

**1. Do any scores cross a decision threshold?** Yes, one. At sigmoid 0.5 (strictly above), UniversalFakeDetect crossed on 1 of 11 photographs between AHD and VNG and CNNDetection on 0 of 11. On a0600 the score fell from 0.5299386 to 0.2093945. Both source repositories use 0.5 to compute benchmark accuracy, but it is not calibrated for these photographs, so we call our use illustrative. See `threshold_crossings.csv`.

**2. Are the changes large?** We added two reference points.

- *Pixels.* AHD and VNG crops differ by a median RMSE of 1.60 on the 0-255 scale (PSNR 44.1 dB).
- *A one-pixel crop shift, planned in writing before scoring.* It changed pixels more on all 11 photographs (median RMSE 4.36). AHD to VNG still moved the logit further on 6 of 11 photographs for each detector.

| Median absolute logit change | AHD to VNG | One-pixel shift |
|---|---:|---:|
| UniversalFakeDetect | 1.17 | 0.66 |
| CNNDetection | 0.52 | 0.80 |

The result cuts both ways. The demosaicing effect is about the size of a trivial shift, and the shift itself moved two UniversalFakeDetect scores across 0.5. The letter says so. All pairs were eligible and none failed. See `perturbation_results.csv`.

**3. Is AHD against VNG a special case?** We added the five other Bayer algorithms in the same LibRaw build. Across all seven, UniversalFakeDetect fell on both sides of 0.5 for 5 of 11 photographs and CNNDetection for none. This was not requested and is labelled exploratory.

**4. Does the letter lead with the main finding?** It has been rewritten around the controlled comparison, logit changes and cutoff crossing, with a new title. The original count (1 agreement, 3 oppositions, 7 ties) is unchanged and visible in the results and in Table I. The text explains that all seven ties come from CNNDetection scores near zero. Internal phrases such as "local freeze" are gone.

**5. References.** Checked and corrected. Wu et al. is cited in one version throughout, the CVF open-access PDF, with its page range and direct link. See `audit_notes.md`.

**6. Can the software claim be checked?** The app is a separate file, `raw_detector_inspector.zip`. One command, `python -m rdi check`, runs both real models on a bundled CC0 study photograph and compares every stage with the archived values. Setup and launch commands are in `README.md`.

## What the revision establishes

For these 11 photographs and two detector configurations, changing only the demosaicing algorithm moves both logits, by amounts similar to a one-pixel crop shift, and can change the side of 0.5 for UniversalFakeDetect.

## What still needs independent data

- How often crossings happen in general. This needs photographs from many documented cameras and photographers.
- False-positive rates and accuracy. These need calibrated cutoffs and held-out real and synthetic images.
- Whether the numbers hold on another computer. All runs used one Windows machine.
