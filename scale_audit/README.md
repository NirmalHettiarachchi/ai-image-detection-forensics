# Score scale and native dispatch audit

25 December 2026 · Exploratory follow-up. [Updated paper](manuscript.pdf), [source](manuscript.tex), [paired outputs](pairs.csv), [diagnostics](diagnostics.csv), [summary](summary.csv), [native trace](dispatch.csv).

## What was preserved

The [11-file protocol](../followup/protocol.md), [primary scores](../followup/scores.csv), earlier pilot, original papers and output directories remain unchanged. The score CSV SHA-256 is 3d5df90aa0301b55fc685ac89a904f4f59ea23409287b19189efc6c00133b492. VNG minus AHD is the sign convention throughout. At the original 1e−6 sigmoid tolerance, one pair decreased together, three changed oppositely and seven had at least one change within tolerance. All 11 remain in the denominator. The post hoc exact-sign check gives seven agreements and four oppositions. Neither rule measures detection accuracy.

## Exploratory measurements

The new inference script follows the frozen score.py loop, model loaders, CPU thread count, normalization and identical centre crops. It verifies the lock, original score digest, crop bytes and normalized tensor hashes. It records the direct one-element float32 output z and then the framework sigmoid s, twice per input. There is no inverse transform. Both sigmoid runs matched every archived value exactly. The maximum within-input repeat difference was zero on both scales for both detectors. Every render contrast exceeded its observed repeat difference. This is deterministic repeatability on one CPU configuration.

| Detector | Median signed Δz | Median absolute Δz | Median signed Δs | Median absolute Δs |
|---|---:|---:|---:|---:|
| UFD | −0.005986 | 1.169580 | −0.001330 | 0.034667 |
| CNNDetection | −0.154129 | 0.515608 | −2.462e−13 | 1.957e−7 |

Interpret each row on its own two scales. The magnitudes of logits depend on model training and head scaling. A common sigmoid tolerance has no established shared practical meaning. No decision rule was fit and no synthetic benchmark was reopened.

### Which CNN scores are compressed?

For description after observing the data, we flagged scores within 0.001 of either endpoint. This cutoff illustrates a smooth property of the sigmoid, whose slope is s(1−s). It does not change the primary analysis.

* Both scores were below 0.001 on a0100, a0600, pix804, pix824, pix924, pix1341, pix2161, pix2996 and r00444b95t. No score approached the upper endpoint by this definition. The remaining two RAISE pairs were outside both tails. All 22 CNN scores remained strictly inside (0,1).
* Seven CNN pairs fell within the locked tolerance. All seven were in that lower tail. The other two lower-tail pairs (pix824, pix924) cleared the tolerance. Among the seven, absolute logit change ranged from 0.09274 on pix2996 to 2.56726 on pix1341, covering the smallest and largest CNN logit movements observed. The median was 0.51561 versus 0.84646 for the four above tolerance. These small selected groups do not support a distributional claim.
* On pix1341, CNN logits moved from −21.60424 to −24.17150, yet Δs was only −3.826e−10. On pix804, Δz was −1.1134 with Δs about −2.462e−13. On pix2996, both a relatively small logit change and compression were present. On UFD, the sole within-tolerance pair was pix2161, with Δz about +0.001195 and Δs about +1.043e−7.

### Precision check

The s64 columns evaluate the sigmoid in Python double precision at the recorded float32 logits. For each pair we compared the change of those two outputs to the change of the original float32 outputs, with subtraction in Python double precision. The maximum absolute discrepancy relative to the double-precision change was about 1.032e−6 for CNN and 2.579e−5 for UFD. No direction or tolerance classification changed. Even the closest pairs spanned 860,601 positive float32 representable steps for CNN and 14,334 for UFD. These distances count adjacent representations, not equal physical increments. Final rounding and observed repeat noise do not account for the ties. We did not recompute the neural networks in double precision or bound numerical error in earlier layers.

## Native evidence

* **Source**. [LibRaw 0.21.4 dcraw_process.cpp](https://github.com/LibRaw/LibRaw/blob/0.21.4/src/postprocessing/dcraw_process.cpp#L146-L181) lines 74–77 and 146–180 set quality and select interpolation. The default three-colour Bayer branch reaches VNG at 1 and AHD at 3. Other inputs and callbacks can change dispatch. Source digest is in ../raw_source_hashes.csv.
* **Execution**. With rawpy 0.25.1 on Windows x64, Frida 17.2.17 observed function entry in the local LibRaw worker launched by dispatch.py. We checked the loaded raw_r.dll SHA-256 against the study build (9741ded60922afcf33289d9a533fa4af9790e3df57ee578542bb2d3461fa19fe). This used the existing DLL, with no rebuild. A first attempt selected the venv launcher and failed before recording observations. The script now checks that the reporting worker is the launched process or its child. For each postprocess call it records entries to the two named exports. There was one ahd_interpolate entry and zero vng_interpolate entries per AHD render, and the converse per VNG render. It observes routine entry, not all internal helper calls.
* **Output**. One existing constructed Bayer fixture and all 11 included files gave 24 traced RGB arrays. The fixture has two fresh uninstrumented controls and its AHD control also matched raw_check.json. Each photograph's traced SHA-256 over contiguous RGB bytes matched the corresponding original full-resolution hash in ../followup/manifest.csv. The historical run itself had no tracing. The replay verifies dispatch for these inputs on this DLL and cannot establish it for other builds or mosaics.

## Reproduction

Run commands from the project root with normal Python assertions enabled. Use Windows x64 CPython 3.11 for the native check. The saved-data audit needs only Python. The paper build also needs matplotlib 3.10.3, pdflatex and BibTeX. Each command writes a fresh run directory under tmp and checks the prior results. Rebuilds never write to the original manuscript or score directories.

~~~powershell
python scale_audit/run.py saved
python scale_audit/run.py saved --paper
~~~

For a dedicated environment, use the same dependencies as the earlier clean replay and one extra tracing dependency.

~~~powershell
python -m venv .venv
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install -r followup/clean_requirements.txt frida==17.2.17
& $py -m pip check
~~~

**Cached replay** uses the study files under tmp/f2, the 224-pixel PNG crops, the hashed CNN checkpoint and definitions there, and tmp/clip.pt, tmp/head.pth and tmp/model.py. It validates all original hashes consumed, reruns inference, traces new full renders and checks the report. The images remain local.

~~~powershell
& $py scale_audit/run.py cached --paper
~~~

**Public reacquisition** requires a fresh project copy without the earlier downloads or tmp/f2. Review [source terms](../raw_reproduction.md) first. The command obtains the frozen candidates using the original selection script, checks all parent digests, rerenders crops and fetches public weights. Live publisher changes can prevent replay. The public mode deliberately refuses a populated asset cache.

~~~powershell
& $py scale_audit/run.py public --paper
~~~

**Another machine** uses either asset path plus a run label. Use the same Windows build target and wheel versions, install dependencies locally and choose public for an empty checkout. The option records the operator's declaration, without certifying host independence. Maximum differences on both scales are printed before strict comparison. Retain any divergent run for review. No cross-platform equivalence is assumed.

~~~powershell
& $py scale_audit/run.py public --other-machine --paper
~~~

The report stage checks the historical primary table, archived floats, repeat variation, exact dispatch and all pair hashes. The paper stage regenerates the original figure and source table in staging and checks the primary table bytes. See execution.md for what was actually run.
