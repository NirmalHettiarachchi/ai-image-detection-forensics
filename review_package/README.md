# RAW demosaicing and detector scores | review edition

**Share only [manuscript.pdf](manuscript.pdf).** Its matching source is [manuscript.tex](manuscript.tex). Both files are at the package root.

**First, run `python integrity.py` from the extracted `review_package` directory** before installing anything or rebuilding. Then run `python claims.py` to check the saved results. See [REPRODUCE.md](REPRODUCE.md) for the Windows setup and replay commands. Use a working copy for builds because TeX can change PDF metadata.

Public reproduction starts with an **empty asset cache**. Keep the historical verification files under `project/` in place. The two staging commands, including the one with `--references`, copy the original comparison targets. The verifier checks those files before it downloads the RAWs and model weights. A code-only tree will fail this check.

### Other PDFs are archival evidence or figure inputs

| Path | Purpose |
|---|---|
| [project/followup/pilot_archive/manuscript_draft.pdf](project/followup/pilot_archive/manuscript_draft.pdf) | Ten-file development pilot, checked through the historical path mapping in `followup/check.py`. |
| [project/manuscript_draft.pdf](project/manuscript_draft.pdf) | Original locked 11-file comparison, covered by the scale audit checksums. |
| [project/scale_audit/manuscript.pdf](project/scale_audit/manuscript.pdf) | Archived score-scale and native-dispatch audit, the reference for replay. |
| [evidence/manuscript.pdf](evidence/manuscript.pdf) | Public replay of the archived audit. Its page rasters matched the preceding file. |
| [project/raw_scatter.pdf](project/raw_scatter.pdf) | Pilot scatterplot covered by the development checksum list. |
| [project/followup/paired.pdf](project/followup/paired.pdf) | Archived paired plot. The build regenerates it for the historical analysis. |

## Result and verification status

**The locked result reproduced exactly.** On the same 11 photographs and the same two detector configurations, one pair decreased together, three pairs changed in opposite directions, and seven had at least one change within the frozen 1e−6 sigmoid tolerance. No file changed category. The largest absolute difference from archived inference was zero on both the logit and sigmoid scales for both detectors.

[Frozen protocol](project/followup/protocol.md) · [Public-run measurements](evidence/pairs.csv) · [Comparisons](evidence/comparisons.csv)

| Check | Outcome | Evidence |
|---|---|---|
| Cached replay | Passed in the preceding audit on this host | [Original execution record](project/scale_audit/execution.md), [log](project/scale_audit/cached_check.txt) |
| Public reacquisition | Passed from an empty study cache on restart, exit 0 | [Command log](evidence/public.log), [exit](evidence/end.txt), [assets](evidence/assets.csv) |
| Separate machine | Untested, no other Windows host available | [Host](evidence/host.json), [run mode](evidence/run.json) |
| Paper | Archived paper rebuilt and matched at page-raster level. Revised paper rebuilt and all five pages visually reviewed | [Public-run PDF](evidence/manuscript.pdf), [revised build](evidence/review_build.log) |

## Execution and limitations

1. A new 64-bit CPython 3.11.0 virtual environment was installed on the original Intel i5-1135G7 Windows 11 host. The Python platform string uses NT version 10.0.26300. Windows CIM identifies this as Windows 11. pip reused local Python distribution wheels where available. The photo, crop, model and evaluation output directories were empty. No prior downloaded study assets were copied. The complete dependency list and installation log are in evidence. pip check passed.
2. The unchanged public command requires archival verification targets. A [code-only preflight](evidence/code_only_preflight.txt) stopped before networking because followup/check.py requires the pilot PDF and checksummed outputs. The second staging phase supplied the immutable historical comparison files. They occupy separate paths from new outputs. See stage.py. Public mode cannot run from code and manifest files alone without those references.
3. The first launch on 25 December retrieved the correct 15 originals. The session ended during screening after [13 complete pairs](evidence/first_interrupted.csv). No surviving process or recorded data error was found. We kept that partial attempt and restarted the same command on 26 December from a separate empty workspace in the same virtual environment. The successful run used the original URLs, with no substitutions or alternate hosts for the assets.
4. The unchanged public command completed every stage. Logs preserve first-pass TeX reference warnings and the PowerShell label NativeCommandError for the fixture report sent to stderr. The final TeX pass had no unresolved citations or overfull boxes and the command exited 0. Local user directory names in console logs were normalized. The fixture trace includes one AHD and one VNG render in addition to the 22 study renders.
5. compare.py performed 381 equality checks. They cover 15 parent files, 30 RGB arrays, 30 crops, 44 normalized input tensors independently reconstructed with NumPy, six model or code assets, 176 values covering both scales and repeat passes, 72 trace fields and eight aggregate or audit artifacts. These are checks, not independent samples. The 11 retained files comprise two FiveK, six raw.pixls.us and three RAISE files. The four FiveK exclusions stayed excluded.
6. The original public command rebuilds the primary table from saved scores after checking the audit predictions. We separately regenerated [the primary table](evidence/regenerated/followup/table.tex) using the fresh predictions, retaining identifiers from the frozen scores. The table, summary and tolerance counts matched byte for byte. The [category comparison](evidence/categories.csv) and [maximum errors](evidence/metrics.json) show no divergence. The fresh pairs CSV also matched the previous audit byte for byte. The unchanged frozen score CSV SHA-256 is 3d5df90aa0301b55fc685ac89a904f4f59ea23409287b19189efc6c00133b492.
7. claims.py and the original verification programs check the pilot, medians, source omissions, primary and exploratory counts, all 44 predictions and repeats, precision comparison, and all 24 native records. For CNNDetection on pix1341 the logit moved from −21.604244 to −24.171503 while sigmoid changed by −3.825756e−10. This illustrates compression near zero on this model, without changing the locked tie rule. [Claim log](evidence/archived_claims.txt).
8. The public-mode output and archived scale-audit paper rendered identically on all five pages using PyMuPDF default rasterization. The review edition changes the reproduction statement and clarifies scope. The build runs score_figures.py in scratch space to generate the revised paired plot and exploratory saturation panel from verified scores. It also regenerates the tables. It has been visually inspected page by page. The package includes source and verification data, with no RAW files, crops, model binaries or private inputs. Nothing has been published or submitted.

## What remains open

This is a same-host reproducibility check. Availability of the exact publisher files and compatible Windows binaries remains necessary. There is no evidence yet of numerical portability to a second machine. Capture-group independence is unresolved and the study cannot estimate population effects, generator recall, detector accuracy or a deployment false-positive rate. The synthetic-image benchmark stays separate.

Run `python integrity.py` before rebuilding. It verifies the local package contents against SHA256SUMS. The checksum manifest establishes file integrity, without an independent time or authorship guarantee.
