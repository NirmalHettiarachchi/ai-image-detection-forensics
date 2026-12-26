# Free submission guide

Policies read on 26 December 2026. Neither route charges a fee according to the pages read.

| Route | What you get | Files |
|---|---|---|
| **Zenodo** | Public preprint with a DOI and date. Not peer reviewed | `preprint.pdf`, `supplement.zip`, `software.zip` |
| **ELCVIA** (Electronic Letters on Computer Vision and Image Analysis) | Peer-reviewed article if accepted. First reply in about 4 to 6 months | `elcvia_blind.pdf` or `elcvia_named.pdf`, `supplement.zip`, `software.zip` |

Do not upload this guide, `PRIVATE_REVIEW.md` or `source/`.

## AI rules

- **Zenodo** allows AI help with writing, code, analysis and figures if the research is yours. It does not accept a paper whose core ideas or findings come from AI. It expects the AI use to be described in the record. ([policy](https://support.zenodo.org/help/en-gb/13-policies/227-what-is-your-usage-policy-for-generative-ai-for-depositors))
- **ELCVIA** has no AI rule on the pages read. That is not the same as permission, so ask first (step 3).
- Keep the "Declaration of AI use" in the paper. Correct it if anything is wrong.

## Before anything

1. Read the whole paper. You must be able to explain every method and number, because you alone are responsible for it.
2. Check that these are true: the idea is yours, no employer has rights in this work, you have no funding or conflict of interest to declare, and it is not submitted elsewhere. Open the references, especially Wu et al.

## Peer review: ELCVIA

3. E-mail elcvia@cvc.uab.es:

   > Subject: Question before submission: AI use and anonymity
   >
   > Dear Editors,
   >
   > I would like to submit an article on how RAW demosaicing changes the scores of AI-generated image detectors. The idea is mine. I used AI tools extensively for drafting, code and analysis, and the article declares this in detail. Is this acceptable to ELCVIA?
   >
   > Should the submitted PDF be anonymous? The ethics page mentions double-blind review, but the article template includes author names. May I also post a preprint with my name before submitting?
   >
   > Kind regards,
   > Nirmal Hettiarachchi

4. If they agree, [register](https://elcvia.cvc.uab.cat/user/register) and start a submission of type **ARTICLE**.
5. Paste the title, abstract and keywords from the PDF. Upload `elcvia_blind.pdf` if they want anonymity, otherwise `elcvia_named.pdf`. Add both ZIPs as additional files.
6. Tick the checklist, submit, and save the confirmation. Do not submit to another journal while it is under review.

ELCVIA publishes under CC BY-NC-ND 4.0, and authors keep copyright.

## Public preprint: Zenodo

7. Wait for ELCVIA's answer about preprints if you want anonymous review there. Otherwise you can do this now.
8. Sign in at https://zenodo.org and choose **New upload**. Add the three files.
9. Resource type: **Publication / Preprint**. Creator: Nirmal Hettiarachchi, no affiliation. Add an ORCID if you have one (free at https://orcid.org).
10. Paste the abstract as the description, followed by:

    > AI use: The research idea is the author's own. OpenAI Codex and Anthropic Claude Code were used extensively to draft and revise the text, write the analysis code and software, design and run additional analyses, check references, and make the figures and tables. The photographs and detector scores are real measurements. Details are in the article's Declaration of AI use.

11. Choose a licence. CC BY 4.0 lets others reuse the work with credit. Preview, then publish. **Published files are permanent**, although you can add new versions. Your e-mail address will be public in the PDF.

## If ELCVIA says no

- **TMLR** (free, reopens 4 January 2027) judges evidence rather than novelty. It expects ideas, claims and results to be "human-sourced" and requires a first-page footnote about AI tools, so it fits only if you rewrite the paper yourself.
- **arXiv** (free) accepts disclosed AI use, but a first-time author without an institutional e-mail needs an endorsement.
- PLOS ONE and MDPI Journal of Imaging allow disclosed AI-written text but charge about USD 2,477 and CHF 1,800. PLOS has fee assistance, which must be requested at submission.

## To change the paper

Edit `source/article.tex`, then run `python build.py` in `source`. It rebuilds all three PDFs.
