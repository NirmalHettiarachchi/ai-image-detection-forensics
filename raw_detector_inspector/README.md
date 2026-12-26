# RAW Detector Inspector

A local research tool. It shows what two released AI-image detectors, UniversalFakeDetect and CNNDetection, report on a file, and how their scores change when one RAW photograph is developed with two demosaicing algorithms. It accompanies the letter "Same Sensor Data, Different Score."

It does not decide whether a photograph is real. The scores are uncalibrated, and the tool gives no combined verdict.

## Set up

You need 64-bit Windows, CPython 3.11, about 3 GB of disk and about 3 GB of free memory. Run these in PowerShell from this folder.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m rdi setup --accept-terms
```

Setup downloads 1.2 GB of public weights from their publishers and checks each file's SHA-256. Run it without `--accept-terms` first to read the terms. The CNNDetection checkpoint comes from a repository licensed CC BY-NC-SA 4.0, which excludes commercial use. If you already have the files, add `--from-dir FOLDER`. They must be named `clip.pt`, `head.pth`, `model.py` and `cnn.pth`.

## Check the installation

```powershell
.\.venv\Scripts\python.exe -m rdi check
```

This runs both real models on one bundled study photograph and compares each stage with the archived values: file, renders, crops, logits, scores and tie category. It takes under a minute and needs no other files. It ends in one of three ways:

- **EXACT**: everything is identical, as on the study computer.
- **CLOSE**: renders and crops are identical and every logit is within 0.001. Small differences like this can come from a different processor.
- **DIFFERENT**: the output names the first stage that differs.

The photograph is raw.pixls.us item 2161 (Nikon D3000), released under CC0.

## Launch

```powershell
.\.venv\Scripts\python.exe -m rdi serve
```

Your browser opens http://127.0.0.1:8765/. Use `--port` to change the port and Ctrl+C to stop. After setup the app makes no outbound requests, and the server accepts connections from this computer only.

## Two modes

| | JPEG or PNG | Bayer RAW |
|---|---|---|
| Input | 8-bit JPEG or PNG, at least 224 x 224 | Three-colour 2 x 2 Bayer files that LibRaw 0.21.4 can open. Tested with NEF and DNG |
| What happens | The central 224 x 224 pixels are scored | The file is developed with AHD and with VNG. All other settings and the crop stay fixed |
| You see | Logit and sigmoid score per detector | Both crops, RMSE and PSNR, scores, VNG minus AHD changes, and agreement, opposition or tie |
| Optional | Cutoff view | Cutoff view, and the AHD crop moved one pixel right |

Not supported: X-Trans, monochrome, linear or layered sensors, 16-bit PNG, and files over 200 MB. The app explains each refusal.

## Reading the results

- **Logit and sigmoid score.** Higher means the detector leans toward the synthetic class. Neither is a probability that the image is synthetic. Compare changes within one detector, not between the two.
- **Only the centre counts.** The detectors see 224 x 224 pixels, often under 1% of a photograph. Nothing is resized. EXIF orientation and colour profiles are not applied to JPEG and PNG files, which matches the original loaders. The app tells you when this matters.
- **Agreement, opposition or tie.** This is the study's original rule. If either sigmoid score changes by 0.000001 or less, the result is a numerical tie. Scores near 0 or 1 often tie even when the logit moves a lot.
- **Cutoff view.** Off by default. Both upstream repositories use 0.5 to compute benchmark accuracy. Any other value is labelled as your own choice. A crossing is not an error rate.
- **One-pixel shift.** A reference for how sensitive a detector is to a trivial change. It is not equivalent to changing the demosaicing.

## Command line

```powershell
.\.venv\Scripts\python.exe -m rdi analyze photo.jpg --mode standard
.\.venv\Scripts\python.exe -m rdi analyze photo.nef --mode raw --shift --cutoff 0.5 --out result.json
.\.venv\Scripts\python.exe -m rdi analyze photo.nef --mode raw --out result.csv
```

Exports contain the file name and digest, mode, versions, checkpoint digests, crop coordinates, render settings, scores and the rules used. They contain no image data.

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover tests
```

This takes a few seconds and needs no weights. It uses stub detectors and a constructed Bayer file (random values, not a photograph).

`tests/verify_research.py` sends the study's RAW files through a running server and compares every digest and score with the archive. Only the CC0 fixture is included, because some of the others have restrictive terms. Their URLs and digests are in `source_manifest.csv` in the letter package. `tests/browser_check.py` drives the UI in Chrome and needs Playwright.

[verification/VERIFICATION.md](verification/VERIFICATION.md) lists what was tested and what was not.
