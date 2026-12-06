# Redaction of fields that could link a coded rater to a form submission (prepared 6 December 2026)

STATUS: prepared on the local branch `prep/redact-linkable-fields` and carried into the public-safe release candidate
`rc/v2.2.0-safe`, which also withholds the individual coded expert data (`data/README.md`). Earlier status: local branch `prep/redact-linkable-fields`, prepared at the author's request pending the determination of the
university's authorized ethics body (thesis Section 3.6). Not released. Whether these fields are removed, restricted or
kept is that body's and the author's decision; this branch only makes the removal ready.

## What is removed

The public files hold no names, employers or contact details. They did hold three kinds of fields that, combined with
access to the author's form account or with knowledge of who was invited, could link a code (E1 to E6, X1 to X4) to a
person: the identifier that the form service gave each external practitioner's submission, the submission times, and the
form identifiers and submission times of the experts' October revisions. This branch removes them:

| File | Change | SHA-256 before the change |
| --- | --- | --- |
| `data/external_panel_labels.csv` | columns submission_id and submitted_at_utc removed | `e20618ec6b3ed615c1b2d753011c43b30baf9ffb1565093cc8db1394905021b9` |
| `data/label_submission_times.csv` | replaced by data/label_intervals.csv (minutes only) | `e49bbe70f169fa4b413e7fcf4b2d15a28b31fab0a62d3375e028c3b8e1fb1611` |
| `data/ahp_expert_judgments_anonymized.json` | revision_log: form identifier and submission time removed from five entries | `fa576ab991cb5b2dc76d837c4d17b8ce1e1cafb8d677a3699d4b7a2d451c1d32` |
| `results/reproduction/20261104_195135/outputs/label_timing.json` | the two time fields of each expert removed (11 values) | `7993433693de47b2cc47909fec8cc9ce9864ad9e9dec6cce885658423c100d57` |
| `results/reproduction/20261104_195135/reference/label_timing.json` | the two time fields of each expert removed (11 values) | `7993433693de47b2cc47909fec8cc9ce9864ad9e9dec6cce885658423c100d57` |
| `results/reproduction/20261104_204819/reference/label_timing.json` | the two time fields of each expert removed (11 values) | `7993433693de47b2cc47909fec8cc9ce9864ad9e9dec6cce885658423c100d57` |
| `results/reproduction/20261123_190850/reference/label_timing.json` | the two time fields of each expert removed (11 values) | `7993433693de47b2cc47909fec8cc9ce9864ad9e9dec6cce885658423c100d57` |
| `results/reproduction/20261205_030023/reference/label_timing.json` | the two time fields of each expert removed (11 values) | `7993433693de47b2cc47909fec8cc9ce9864ad9e9dec6cce885658423c100d57` |
| `results/reproduction/20261205_040124/reference/label_timing.json` | the two time fields of each expert removed (11 values) | `7993433693de47b2cc47909fec8cc9ce9864ad9e9dec6cce885658423c100d57` |
| `results/reproduction/20261205_143313/reference/label_timing.json` | the two time fields of each expert removed (11 values) | `7993433693de47b2cc47909fec8cc9ce9864ad9e9dec6cce885658423c100d57` |
| `results/revision/label_timing.json` | rewritten by the new `label_timing.py` without times | (see the commit) |
| `src/04_revision/README.md` | the form identifier and time of E3's repeat replaced by its date, which the thesis prints | (see the commit) |

`label_timing.py` now reads `data/label_intervals.csv`, which keeps only the minutes between each expert's revision and
labels. Its per-expert minutes and its summary (five experts, 3.58 to 40.97 minutes) are identical to those of the earlier
version; it can no longer check the revision times against the revision log, a check that passed on 4 November 2026.
No analysis script other than `label_timing.py` reads the removed fields. On this branch r10, r13, r21, r28, r29 and r33
and the second implementation in `src/06_verification` (run between `unsw_labels.py restore` and `strip`) were run again
on 6 December 2026 in the cloud workspace: every file they wrote under `results/revision`, `results/verification` and
`data/` was byte-identical to the stored one (no difference in `git diff`).

The form identifier of the external practitioners' form (one form for all four; also printed in thesis Table F.1) and the
day of E3's repeat are kept.

## What this branch cannot remove

- The same fields are in every earlier commit and in the four releases archived on Zenodo (v2.0-revision2 to v2.1.2).
  Removing them from the public history would need a rewrite of the public repository's history, and removing them from
  the archived releases a request to Zenodo (thesis Section 3.6). Neither is done here.
- The reports of earlier runs keep their other content; only the copies of `label_timing.json` inside them are changed,
  and their hashes before the change are listed above so that the change can be audited.

## Public-safe release v2.2.0: values of individual experts

In addition, the public-safe candidate removes every value given for a single coded expert or for a pair of raters
(E1 to E6, X1 to X4): consistency ratios, individual weights, agreement statistics, leave-one-expert-out results keyed
by expert, label distributions, the minutes of each expert's revision, and the September answers quoted in r36, from
the result files, from the copies in the run reports and from the console logs (each such log line is replaced by a
note). `results/revision/ahp_min_changes_E5.json` and its copies, which describe one expert's answers, and
`docs/forms/DADE_expert_forms_and_consent_AppendixF.pdf`, whose review forms quote each expert's earlier answers, are
not in this release. Group results, including the group weights without one expert, are kept. The complete files are
kept by the first author with the original research record. The Windows user and computer names in the run reports
are replaced by "the first author on his computer".

