# Milestone report | 25 December 2026

**A change in processing did not consistently move both detectors together.** The locally locked comparison includes 11 RAW files from FiveK (2), raw.pixls.us (6) and RAISE (3). All 15 candidates decoded. Three FiveK files shared the pilot serial and one had an unresolved D70 link. No missing measurements in the retained set. The original ten-file pilot remains separate under pilot_archive and the root raw_* files.

| Frozen result | UFD | CNNDetection |
|---|---:|---:|
| Numerically different scores | 11/11 | 11/11 |
| Absolute change above 0.000001 | 10/11 | 4/11 |
| Median VNG minus AHD | −0.00133026 | −2.46163e−13 |
| Median absolute change | 0.03466654 | 1.95678e−7 |

One shared decrease, zero shared increases, three oppositions and seven tolerance ties. Both settings produced distinct scores in every source. FiveK had two ties. The six raw.pixls.us examples contributed one agreement, one opposition and four ties. RAISE supplied two oppositions and one tie from a shared camera proxy. Omitting raw.pixls.us changes UFD's signed median to +0.034667. Omitting RAISE retains just one opposition. Without the tolerance, seven agreed and four opposed (exploratory). Score magnitudes are detector-specific. There is no general camera or population estimate.

**No separate operating-point benchmark.** The access audit found public synthetic leads but insufficient generation histories and no confirmed disjoint genuine calibration and evaluation frames. No synthetic inference, false-positive rate, attribution or accuracy conclusion. See [evidence](evidence.md) and [access probes](access.csv).

## Audit trail

* [Protocol](protocol.md), [lock](lock.sha256), [timestamp](date.txt), [fixture and checkpoints](verification.json). Local checksums provide integrity, no external preregistration. Do not run freeze.py to reproduce a locked analysis.
* [Manifest](manifest.csv) and [exclusions](exclusions.csv). AHD and VNG fields are SHA-256 over contiguous HWC uint8. Crop digests cover RGB bytes, tensor digests cover normalized float32 NCHW. Each scene description came from paired thumbnail review. Times are local retrieval UTC and camera EXIF, with no verified session clock. See ../raw_reproduction.md for proxy definitions. Source paths and terms are record-specific. Keep downloaded images, crops and notices local.
* [Scores](scores.csv), [summary](summary.csv), [exploratory sensitivity](exploratory.csv), [plot](paired.pdf). The 1e−6 tie rule was locked. Other tolerance rows were computed after seeing results. Neither a decision threshold nor an effect-size criterion was applied.
* Native dispatch remains indirect. The same pinned DLL, enum support, default dispatch source and earlier repeated development fixtures support the comparison of requested settings. This study adds lossless crop checks and independent environment rerendering.

## Rebuild from the project root

Windows x64, CPython 3.11, assertions enabled. Use a fresh working copy without prior tmp/optional or public_pilot/deps folders. Review research-only terms first. Install the clean environment with the standard PyPI wheels. The initial CPU-index-only install encountered a dependency build failure. The standard install succeeded and reported torch 2.9.0+cpu, torchvision 0.24.0+cpu. pip check passed.

~~~powershell
python -m venv .venv
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install -r followup/clean_requirements.txt
& $py -m pip check
& $py followup/analyze.py
& $py followup/figures.py
& $py followup/check.py
pdflatex -halt-on-error manuscript_draft.tex
bibtex manuscript_draft
pdflatex -halt-on-error manuscript_draft.tex
pdflatex -halt-on-error manuscript_draft.tex
~~~

For end-to-end replay with public assets, allow several GB of disk. Keep the project on a filesystem supporting hard links. Stop if a command fails. Do not overwrite the original scores. The replay validates all parent hashes before rerendering. A failed transfer may require retrying intake.py. Publisher changes can prevent replay. Recheck new terms if a source changes.

~~~powershell
& $py followup/intake.py
& $py followup/models.py
& $py -c "import verify_ufd as u; u.load()"
& $py followup/replay.py
& $py followup/check.py --replay
~~~

The original run used intake.py, screen.py, reviewed all thumbnails and metadata, then freeze.py, score.py followup/scores.csv, analyze.py and figures.py. The subsequent isolated venv replay hard-linked the cached inputs, notices, public weights and locked scripts into tmp/f2/isolated. It did not repeat network acquisition, manual review or model training. It repeated the CNN fixture, technical screening of all 15, both renders and crops, and all paired inferences with repeats. Both CSVs have SHA-256 3d5df90aa0301b55fc685ac89a904f4f59ea23409287b19189efc6c00133b492. This was a same-machine software replication. Each rerun should use a fresh isolated directory. The original manuscript files referenced by development.sha256 are resolved under pilot_archive by check.py. The follow-up PDF uses the root manuscript source.
