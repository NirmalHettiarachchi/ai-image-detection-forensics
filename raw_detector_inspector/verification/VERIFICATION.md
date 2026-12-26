# Verification, 26 December 2026

Tested on one computer: Windows 11 (NT 10.0.26300), Intel i5-1135G7, CPython 3.11.0, CPU only. No other platform was tested.

## Passed

| Check | Result |
|---|---|
| Documented install | New virtual environment from `requirements.txt`. `pip check` clean |
| Documented setup | All four assets downloaded from their publishers. SHA-256 matched |
| Real inference against the archived study | 11 of 11 RAW files, 176 exact-equality checks through the running UI server: file, render and crop digests, logits and sigmoid scores for AHD and VNG, and the one-pixel-shift logits. No differences. `research_fixture.json` |
| Study counts | The app's rule applied to the archived scores gives 1 agreement, 3 oppositions and 7 ties. Cutoff 0.5 gives 1/11 and 0/11 crossings |
| UI in Chrome, real models | Both modes, shift, cutoff view, JSON and CSV export, error display, narrow window. Only 127.0.0.1 was contacted. `browser_check.json`, `standard.png`, `raw.png` |
| Fast tests | 18 of 18. They cover the fixture-check verdicts, missing and corrupt weights, damaged, small, empty and 16-bit images, wrong file types, truncated RAW, one detector failing, oversized uploads and foreign host names |
| Bundled fixture check | `python -m rdi check` from a fresh extraction, real models: EXACT, 16 of 16 values |
| Fresh extraction of the ZIP | Fast tests, setup from local copies (`--from-dir`), launch, and archive comparison on one file |

## Not tested

- X-Trans, monochrome and other non-Bayer RAW files. The app refuses them by sensor pattern, but no real sample was tried.
- RAW formats other than NEF and DNG.
- Another computer, operating system, or Python version.

No check was blocked.

The 11-file and browser checks ran before the `check` command was added. Rendering, scoring, server and UI code have not changed since.

The photograph in the two screenshots and in `fixture/` is raw.pixls.us item 2161, which is CC0.
