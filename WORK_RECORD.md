# Work record, 26 December 2026

What was done in this session (by Claude Code, at Nirmal Hettiarachchi's request), in order. Times are UTC where given.

## 1. Reviewed the project
Read the letter, bibliography, locked protocol, scores, detector code, LibRaw code and earlier audits. Recomputed the locked result from the archived scores: 1 agreement, 3 opposing changes, 7 ties. Crossings of 0.5: UniversalFakeDetect 1/11 (a0600, 0.5299386 to 0.2093945), CNNDetection 0/11.

## 2. Checked sources
- Both detector repositories use "strictly above 0.5" to compute benchmark accuracy. It is not a calibrated rule for single photographs.
- Checked references against Crossref, arXiv and the papers. Details and open items are in `letter_revision/audit_notes.md`.
- Added three related papers: BIAS-ID, Keuper and Keuper, and LAION-Mobile.

## 3. Ran new experiments
- Wrote the plan and recorded its digest at 06:22 UTC, before scoring any new input (`perturbation_protocol.md`, `perturbation_lock.txt`). AHD and VNG scores were already known, so all of this is exploratory.
- Rendered 11 photographs with 7 demosaicing algorithms, plus one-pixel and two-pixel crop shifts: 77 renders, 176 crops, 352 scores. No failures. AHD and VNG matched the archive exactly.
- The seven-algorithm comparison was my addition, not part of the request.

| Result | UniversalFakeDetect | CNNDetection |
|---|---:|---:|
| Median absolute logit change, AHD to VNG | 1.17 | 0.52 |
| Median absolute logit change, one-pixel shift | 0.66 | 0.80 |
| AHD to VNG larger than the shift | 6/11 | 6/11 |
| Both sides of 0.5 across seven algorithms | 5/11 | 0/11 |

## 4. Rewrote the letter
New title, new structure, three new figures (including two CC0 sample photographs, added afterwards at the author's request) and one full results table, in `letter_revision/`. Packaged as `ieee_letter_revised.zip`. A fresh extraction verified and rebuilt to identical pages.

## 5. Built RAW Detector Inspector
Local browser app in `raw_detector_inspector/`, packaged as `raw_detector_inspector.zip`. It matched the archive on all 11 RAW files (176 exact checks). What was and was not tested is in `raw_detector_inspector/verification/VERIFICATION.md`.

## 6. Cleaned up
Deleted only files made in this session or regenerated automatically: the temporary crops (`tmp/perturb`), run logs, packaging script, figure previews, Python bytecode caches, and test downloads outside the project. To recreate the crops, run `letter_revision/perturb.py prepare`.

Removed old papers, at the author's request:

| Removed | Where it still exists |
|---|---|
| `ieee_letter/` (previous letter) | Identical copy in `ieee_letter_private_review.zip` |
| `raw_detector_review_2026-12-26.zip`, its `.sha256`, and `raw_detector_review_ready.zip` (superseded packages) | Git history, commit d8a5f52 |

`draft_inventory.md` still lists the two removed packages.

Kept, because the study's checks or records use them:

- `manuscript_draft.pdf` and `.tex` (checked by `scale_audit/audit.sha256`), `followup/pilot_archive/`, `scale_audit/`, `review_package/` and `raw_detector_review_revised.zip`
- `tmp/f2` (RAW files, crops, replay), `tmp/raw_audit`, `tmp/scale_tools`, `tmp/letter_metadata` and `tmp/repro26`

## 7. Responded to outside feedback
Added `python -m rdi check` with a bundled CC0 RAW file, so reviewers can test the app without finding study photographs. The letter package now names the software ZIP, its digest and the commands. Wu et al. is cited in the CVF version only.

## Not changed
The original letter and its PDF (now only in its ZIP), frozen inputs, original scores and locked protocol. Nothing was committed, submitted or published.

## Open items for the author
1. Open the Wu et al. PDF once to confirm its pages (42997-43007, CVF version). See `letter_revision/audit_notes.md`.
2. Confirm the AI-use acknowledgment.
3. Confirm that noncommercial and research-only terms fit the Omobio affiliation.
4. Independent photographs are needed before any general claim.

## 8. Prepared for submission
- Read the current Signal Processing Letters rules, the society's LLM policy and the EDICS list.
- Wrote a referee-style review (`ieee_submission/PRIVATE_REVIEW.md`) and fixed the issues it could fix. The letter gained one comparison, computed from existing scores after the results were known: the logit range over five crop positions. No detector was rerun.
- Removed the private-draft header and moved author details to `letter_revision/author_details.tex`.
- Built `supplement.zip` and `software.zip` in `ieee_submission/`. A fresh extraction of the supplement reproduced the results.
- **Not ready to submit.** The society does not allow mostly LLM-generated manuscripts, so the author needs to rewrite the text. The sample is small, and author details are missing. Steps are in `ieee_submission/SUBMISSION_GUIDE.md`.

## 9. Moved to free venues
- The author chose not to use IEEE because of its AI-text policy, asked for a free venue, supplied contact details and asked to drop the Omobio affiliation. Section 8's `ieee_submission/` folder was replaced by `free_submission/`.
- Built an 8-page version in the ELCVIA template (named and anonymous) and a plain preprint. New Table 2 compares each algorithm with AHD, from existing scores.
- The declaration of AI use now says that the idea is the author's, as the author stated, and that Claude Code proposed the seven-algorithm comparison.
- Policies, fees and steps are in `free_submission/SUBMISSION_GUIDE.md`. Nothing was submitted.
