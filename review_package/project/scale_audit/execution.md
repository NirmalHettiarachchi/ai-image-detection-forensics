# Execution record, 25 December 2026

## Completed locally

* Verified the original pilot archive, locked files and score SHA-256 with followup/check.py. All new study artifacts are under scale_audit. Temporary files and local installations use tmp. The root manuscript and follow-up records are unchanged.
* Used the existing CPython 3.11.0 Windows x64 virtual environment at tmp/f2/env, PyTorch 2.9.0+cpu, torchvision 0.24.0+cpu and two PyTorch threads. No retraining. The cached original parent files, PNG crops, model code and weights supplied the data. The original RAW import path prefers tmp/optional when present.
* Executed logits.py with output scale_audit once to create pairs.csv and runtime.json. The two passes per prediction produced 88 forward calls. Checked all 44 raw outputs against both repeat and historical sigmoid values. No rounded-value inversion.
* Installed Frida 17.2.17 locally under tmp/scale_tools and ran dispatch.py with output scale_audit. Inspected tagged public source and instrumented the existing study DLL without recompiling it. The constructed fixture and 11 full-resolution study files all passed, including both settings. No other computer or binary was used to establish the native claims.
* Executed report.py and verify.py. Built the five-page PDF with MiKTeX pdflatex, BibTeX and two more pdflatex passes. Rendered and visually checked every page, including both tables, the paired figure and all references. No overfull boxes or unresolved references. MiKTeX printed an update reminder.
* Ran the saved-data entry point with --paper. It regenerated the historical figure and table in staging, rebuilt the exploratory table and passed checks. At the default PyMuPDF rasterization, each page of this second build matched the delivered PDF pixel for pixel. The PDF container bytes may differ across builds.

* Ran the cached entry point separately from the saved-data build. Both models gave zero maximum difference on both scales. The second pairs.csv, dispatch.csv, summary.csv, diagnostics.csv and table.tex matched the archived files byte for byte. See cached_check.txt for the comparison log.

## Scope

No new public photograph or model download, clean reinstall, different-machine execution or external publication was performed in this audit. Public source lookup and the local tracer dependency installation were separate from data acquisition. No detection benchmark was reopened. Public and other-machine paths are provided for replication and may encounter changed publisher access, unsupported native tracing or machine-specific numerical differences.
