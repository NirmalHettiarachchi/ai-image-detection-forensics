# Private review of the letter, 26 December 2026

*Written when the target was IEEE Signal Processing Letters. The scientific points still apply. Author details are now complete, and the AI policy issue is specific to IEEE.*

Written by Claude Code in the role of a referee. It is not independent: Claude Code also drafted this version. A human reader who knows image forensics should review it too.

**Recommendation as a referee: reject in its present form, encourage resubmission with more photographs.** The question is new enough and the experiment is clean. The evidence is too small for the journal.

## Issues that block submission

1. **AI-written text.** The Signal Processing Society says it is unacceptable to use an LLM to generate "most (or significant components of) a manuscript". The acknowledgment truthfully says AI tools drafted and redrafted this letter. The remedy is for the author to rewrite it. Rewording the acknowledgment would not be one. *Open.*
2. **Too little data.** The journal rejects experimental papers without review "if there is insufficient experimental data". This one has 11 photographs, three from one camera, and one crossing in its main comparison. *Open. Needs new photographs.*
3. **Missing contact details.** The journal asks for complete contact information and an ORCID. *Open. Placeholders are in the PDF.*

## Issues found and fixed

| Issue | Change |
|---|---|
| Header said "Private Review Draft" | Replaced with author name and short title |
| Seven algorithms were set against a single shift, which favors a larger algorithm effect | Added the range over five crop positions. UFD: 2.51 against 1.20 logits. CNNDetection: 2.45 against 2.31, so about equal |
| The abstract gave the algorithm's one UFD crossing but not the shift's two | Both now stated |
| Text implied all crossings start near 0.5 | Corrected. On pix1341 the UFD score goes from 0.974 (AHD) to 0.497 (DCB) |
| "Comparable with" a one-pixel shift was too strong | Now "of the same order as" |
| "The archive" pointed nowhere a referee could look | Now refers to supplementary files, which are prepared |
| British spelling | American spelling in the letter |

## Weaknesses a referee is likely to raise

- Only two detectors, from 2020 and 2023. Add at least one recent detector.
- No synthetic images, so the effect on detection accuracy is unknown.
- One 224-pixel crop per photograph. Several crops would show whether the result depends on position.
- No explanation of why the scores move.
- The main plan has no independent timestamp. Register the next one publicly before scoring.
- The gap statement rests on web searches. Repeat them just before submission.
