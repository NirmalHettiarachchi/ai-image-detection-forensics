"""Compose the dated feasibility note from audited public controls."""
from audit import *
def build():
 s=read(D/'summary.json')
 inv={r['source']:r for r in table('source_inventory.csv')}
 orig=table('intake_manifest.csv')
 alerts=table('duplicate_review.csv')
 counts=s['native'];n=counts['score']['n']
 f=s['FloreView']['score']['n'];v=s['VISION']['score']['n']
 fr=s['fl_remaining_optimistic_ceiling'];vr=s['vl_remaining_optimistic_ceiling']
 q=s['pair_proxies'];p=s['repeat_abs_score_difference']
 t=int(inv['FloreView']['individual_files_attempted']);w=int(inv['VISION']['individual_files_attempted'])
 def row(k):
  r=s[k]
  return f"|{k}|{r['score']['n']}|{r['bytes']['median']/1e6:.2f}|{r['decode_s']['median']:.3f}|{r['inference_s']['median']:.3f}|{r['score']['minimum']:.6g} – {r['score']['maximum']:.6g}|"
 assert all(r['same_candidate']=='True' for r in alerts)
 assert n==v+f and len(pairrows:=[r for r in table('pair_adjudication.csv') if r['downloaded']=='both'])==5
 assert counts['color']=={'sRGB':n}
 assert all(r['decision']=='exclude' for r in pairrows)
 text=f"""# Public camera pilot | 25 December 2026

**Begin with a documented camera check.** Zero public pairs passed the same-exposure rule. The real-file decoder and detector paths worked separately. An end-to-end paired estimate remains unvalidated. The public controls contribute zero formal calibration observations, leaving **1,999** to obtain.

## Intake funnel

|Source|Identified|Attempted|Downloaded|Admitted to stated check|Excluded or unavailable|
|---|---:|---:|---:|---:|---|
|PentaxForums outdoor combinations|21|5|5 complete|0 paired|5 lack explicit shutter evidence, 16 screened at listing only|
|FloreView natural JPEGs|4,486|{t}|{f}|{f} intake|{t-f} unavailable|
|VISION native JPEGs|7,565|{w}|{v}|{v} intake|{w-v} unavailable|
|raw.pixls.us selected controls|3|3|3|3 decoder|0|

The JPEG intake count excludes JPEGs attached to Pentax candidates. **{n} of {t+w} distinct JPEG requests** produced retained technical controls. Attempts in this table count unique file URLs after retries. The Florence host rate-limited transfers. See [download log](public_pilot/download_log.csv) for response history including recovered retries. No social copies, edits, previews or software-developed JPEGs entered scoring. All {len(orig)} retained originals are hash-distinct and total {s['bytes_originals']/1e6:.2f} decimal MB. The [file register](public_pilot/intake_manifest.csv) links each to original bytes, source, license evidence, technical metadata and derivative hashes. All belong to a permanent public feasibility partition.

### Why no pair passed

The [PentaxForums gallery](https://www.pentaxforums.com/reviews/pentax-645z-review/sample-photos.html) labels the originals separately from developed JPEGs. The first five linked combinations in its reviewsamples directory are plausible matches. All five Bayer DNGs decoded, and corresponding landmarks and gross framing agreed by thumbnail inspection. Standard EXIF matched on model, software, time to the second, ISO, shutter speed, aperture, exposure mode and bias, focal length, auto white balance and orientation. IMGP1838 required portrait rotation. The other four were horizontal. Developed long and short dimensions were 8,268 × 6,200 versus 8,256 × 6,192 for JPEG, leaving a small framing difference. JPEGs carried EXIF sRGB with no embedded ICC. The RAW render used camera white balance and the project's sRGB parameters. The JPEG views looked brighter and more saturated. No calibrated color chart or measured WB error was available.

No simultaneous-capture statement for those outdoor files, capture log, subsecond value, standard body serial or common exposure identifier was established. Permission for wider research and redistribution also remains unclear. All five remain quarantined, with no paired scores. Group them together by review source and potential device, with two date proxies and repeated landscape subjects. The [adjudication table](public_pilot/pair_adjudication.csv) separates downloaded candidates from unselected links and a section-level DPReview lead.

[PentaxForums studio tests](https://www.pentaxforums.com/reviews/pentax-645z-review/studio-tests.html) explicitly describe RAW+ for a different ISO sequence. The full-size links returned access denied. [DPReview's converter section](https://www.dpreview.com/reviews/0489651410/nikond200/) documents simultaneous RAW+JPEG, but no retrievable pair of originals was identified there. Direct retrieval returned 403. Neither section was counted as a downloadable outdoor pair. The [source inventory](public_pilot/source_inventory.csv) also records the FODB timeout, RAISE archive sizes and other discovery outcomes.

## Technical scores only

|Control|Files|Median MB|Median decode s|Median inference s|Observed sigmoid range|
|---|---:|---:|---:|---:|---:|
{row('FloreView')}
{row('VISION')}
{row('decoder')}

Decoder controls are the [CC0 raw.pixls.us](https://raw.pixls.us/) Canon EOS 350D, Nikon D40 and Pentax K100D originals, checked against publisher SHA-256 values. All three rendered with pinned LibRaw 0.21.4. No RAW previews were substituted. Every scored file reproduced its decoded pixel hash. [Continuous scores](public_pilot/detector_scores.csv) cover {n+3} inputs with no inference failures. Rerunning the first {p['n']} controls gave maximum absolute score difference {p['maximum']:.3g}. UniversalFakeDetect used the original cached, hash-checked CLIP ViT-L/14 and linear head, CPU float32 and center 224 crop. No thresholds, predictions, FPR or recall were computed. These uncalibrated scores on unmatched material cannot identify a rendering effect or establish authenticity.

All {n} dataset JPEGs carried EXIF sRGB. An embedded ICC profile was absent in {counts['icc'].get('absent',0)}. Orientation was absent in {counts['orientation'].get('unknown',0)} and zero in {counts['orientation'].get('0',0)}. Both conditions retained stored order. Missing selected fields are listed by ID in [summary.json](public_pilot/summary.json). Retain metadata gaps as warnings for intake. No assertion of complete shooting histories or absence of phone enhancement is possible. The 64-bit difference-hash screen found {len(alerts)} within-candidate hits at distance ≤6 and zero across-candidate hits. No independence claim follows from a negative screen.

### Cost per candidate

**No measured cost per eligible pair exists** because the yield was zero. For the five downloaded candidates, median original storage was {q['bytes']['median']/1e6:.2f} MB (range {q['bytes']['minimum']/1e6:.2f}–{q['bytes']['maximum']/1e6:.2f}). Median summed successful transfer time was {q['download_s']['median']:.2f} s and median summed decode/development time was {q['decode_s']['median']:.2f} s. Adding two median JPEG-control inference calls gives a planning proxy of {s['technical_proxy_seconds']:.2f} s locally per similar pair, excluding model loading, hashes, review, capture and failed transfers. Budget about {s['disk_per_100_proxy_MB']/1000:.2f} GB for 100 similar original pairs before backups or derivatives. No paid calls, generation or external uploads occurred.

## Independence and calibration

The {n} JPEGs have {n} source-qualified device IDs, {counts['model_strings']} distinct EXIF model strings and {counts['date_proxies']} date proxies. Neither dates nor models count as independent operators. The two datasets share one publishing laboratory. Treat them as one conservative uploader block pending operator records. There are **zero independently verified photographer groups**. FloreView groups repeated captures by L/S regardless of device. VISION filenames identify records only. Conservative location blocks flag possible shared buildings or sites, without claiming coordinates or distinct events. Keep all unknown or possibly linked sessions together and out of evaluation.

|Source|Optimistic ceiling before pilot|Remaining ceiling after removing pilot devices and identified repeated scenes|Verified calibration additions|
|---|---:|---:|---:|
|[FloreView](https://lesc.dinfo.unifi.it/FloreView/readme.md)|36 across 42 JPEG device folders and 36 L/S codes|{fr}|0|
|[VISION](https://lesc.dinfo.unifi.it/VISION/README.txt)|35 devices|{vr}|0|
|[FODB](https://arxiv.org/abs/2011.02241)|27 cameras across 143 scenes|27 conditional on access|0|

These ceilings assume one file per device and known scene, ignore shared contributors and assume separate devices across datasets. The protocol also requires independent source evidence. The accessible lists leave at most {fr+vr} unused device/scene slots, a gap of at least {1999-fr-vr:,}. Even adding every FODB camera leaves at least {1999-fr-vr-27:,} missing. FODB's five social variants do not add independent originals. Formal shortfall remains **1,999**. CC BY-SA permission for the Florence files does not authenticate individual operators.

## Next decision

Use [one documented device, a chart and three fresh natural exposures](public_pilot/fresh_capture.md) to validate lineage and both scoring paths. Keep the chart outside the analysis. If successful, proceed to 20 independent sessions of five scenes with separate pilot calibration to estimate disagreement and clustering. Do not lock a threshold or scale collection from these public convenience samples. If independently documented calibration photos cannot be secured, amend the estimand and sampling plan before final access.

[Reproduction and rights notes](public_pilot/README.md) describe the exact local replay, access limits and attribution. The coded judgments are a single reviewer's assessment and should receive independent review before submission.
"""
 (D.parent/'feasibility_report.md').write_text(text,encoding='utf8')
if __name__=='__main__':build()
