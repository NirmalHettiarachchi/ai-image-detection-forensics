# Draft retention audit | 26 December 2026

The recursive search included hidden files and numbered variants. Four files, no numbered variants, zero deletions. Only review_package/manuscript.pdf is current.

| Exact path | SHA-256 | Dependency |
|---|---|---|
| `F:\Detecting AI-generated images without falsely flagging real photos\followup\pilot_archive\manuscript_draft.pdf` | 768cd656dc81356d0a0a6f71aba67ed6486a57f44d3cf38e95fc186e6d8a6bef | Pilot in working tree |
| `F:\Detecting AI-generated images without falsely flagging real photos\manuscript_draft.pdf` | 799548d60a42af5ec3ef020bf510fabd6ed88bf73a5bebf133ed8b0242d22285 | Locked comparison in working tree |
| `F:\Detecting AI-generated images without falsely flagging real photos\review_package\project\followup\pilot_archive\manuscript_draft.pdf` | 768cd656dc81356d0a0a6f71aba67ed6486a57f44d3cf38e95fc186e6d8a6bef | Pilot and package integrity |
| `F:\Detecting AI-generated images without falsely flagging real photos\review_package\project\manuscript_draft.pdf` | 799548d60a42af5ec3ef020bf510fabd6ed88bf73a5bebf133ed8b0242d22285 | Locked comparison and package integrity |

## Path dependencies

* Locked comparison. scale_audit/audit.sha256 line 3 verifies manuscript_draft.pdf in the project root. followup/README.md lines 35-38 describe that output. The older raw_reproduction.md lines 33-36 use that same basename for the earlier build. Never rebuild historical papers over this working tree.
* Pilot. development.sha256 line 1 still uses the historical basename. followup/check.py line 8 remaps it into followup/pilot_archive. scale_audit/run.py invokes the check. See followup/README.md lines 3 and 51. Both loose files remain necessary even though they match the package.
* Package. Apply both mappings again relative to review_package/project. review_package/stage.py line 23 maps the pilot when staging references. claims.py reads the audit hashes and invokes followup/check.py. SHA256SUMS verifies both package paths through integrity.py. README.md lines 13-14 and REPRODUCE.md line 7 describe the archive. The ready archive lists the pilot and comparison at checksum lines 56 and 69. See also progress_log.md.

## Input archives

Both package paths above are also the member names relative to this workspace with forward slashes. Both hashes match in each preserved input archive.

* `F:\Detecting AI-generated images without falsely flagging real photos\raw_detector_review_2026-12-26.zip` SHA-256 ad4fb356fa13701300cdb395712761d11899d2bd2cecf1150e2efad5765712af
* `F:\Detecting AI-generated images without falsely flagging real photos\raw_detector_review_ready.zip` SHA-256 61e891de37207ac46766792a77d75aedcb7b5bcc3630dab4b1eb079c7da131a4
