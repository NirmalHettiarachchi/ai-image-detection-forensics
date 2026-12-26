# Private review package

**Confidential draft for invited reviewers. Please do not share or post it.** Nothing here has been submitted or published.

Start with `letter.pdf`, then `response_to_reviewer.md`. References to check by hand are in `audit_notes.md`.

| File | Contents |
|---|---|
| `letter.pdf`, `letter.tex`, `author_details.tex`, `letter.bib`, `table.tex`, `settings.pdf`, `shift.pdf`, `samples.pdf` | The letter and its source |
| `scores.csv`, `pairs.csv` | Original archived scores and logits, unchanged |
| `original_protocol.md` | Plan fixed before the original scoring |
| `perturbation_protocol.md`, `perturbation_lock.txt` | Plan for the crop shift and extra algorithms, with digests recorded before scoring |
| `perturbation_inputs.csv`, `perturbation_scores.csv` | Every new crop, pixel difference, logit and score |
| `threshold_crossings.csv`, `perturbation_results.csv`, `summary.json` | Results quoted in the letter |
| `source_manifest.csv` | Photograph URLs, terms and digests. No RAW files are included |
| `crops/` | The four crops shown in Fig. 3. CC0, from raw.pixls.us items 924 and 1341 |
| `perturb.py`, `reference_code/` | Code that made the new scores. It runs from the full project folder |

## Check it

1. `python verify.py` checks the file digests and the numbers in the letter. Python 3.11, no other packages.
2. `python build.py` recomputes the results, redraws the figures and rebuilds the PDF. Needs matplotlib 3.10.3 and MiKTeX or TeX Live with IEEEtran. Work on a copy, since it rewrites files.

## Check the software claim

The letter says RAW Detector Inspector reproduces the archived results. The app is a separate file sent with this package: `raw_detector_inspector.zip`, SHA-256
`14fb5ca8f4b183457a353940e0dde00b51ec171bce29067a57d21fd094ae8435`

On 64-bit Windows with CPython 3.11, extract it and run these in PowerShell from its folder. Setup downloads 1.2 GB of public model weights. Run it without `--accept-terms` first to read their terms.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m rdi setup --accept-terms
.\.venv\Scripts\python.exe -m rdi check
.\.venv\Scripts\python.exe -m rdi serve
```

`check` compares one bundled study photograph with the archived values and ends in EXACT, CLOSE or DIFFERENT. `serve` opens the app at http://127.0.0.1:8765/.

The study ran on one computer. EXACT is expected there. Other processors may give CLOSE, and we would like to know if you see DIFFERENT.
