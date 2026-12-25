# Same exposure, different flags | first milestone

Read novelty_assessment.md and protocol.md first. This directory contains a targeted evidence review, draft design and tested utilities. It has no eligible camera files, generated examples, fitted thresholds, external registration or final results. The smoke outputs are deliberately outside pilot/. Do not present them as study findings.

## Rebuild on Windows

Tested with Python 3.11.0 on Windows CPU. Use a new copy of the project including the original paper directory, its sources.csv, supplemental PDFs and coding files. Omit tmp/ when copying. Direct dependencies are pinned. Transitive wheel hashes and a fresh-machine replication remain to do before lock.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install torch==2.9.0 torchvision==0.24.0 --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe review.py
.\.venv\Scripts\python.exe pilot.py
.\.venv\Scripts\python.exe raw_smoke.py
.\.venv\Scripts\python.exe reference_check.py
.\.venv\Scripts\python.exe verify_ufd.py
```

Use normal Python with assertions enabled. Last two scripts fetch public files on a cache miss and verify SHA-256 before use. verify_ufd.py runs the pinned upstream model definition. The CLIP archive is 932,768,134 bytes. The local run used rawpy and tifffile installed under tmp/optional, which raw_smoke.py prefers if present. Runtimes vary. The 28 supplied PDF paths in literature_matrix.csv are relative to AI_Image_Detection_Research_Papers_2021-2026, the three supplemental paths to project root. If restoring those three, download versions 2509.21864v2, 2601.22778v2 and 2604.10102v2 from arXiv as supplemental/ID.pdf without the version suffix and compare hashes to the original matrix before rebuilding. Keep the PDFs private to this work unless redistribution is cleared.

## Evidence and tests

- review.py validates ordered title matches, page counts and uniqueness before merging studies.txt and evidence.psv into literature_matrix.csv and references.bib. The coding is manual. A changed hash warrants page review. No OCR-based inference from blank cells.
- reference_check.py uses [FutureBench v6.3.3](https://github.com/graydove/FutureBench/tree/733586befd5499c9f7f3aa9d195832b4056b0110/paper/v6.3.3) confusion counts. P20 p4 specifies DINOv3 for ForensicConcept. Removing the extra CLIP variant reproduces p7 means for genuine recall (86.92% in each view) and reconstruction recall (48.06% PNG, 28.38% JPEG). Table 15 endpoint years also match. See reference_check.json for both rosters. This checks arithmetic on released aggregates without rerunning their detectors or counting repeated real denominators as independent.
- verify_ufd.py checks [upstream preprocessing](https://github.com/WisconsinAIVision/UniversalFakeDetect/blob/030495aea3300a8b54c0ec37ec7fe1dd7e63c619/validate.py) against an independent crop/normalization and compares the released head against a dot product using the same backbone. See verification.json. Both CPU passes on one noise array together took about 2.46 seconds on the initial run, excluding setup. No reference accuracy or external golden prediction verified.
- raw_check.json records LibRaw version and repeatability on generated Bayer values. Real-device WB, framing, HEIC, orientation and single-shutter lineage remain unverified. smoke.json contains injected leakage checks, two control scores, hand-checkable paired counts, a toy cluster interval and design scenarios. Neither noise nor mock DNG is an example of the target classes.
- pilot.py creates missing CSV headers without replacing records. Import its functions for pilot-only use. It does not admit files, call generation services, provide a blinding boundary, validate licenses or run the final study. Before real scoring add validated ingestion, color profile checks, provenance tools, sealing and negative tests. No final evaluation command is enabled.

## Acquisition and cost log

Use pilot/manifest.csv for every original and derivative, requests.csv for every attempt, pairs.csv for adjudication, scores.csv for long-form scores and failures, provenance.csv for independent evidence and deviations.csv for changes. Use opaque stable IDs, ISO 8601 UTC times, UTF-8, JSON settings, lowercase SHA-256, explicit unknown or NA. Labels are camera, fully_generated, generative_edit, reconstruction, uncertain. Views are mosaic, developed, native, generated and derived. Splits are development, pilot_calibration, pilot_pairs, pilot_sealed, calibration, final and replication. A sealed family is an access restriction on a whole matched prompt block or a restricted output within that block. It must never move prompt siblings into a new analysis split.

For each web lead record Google Images query, source URL and discovery date, then follow to the original publisher. Retain dated evidence of authorship, original capture or output and terms, plus permitted research use and redistribution independently. Search thumbnails, file metadata and appearance cannot authenticate a source. Quarantine missing evidence, uncertain edits, personal identifiers and ambiguous licenses. No private-file access, paid requests, external image submission or public release is authorized here. Maintain contact details and unredacted metadata separately. Strip sensitive fields from release copies and document any unavailable files. Retain rights-cleared output bytes where possible since a prompt and model name cannot guarantee regeneration.

Compute SHA-256 and 64-bit difference hash for decoded derivatives. Flag Hamming distance ≤6 across splits for blind review. Check the raw bytes separately. Group exact duplicates and confirmed near duplicates transitively with all parents, scenes, sessions, photographers and uploaders. Collapse repeated scenes before splitting. pilot.leakage is a small-sample quadratic screen, with no guarantee for crops or resizes. Before lock add crop-robust retrieval and human review, reconcile unresolved links or quarantine them.

Record elapsed minutes including failed capture attempts, storage across originals/derivatives, request charges, billed retries, warm and cold inference times. Estimate hours as total minutes per valid pair × required pairs / 60. Estimate model cost as billed cost per accepted output by family × remaining targets, preserving currency and quoting uncertainty from refusals. Forecast bytes and compute from per-unit totals, stratified by device and family. No defensible empirical budgets until real intake. No generation spend incurred.

## Approval gates

A camera operator must supply or explicitly authorize a small consented RAW+JPEG cohort with logs. Review source terms and exact current endpoint pricing before proposing a spending cap. No credential sharing in chat. External timestamping, submissions, messages to authors and data releases require approval. No public originality claim before the additional search and second evidence pass.
