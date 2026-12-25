# Local reviewer instructions

Use the package root as the working directory. Keep a clean copy of this folder for hash verification. All research is local. No credentials, user photographs or paid access are needed. Do not redistribute downloaded images or checkpoints with the review ZIP.

## Contents and provenance

* manuscript.pdf and manuscript.tex are the review revision. project/scale_audit contains the unchanged preceding paper, audit scripts and saved results. project/followup contains the frozen 11-file protocol, manifest, exclusions, preprocessing, model URLs and score files. project/followup/pilot_archive contains the older ten-file manuscript. development.sha256 references the pilot versions of the manuscript paths, resolved by followup/check.py.
* See project/raw_reproduction.md and project/followup/evidence.md for rights and capture evidence. The acquisition authority is each original publisher. The exact 15 URLs, licence mapping, original hashes and acceptance decisions are in project/followup/manifest.csv. The two FiveK lists and two licences are fetched from https://data.csail.mit.edu/graphics/fivek/legal/ before DNG intake. Preserve the notices with local downloads. FiveK permits own noncommercial research under the respective licence terms. The raw.pixls.us registry at https://raw.pixls.us/json/getrepository.php?set=all provides six CC0 selections with checksums. The RAISE examples come from https://loki.disi.unitn.it/RAISE/guide.html under noncommercial research and education conditions, with dataset citation. RAISE redistribution is unresolved.
* Model sources and hashes are in project/followup/verification.json. The CNN checkpoint is the authors' 0.5 blur/JPEG ResNet-50 release. UFD uses the OpenAI CLIP ViT-L/14 archive and the pinned public UniversalFakeDetect head and model definition. These are research inputs, outside the redistribution package. Review upstream terms before retrieval.
* evidence contains the environment, stage records, comparisons and output logs. The checksum lists establish file integrity. They do not independently timestamp the study.

## Environment

Use 64-bit Windows with CPython 3.11.0, a short local extraction path, several GB free and MiKTeX with pdflatex and BibTeX. The exact dependency list is evidence/installed.txt. The command below installs the same frozen requirements plus the native tracer. Use normal Python with assertions enabled. Stop if any command fails and retain the complete logs. Use a different directory name for each new acquisition.

~~~powershell
python -m venv ..\review-env
$env:Path = (Resolve-Path ..\review-env\Scripts).Path + ';' + $env:Path
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONNOUSERSITE='1'
python -m pip install -r project/followup/clean_requirements.txt frida==17.2.17
python -m pip check
python claims.py
python build.py
~~~

build.py rebuilds the revised PDF in the package root using the archived numbers, regenerating tables and the paired plot inside a disposable workspace. A new PDF can differ at byte level due to TeX metadata. Compare rendered pages and tables. Building does not establish reacquisition.

## Public replay

The frozen program starts with an archive comparison. A code-only tree fails in followup/check.py on the archived pilot PDF before network access. stage.py creates that initial tree and then populates the comparison inputs in a separate phase. These are historical verification targets. The study cache remains empty. The unchanged run.py refuses a populated acquisition cache.

~~~powershell
python stage.py ..\replay
python stage.py ..\replay --references
Push-Location ..\replay
python scale_audit/run.py public --paper
Pop-Location
~~~

The run prints a directory of the form tmp\scale_RANDOM. For a successful public run, invoke the independent comparison from the package root, with the actual directory in place of the example.

~~~powershell
python compare.py ..\replay ..\replay\tmp\scale_RANDOM ..\comparison
~~~

This command checks raw bytes, model file digests, full RGB hashes, independently decoded crop hashes, paired outputs, categories and native traces. It reconstructs the locked table from the new scores. In contrast, the original paper command regenerates the primary table from archived scores after checking audit equality. The original logit routine verifies the normalized input tensor hashes before inference. Keep any mismatching file and its new digest for diagnosis. Do not replace a failed or changed asset with a similar example.

## Cached or second host

A successfully populated replay tree supports python scale_audit/run.py cached --paper from its root. This reads previously acquired assets and does not test source availability. Use python scale_audit/run.py saved --paper for the historical manuscript without downloads or inference. Use the --other-machine option only on a genuinely distinct computer following the same Windows setup. The option labels the run and provides no independent evidence of host identity. Record the CPU, OS, wheel versions, DLL SHA-256, asset source and actual run command separately. The tracer attaches only to the script's own local worker and checks the loaded DLL against its frozen digest.
