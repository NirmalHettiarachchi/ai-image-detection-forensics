# Public RAW development audit, 25 December 2026

This is a descriptive development run. Read protocol_updated_draft.md for the decision before scoring. The original protocol and earlier observations remain separate. No RAW file or thumbnail is distributed here.

## Source and grouping audit

* FiveK. Compare the official catalogue DNG links to legal/filesAdobe.txt and legal/filesAdobeMIT.txt. All 5,000 stems occurred once in the union, with 2,690 Adobe and 2,310 joint entries. The parts directory returned 403. Six individual DNGs succeeded including a retry of a0002 after a truncated transfer. Each mapping and list line is in raw_downloads.csv. See both licence texts, opening paragraph and conditions 1–3. Download or use constitutes acceptance. Own research only, no commercial advantage or compensation, preserve notices and licence, no unauthorized endorsement. Redistribution is conditional. The intake script places licences alongside the DNGs. No retouch exports entered. The [original paper](https://people.csail.mit.edu/sparis/publi/2011/cvpr_auto/Bychkovsky_11_Learning_Photo_Adjustment.pdf), p. 1, and [catalogue](https://data.csail.mit.edu/graphics/fivek/) distinguish original inputs from retouches. We cannot establish the complete processing history before catalogue distribution.
* raw.pixls.us. Individual IDs 1282, 2060 and 2104 had CC0 links and matched registry SHA-256. These are convenience decoder examples with weaker capture evidence. No verified operator assignment. See raw_source_hashes.csv for the original registry fingerprint. Its live contents may change.
* [RAISE](https://loki.disi.unitn.it/RAISE/) describes 8,156 files, four photographers, three cameras. The [guide](https://loki.disi.unitn.it/RAISE/guide.html) Q2 table and Q3 filename identify the single example. We used HTTPS on the official host in place of the example IP. The D90, f/5 and 1/640 s match the example. Local SHA-256 provides fixity, no publisher digest found. Q2 describes compressed RAW, so we make no general uncompressed claim. [Terms](https://loki.disi.unitn.it/RAISE/download.html) specify noncommercial research and education with publication attribution. Redistribution unresolved. The approximately 5 GB link on the homepage concerns flat fields. We used no subset archives or forms. Dataset citation follows the publisher's requested reference. The full conference text was not independently retrieved.
* [Darmstadt Noise Dataset](https://noise.visinf.tu-darmstadt.de/) describes RAW and sRGB denoising pairs. No verified operator or session mapping or demonstrated direct compatibility with this LibRaw contrast. No bulk intake.

Read raw_feasibility_manifest.csv from left to right for original bytes, evidence, licence, grouping, EXIF, decoder checks, render hashes, visual observations and decision. All timestamps are retrieval times in UTC or unverified camera DateTimeOriginal values. Each source file is the parent of both RGB buffers and both detector inputs. Hashes cover contiguous uint8 HWC bytes for renders and normalized float32 NCHW bytes for inputs. Dimensions are height, width, channels. The 150 by 100 review thumbnails are stretched for common display and never scored.

Physical devices and contributors remain unknown. raw_links.py normalizes case and whitespace and truncates SHA-256 to 16 hex characters for TIFF 50735, Nikon MakerNote SerialNumber, TIFF Artist and XMP dc:creator. Tokens can be linkable and are not anonymization. Generic EXIF fields may be empty where these more specific tags exist. Seven records have usable serial proxies, with six distinct tokens. The two identical serial tokens link a0006 and a0007. The D70 model overlap between a0001 and pix2060 also stays unresolved. Two artist tokens agree with corresponding creator tags but do not verify the shutter operator. Timestamps cannot certify different sessions. A scene phrase is a visual observation, never a verified scene key. No normalized dHash Hamming distance at most six was found against 55 prior keys or within the ten. Cropping, orientation and recolouring can defeat this screen. All unresolved links remain in one exclusion set including prior development. It supplies zero independent blocks.

## Replay

Use a clean project copy, CPython 3.11 on Windows x64 and normal assertions. For the numerical report alone install matplotlib 3.10.3 and run python raw_report.py from the project root. Use the following for a full replay after reviewing source terms. Public model weights and images are downloaded locally. Allow for download retries. No outbound image transfer occurs.

~~~powershell
python -m venv .venv
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install torch==2.9.0 torchvision==0.24.0 --index-url https://download.pytorch.org/whl/cpu
& $py -m pip install -r requirements.txt ExifRead==3.5.1 requests==2.32.5 beautifulsoup4==4.13.4 matplotlib==3.10.3
Copy-Item raw_paired_scores.csv expected.csv
& $py raw_intake.py
& $py raw_links.py
& $py raw_sensitivity.py inspect
& $py raw_adjudicate.py
& $py raw_sensitivity.py score
Compare-Object (Get-Content expected.csv) (Get-Content raw_paired_scores.csv)
& $py raw_report.py
pdflatex -halt-on-error manuscript_draft.tex
bibtex manuscript_draft
pdflatex -halt-on-error manuscript_draft.tex
pdflatex -halt-on-error manuscript_draft.tex
~~~

Stop on errors or hash differences. raw_prior_keys.csv allows screening without access to old originals. raw_review_keys.csv ties the manual decisions to these exact pixels. On systems with different kernels even small numerical differences require review. Computations used local dependencies in tmp/optional and public_pilot/deps, as recorded in raw_runtime.json and the version pins above. The replay commands describe a clean environment. This run used the existing environment.

The LibRaw source URL and digest are in raw_source_hashes.csv. Lines 74–77 and 146–180 of dcraw_process.cpp show the quality override, callbacks, multi-colour and X-Trans special cases, and fallback to AHD. We accepted only three-colour Bayer, selected supported enum values 3 and 1 and installed no interpolation callback. Python warnings are recorded. The wrapper exposes no native warning-bit trace here. Distinct repeated outputs argue against both settings collapsing to one path but do not independently verify the internals of the compiled binary.

raw_summary.csv reports signed file-level differences plus the median of their absolute values. Source removals and dropping either shared-serial member are exploratory diagnostics only. The run provides no population estimate, operating point or recall. The score-stage metadata records local binary hashes and upstream model assets. It is an audit record generated after development, never a preregistration.
