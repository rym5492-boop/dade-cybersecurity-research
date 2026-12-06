# data/

Place the downloaded dataset files here or in the repository root (see the main README for sources and file
names). The dataset files are not stored in the repository because of their size.

The coded (pseudonymized) expert data, that is the AHP answers of E1 to E6, their 120 scenario labels, the 120 labels
of the external practitioners X1 to X4 and the timing of the October revisions, are not in this release. They are withheld
pending the determination of the university's authorized ethics body (thesis Section 3.6; `docs/REDACTION.md`); the
earlier releases v2.0-revision2 to v2.1.2 hold them. The scripts that read them (r06, r10, r13, r14, r16, r18 to r21, r25,
r28 to r36, ahp_min_changes.py, label_timing.py and src/06_verification) cannot be rerun from this release, and
`reproduce.py` and `run_review_analyses.py` skip them; their stored outputs are
included without the values of individual experts (`docs/REDACTION.md`).

| File | Content | Used by |
| --- | --- | --- |
| `scenario_labels_TEMPLATE.csv` | Empty template for the labels file, written by r10 | — |
| `external_panel_profile.json` | Field, experience and sector of the four external practitioners as panel totals only | r13 |
| `external_reference_labels.csv` | External reference label per scenario and the count of votes for each level, written by r13 | r14 |

No names, e-mail addresses or other personal data are stored in these files.
