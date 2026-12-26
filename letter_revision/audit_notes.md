# Reference and claim audit, 26 December 2026

## Needs the author's check

1. **Wu et al. page numbers conflict.** The letter uses pp. 42997-43007, as instructed. Crossref's record for DOI 10.1109/CVPR54509.2026.04007 gives pp. 42684-42694. The DOI itself resolves to the right title and authors. CVF open-access and IEEE page numbers can differ, which may explain the gap, but the CVF site refused automated access (HTTP 403), so 42997-43007 is unconfirmed. Open the CVF page and compare. If you cite the IEEE version with its DOI, use Crossref's pages.
2. **Wu et al. locators** (Sec. 3.1, Table 5, supplementary Table 7, 13 options) come from the project's earlier reading. They could not be reopened today for the same reason.
3. **Acknowledgment.** It names OpenAI Codex (from the earlier version) and Anthropic Claude Code (this revision). Confirm the extent of use and add any other tools.
4. **Affiliation and rights.** Confirm the Omobio (Pvt) Ltd affiliation. The FiveK and RAISE terms and the CNNDetection licence are limited to noncommercial or research use.

## Checked against primary sources today

| Reference | Result |
|---|---|
| FutureBench, arXiv 2612.30021v1 | arXiv metadata title: "FutureBench: Temporal Generalization and Encoding Sensitivity in AI-Generated Image Detection". The PDF title page instead reads "FutureBench: **Benchmarking** Temporal Generalization...". The letter uses the metadata title. Sec. 3.6 (p. 3) and Fig. 6 (p. 8) confirmed |
| BIAS-ID, arXiv 2605.31153v2 | New. Eq. (1) defines the signed score shift, the same quantity as our sigmoid change. The letter therefore claims no new metric |
| Keuper and Keuper, arXiv 2509.21864v2 | New. Fig. 5 compares one scene under two lighting conditions |
| LAION-Mobile, arXiv 2609.11134v1 | New. Sec. 5.4 (p. 8) links false alarms to the processing pipeline. The conclusion (p. 9) plans a paired RAW and processed set |
| Grommelt et al., arXiv 2403.17608v2 | Table 3 (p. 8) confirmed |
| Zhong et al., arXiv 2601.22778v2 | Fig. 2 (p. 3) confirmed |
| Ojha et al. | pp. 24480-24489, DOI 10.1109/CVPR52729.2023.02345 (added) |
| Wang et al. | pp. 8692-8701, DOI 10.1109/CVPR42600.2020.00872 |
| RAISE | pp. 219-224, DOI 10.1145/2713168.2713194 |
| FiveK | pp. 97-104 (added). Crossref lists two DOIs for this paper, 10.1109/CVPR.2011.5995413 and .5995332, so none is given |

## Gap statement

The letter says our searches found no study reporting detector scores for one RAW file under several demosaicing algorithms. This rests on web searches, not a systematic review, and makes no claim to be first. Repeat the search before submission.

## Sample images

Fig. 3 uses only raw.pixls.us items 924 and 1341, both listed as CC0 in `source_manifest.csv`. FiveK and RAISE photographs are not shown because their terms restrict redistribution. That includes a0600, the photograph that crossed 0.5. The figure script checks each crop against its archived digest.

## Cutoff

- CNNDetection at commit ea0b562: `validate.py` lines 20-22 compute accuracy with `y_pred > 0.5`.
- UniversalFakeDetect at commit 030495a: `validate.py` lines 90-94 use `y_pred > thres`, and line 119 passes 0.5. The README also states "0.5 as the threshold". The same script can pick a best threshold from labelled test data, which does not apply here.

So 0.5, strictly above, is documented for benchmark accuracy. Neither repository presents it as a calibrated decision rule for single photographs. The letter calls it illustrative.

CNNDetection's README recommends uncropped images for best performance. The study's 224-pixel crop follows the paper's setting. The letter lists this as a limitation.
