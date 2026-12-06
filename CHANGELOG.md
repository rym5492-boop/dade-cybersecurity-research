# Changelog

## v2.2.0 (release candidate, prepared 6 December 2026; not yet released)

No result of the primary analysis has changed since v2.1-revision3; the addition to r22 moved one ROC-AUC that the thesis
does not report in the fourth decimal. Added or changed since v2.1.2:

- **r27** (`src/04_revision/r27_cicids2017_official_holdout.py`): the CICIDS2017 unseen-family test of r08 repeated on
  the official release with three column sets and ten seeds; run by the first author on his computer on 4 December 2026.
- **UNSW-NB15 labels** (`src/04_revision/unsw_labels.py`): the labels of the test flows are removed from the files of
  model scores and of the earlier analysis and restored at run time from the user's copy of the dataset; the true
  categories of the 30 scenario flows and the one training label are removed too, so this release holds no UNSW-NB15
  label (`LICENSES.md`).
- **r22**: the targets' own scores under each reading of the CICIoT2023 duration; `docs/CICIOT2023_DURATION_UNIT.md`
  and `ciciot_iat_check.py` record the checks of the unit.
- **r28 to r36**: exploratory analyses added after the academic review of the thesis (external-panel intervals, H1
  inference, alert load, scenario-score calibration, criteria and weights, label quality, alert-level checks, the
  CICIoT2023 hold-out, the AHP feedback round). They use stored outputs and data files and refit no model.
- **`run_review_analyses.py`**: runs r28 to r36 twice and compares each output with the stored one; used for the first
  author's runs of 6 December 2026, in which every value was reproduced after r35 was changed to write its input path
  with forward slashes (`docs/REPRODUCIBILITY.md`, section 2j).
- **`reproduce.py`**: reports completeness separately from agreement and compares every stored result file, including
  the two outputs in `data/`.
- **Run reports**: the Windows user and computer names in the run reports and one log are replaced by "the first
  author on his computer" (the original reports are kept by the author).
- **Individual expert values removed** (`docs/REDACTION.md`): values for single experts or pairs of raters
  (consistency, weights, agreement, timing, the answers quoted in r36 and in the review forms) are removed from the
  result files, report copies and logs; `ahp_min_changes_E5.json` and the forms PDF are not in this release. Group
  results, including those without one expert, are kept.
- **Coded expert data withheld** (`data/README.md`): the individual AHP answers, scenario labels and practitioner
  labels are not in this release, pending the ethics determination; `reproduce.py` and `run_review_analyses.py` skip the
  scripts that read them, whose stored outputs are kept.
- **Redaction** (`docs/REDACTION.md`): the submission identifiers and submission times of the external practitioners,
  the form identifiers and submission times of the experts' October revisions, and the absolute times behind
  `label_timing.py` are removed; `data/label_intervals.csv` keeps the minutes between revision and labels. Earlier
  versions still hold these fields.
- **Run reports** of the first author (4 to 6 December 2026) and documentation updates (`README.md`,
  `docs/REPRODUCIBILITY.md` sections 2g to 2j, `LICENSES.md`).

This release is published as one commit on top of v2.1.2. Its development history (the commits from 024749c to
2463de8 quoted in `docs/REPRODUCIBILITY.md` and in the thesis, for example ff07b9d, 9e69114, 773801f and c95091d) is kept
unchanged by the first author and is not published, because its intermediate versions still hold the coded expert data,
copies of the submission times, values of individual experts and UNSW-NB15 labels; it can be made available to the examiners.

Earlier versions: see `docs/ZENODO_DEPOSIT.md` and thesis Table E.4.
