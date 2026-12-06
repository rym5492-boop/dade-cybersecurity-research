# Reproducibility record (30 October to 6 December 2026)

Answers item P0-6 of the supervisor's review of 30 October 2026: data and code provenance, an independent
re-run from a fresh environment, and a record of who executed what.

## 1. Data files

The dataset files are not stored here (size and licence). The UNSW-NB15 and NSL-KDD files used by the
re-run below were obtained from public mirrors and checked against the row and label counts of
`results/revision/r12_dataset_manifest.json`; all four match exactly. One mirror swaps the names of the two
UNSW-NB15 files; the training file has 175,341 rows and the testing file 82,332, as in the official release.

| File | Rows | SHA-256 |
| --- | --- | --- |
| UNSW_NB15_training-set.csv | 175,341 | bec7dd5ec88dc2a0ccc7a07879d338395ed7421750f675fd0339e07dfe0648fa |
| UNSW_NB15_testing-set.csv | 82,332 | 734fe6642edf758f7c94d7d9149426b49d202fe8e7bf0bef47392489c3c0a559 |
| KDDTrain+.txt | 125,973 | 1b86d2f957b33082081bba410fe129b475efebcc13c9014c3f447c8271aadf95 |
| KDDTest+.txt | 22,544 | fa46b0935342616aa83b7c2578db355b6a7aaabbc492248172c7a1e8b7ab8f84 |
| cicids2017_cleaned.csv | 2,520,751 | 0ce5a39edffcde3f… (first 16 characters only, as printed in the author's re-run report of 31 October 2026) |
| balanced_7classes_500000_each.csv | 2,878,962 | e09635e13f7562d0… (idem) |

The author's own UNSW-NB15 files (re-run of 31 October 2026, section 2b) have other SHA-256 values, beginning with
0ebd9eb06d53ae22 (training) and 7ec02e7e44d72bd2 (testing). They are the recorded files with LF instead of CRLF line
endings: `python src/04_revision/hash_line_endings.py data/UNSW_NB15_training-set.csv data/UNSW_NB15_testing-set.csv`
prints exactly these values for the LF version (log in `results/reproduction/20261031_153220/CONTENT_COMPARISON.md`).

Split manifest: `results/revision/splits/unsw_fit_val_cal_ids.csv` lists the `id` of every row of the
UNSW-NB15 training file and whether it belongs to FIT (122,738 rows), VAL (26,301) or CAL (26,302); the parts
do not overlap. `results/revision/r23_provenance_manifest.json` also lists the test rows shown in the 30
scenarios. Every script that draws random numbers uses the seed 42.

## 2. Clean-room re-run (cloud, 30 October 2026)

A fresh clone of the repository, with only the four files above added, was run from scratch by the AI assistant
(Python 3.13.18, NumPy 2.5.3, pandas 3.0.5, scikit-learn 1.9.1, SciPy 1.18.1, Matplotlib 3.11.2;
`requirements-lock.txt`). Every output was compared with the stored one.

Paper table and figure numbers in this section are those of the paper version of 24 October 2026.

| Script | Result of the comparison |
| --- | --- |
| r01 UNSW-NB15 detection (paper Table 6) | identical except the three run times; stored test scores identical |
| r02 calibration and base rate (paper Table 8) | identical (578 values) |
| r03 attack category and severity | identical; stored predictions identical |
| r04 leakage audit (paper Table 9) | identical |
| r05 NSL-KDD | identical for Random Forest, Decision Tree and HGB; Logistic Regression differs in the fourth decimal (official test accuracy 0.7543 stored, 0.7539 re-run; 8 of 12,833 attacks), a solver difference that leaves every reported rounded value unchanged |
| r06 AHP robustness (paper Table 11, Figure 4) | identical |
| r09 scenarios, r10 decision evaluation (paper Table 13, Figure 5), r11, r13, r14, r16 | identical |
| r15 figures | images redrawn from identical data; PNG bytes differ only through the plotting library |
| r07, r08, r12 (CIC files; paper Table 7, Figure 2) | not re-run in the cloud: the CIC files could not be obtained there; re-run by the author (section 2b) |
| r22 transfer audit | run on UNSW-NB15 only in the cloud; complete run by the author (section 2b) |

## 2b. Re-run by the author on his computer (31 October 2026)

The first author ran `python src/04_revision/reproduce.py` on his own computer (Windows 11, Python 3.13.17 with the
locked versions above) on a fresh download of this repository, with all six dataset files. The unedited report and
the console log of every script are in `results/reproduction/20261031_153220/`.

| Scripts | Result of the comparison |
| --- | --- |
| r02–r04, r06–r08, r10–r14, r16–r21 | every JSON result identical, including the CIC scripts r07, r08, r12 and the second-revision scripts r17–r21 |
| r05 | identical except Logistic Regression, which differs in the fourth decimal, as in the cloud re-run |
| r01 | Random Forest and HGB identical; Logistic Regression differs by up to 0.006 in the metrics the thesis reports (for example FPR at the F1 threshold 0.3906 stored, 0.3849 re-run; that threshold 0.50 and 0.52) and by 0.023 in the recall of the smallest attack category (44 test flows), which is not reported; this is new in this run and changes some rounded Logistic Regression values by up to 0.6 percentage points at the F1 threshold (which moved from 0.50 to 0.52), by up to 0.2 point at the 1% FPR threshold and by 0.1 point at 0.5; DADE does not use this model |
| r09, r10, r18 CSV and Markdown outputs | same content, checked by `src/04_revision/compare_outputs.py` on the output files the author sent (`results/reproduction/20261031_153220/outputs/`; log `CONTENT_COMPARISON.md` in the same folder); the report's "file differs (check by eye)" came from a byte comparison |
| score files (`.npz`) | same arrays within 1e-9 (same check), except the Logistic Regression scores of r01, which differ by up to 0.19 for single test flows |
| r15 figures | images redrawn; bytes differ |
| r22 | the CIC parts (adaptation independence on all three datasets, sensitivity variants V1–V3) were run for the first time; `results/revision/r22_cross_dataset_audit.json` now holds this complete run |

## 2c. Clean-room re-run (cloud, 4 November 2026)

The cloud re-run of 30 October 2026 (section 2) kept no output files. On 4 November 2026 the AI assistant repeated it
with `reproduce.py` on a fresh clone of this repository (commit 0562efc), with the same Python and library versions
and the same four NSL-KDD and UNSW-NB15 files. Every output of r01 to r06, r09 to r11, r13 to r21, r25 and r26 was
identical to the stored one, except the figures of r15 (redrawn) and Logistic Regression in r05, which classified 8 of
the 12,833 attacks of the NSL-KDD test file differently, as on 30 October, without changing any percentage printed in
the thesis. The CIC scripts were skipped (files not available in the cloud). Report, logs, stored reference and outputs:
`results/reproduction/20261104_195135/` (see its `NOTE.md`).

## 2d. Re-run by the author on his computer (4 November 2026)

The first author downloaded the repository from GitHub at commit a3f3d47, added all six dataset files and ran
`python src/04_revision/reproduce.py` on his own computer (Windows 11, Python 3.13.17 with the locked versions). The
unedited report, the console log of every script and the stored reference are in
`results/reproduction/20261104_204819/`, committed from his account (ac5f66e). All 24 scripts ran without error,
including the CIC scripts r07, r08, r12 and r22. Every result was identical to the stored one except Logistic
Regression in r01 and r05, which differed exactly as in his re-run of 31 October 2026 (61 and 15 values; section 2b);
the UNSW-NB15 hashes differ only through line endings (section 1). In the same copy he also ran `label_timing.py`
(3.58 to 40.97 minutes) and `ahp_min_changes.py` (fewest changes 8), with the same results as the stored files; their
console output was shared as screenshots and is not stored here.

## 2e. Second implementation of the decision layer by the AI assistant (cloud, 23 November 2026)

For the final supervisory review the AI assistant recomputed Tables 6, 7 and 9 (benign counts and thresholds),
Section 5.7 and the fixed-cut-off external columns of Table 8 from the raw inputs with code written from the
manuscript's definitions (`src/06_verification`; output in `results/verification/`), and re-ran r20 in a separate
copy at full precision; the r20 output file was identical to the stored one. Every value agreed. r03 was corrected (a floating-point comparison; `src/06_verification/README.md`). Three values that
the manuscript had rounded twice were corrected there (see `src/06_verification/README.md`), and the supplementary
builder now rounds once, from counts where they are stored (since v2.1.1 also for Tables S8b MCC, S8c, S8e and the
recall of S9; Table S9 precision is the mean of the per-draw precisions and is printed at stored precision when it
lies halfway).

## 2f. Author re-run of 23 November 2026

The first author re-ran the corrected r03 with `reproduce.py --only=r03_attack_category_severity` (report in
`results/reproduction/20261123_190850/`: exit 0, both outputs identical; Python 3.14.7, numpy 2.5.2, pandas 3.0.5,
scikit-learn 1.9.0, scipy 1.18.0, which differ from the lockfile) and then
`src/06_verification/recompute_decision_layer.py`, which printed "Table 6 versus r10_stage2.json (stored to 4
decimals): no difference" and "stored scenario levels reproduced: True". That console output was shared as a
screenshot and is recorded in the message of commit 3ee2b2e; it is not stored as a file. His UNSW-NB15 copies again
differed from the recorded ones only in line endings (section 1).

## 2g. Author re-run of 5 December 2026 (version without the UNSW-NB15 labels)

Before the release that follows v2.1.2, the first author ran `python src/04_revision/reproduce.py` on his own computer
(Windows 11, Python 3.13.17 with the locked versions, in a new virtual environment) on an archive of commit ff07b9d, the
first version whose stored model-score files hold no UNSW-NB15 labels, with all six dataset files. Their SHA-256 values
were checked before the run: the four NSL-KDD and CIC files match the recorded values, and the two UNSW-NB15 files are
the LF versions of section 1. The unedited report and the console log of every script are in
`results/reproduction/20261205_030023/`, as he sent them. Its three reference copies of the model-score files were
stripped of the labels on his computer at the end of the run and are kept as he sent them; his manifest, which listed
them, was not sent, so the committed `results/unsw_labels_manifest.json` does not list them. `unsw_labels.py restore`
rebuilt and checked the labels of 24 stored files from his copy of the testing file.

- Completeness: all 24 scripts ran without error and every file they wrote under results/revision was compared
  ("Complete run ...: yes"): 31 result files compared and the two figures of r15 redrawn, all the stored files of
  these scripts under results/revision. The two outputs that r10 and r13 write to data/ were not yet compared in this
  run; that comparison was added to reproduce.py afterwards (commit 8cedfdd; section 4).
- Agreement: 21 scripts agreed with the stored results, among them the four CIC scripts r07, r08, r12 and r22; r15
  redrew its figures; r01 and r05 differed only in Logistic Regression (61 and 15 values). These Logistic Regression
  results are identical, value for value and score for score, to those of his re-run of 31 October 2026 (section 2b,
  whose output files are stored), and consistent with the report of 4 November 2026 (section 2d; same counts, same
  largest score difference; its output files were not kept). The model (solver lbfgs, which uses no random seed) is
  therefore repeatable on his computer; the difference from the stored values is attributed to floating-point
  differences between computers. For r05 the cloud re-runs of 30 October and 4 November also differ from the stored
  values (sections 2 and 2c); for r01 the cloud re-run of 4 November matched them exactly.
  The rounded values in the thesis that it would change are the false-positive rate of the model at 0.5 on UNSW-NB15
  (39.1% stored, 39.0% re-run), at the 1% threshold its precision (98.3%, 98.5%), F1-score (84.9%, 85.0%) and test
  FPR (1.5%, 1.4%), and its ROC-AUC on NSL-KDD (0.792, 0.793), as well as its counts in thesis Tables C.1 and C.2
  (by up to 210 flows at the F1-maximizing threshold, which moves from 0.50 to 0.52, and by 1 record on NSL-KDD).
  DADE does not use this model, and no conclusion of the thesis rests on it.
- Labels: `unsw_labels.py strip` then removed the labels again from 27 files (the 24 stored ones and the three new
  reference copies), and `unsw_labels.py check --data` on the same copy reported none of the forms of labels it
  searches for outside the pinned exceptions. Both figures come from his console (screenshots shared in the
  conversation); that console output is not stored as a file.

## 2h. Author re-run of r22 with the targets' own scores under each duration unit (5 December 2026)

The independent review of 5 December 2026 found that the CICIoT2023 own score used as the comparison for the unit
sensitivity (0.736) had been computed with the duration read as seconds only, and that the unit can change it (it
changes, for example, which durations are clipped before bytes_per_s is computed). r22 gained part 5, which recomputes each
dataset's held-out score under seconds, milliseconds and microseconds. The first author copied the new r22 into the
same copy as section 2g and ran `python src/04_revision/reproduce.py --only=r22_cross_dataset_audit` (report in
`results/reproduction/20261205_040124/`; its reference folder is his copy after the run of section 2g, so r01 and r05
there hold his Logistic Regression values). Results (`results/revision/r22_cross_dataset_audit.json`, his output):

- Own scores with seconds equal those of r07 (UNSW-NB15 0.9004, CICIDS2017 0.976, CICIoT2023 0.7364); with
  milliseconds and microseconds CICIoT2023 scored 0.7373 and 0.7381 (the other two do not change). Every transfer
  direction under every unit stays below its target's own score under the same unit.
- Every other value of r22 was identical except one ROC-AUC of the microsecond variant (CICIDS2017 to CICIoT2023,
  0.4253 stored, 0.4256 now), which is not reported in the thesis. A Random Forest with `n_jobs=-1` sums its trees in
  parallel in a varying order, so repeated predictions differ by about 2e-16 (shown in the cloud on a synthetic set);
  with many nearly tied scores this can reorder them and move a ROC-AUC in the fourth decimal. On his computer the
  Random Forest scores of r01 also differ between his runs of 31 October and 5 December by at most 3.3e-16 (in 202
  flows), while Logistic Regression and HGB are identical. This is the most likely cause; it was not shown on the r22
  data. The stored file is now his output.
- The comparison of that run skipped the 18 values of part 5: reproduce.py ignored every JSON key whose path contained
  "seconds" (meant for run times), and the keys of part 5 are seconds, milliseconds and microseconds. Since the
  commit that follows 88c6972 only the last key of a path is matched; the part-5 values are new in that run, so nothing that could
  have differed was hidden, and the other values were compared.
- In the same session he ran `src/04_revision/ciciot_iat_check.py` on his CICIoT2023 file (console output shared as
  screenshots and transcribed in `docs/CICIOT2023_DURATION_UNIT.md`): read as Unix seconds the timestamps behind IAT give
  capture dates from July 2022 to February 2023 in every class, which supports, without proving, that flow_duration,
  a difference of the same timestamps, is in seconds.

## 2i. Author re-run of the final version (5 December 2026, 14:33)

After the run of section 2g the code changed in the report and the comparison of `reproduce.py` and
`compare_outputs.py` (expected outputs per script, the two outputs in data/, the last-key rule, a NaN counted as a
difference) and in part 5 of r22; it also gained `ciciot_iat_check.py` (section 2h), a longer docstring of
`unsw_labels.py`, an updated `src/04_revision/README.md` and the note under Supplementary Table S6 in a manuscript
script, none of which `reproduce.py` runs. The first author ran `python src/04_revision/reproduce.py` on an archive of
commit 9e69114 on his computer (same virtual environment and dataset files as section 2g), then
`unsw_labels.py check --data`. Report in
`results/reproduction/20261205_143313/`, as he sent it.

- Completeness: all 24 scripts ran; every expected result file was rewritten and compared (the two figures of r15
  redrawn, not compared), including the two outputs that r10 and r13 write to data/ ("Complete run ...: yes").
- Agreement: 21 scripts agree, among them r07, r08, r12 and r22 (r22 against his output of section 2h, now stored);
  r01 and r05 differ only in Logistic Regression, with values identical, leaf for leaf (run times aside), to his run of
  section 2g; r15 redrew its figures, byte-identical to those of section 2g. data/scenario_labels_TEMPLATE.csv and
  data/external_reference_labels.csv have the same content as the stored files (line endings aside); the copies he
  sent from the run of section 2g have the same content too.
- Figures of r15: the stored images, his images and those of a cloud run differ in pixels, most likely because text is
  rasterised differently, but the values read back from the redrawn and the stored images (each calibrated on its own
  tick marks) agree within one pixel (0.0004 weight units in Figure 4 and 0.0032 in Figure 5), and every marker centre lies within 0.002 of
  the result file it was drawn from (the ends of the interval lines, drawn with round caps, within 0.013).
- Labels: strip removed the labels from 27 files and the check passed on his computer (screenshot shared in the
  conversation; not stored as a file).

A cloud run of the same commit on the NSL-KDD and UNSW-NB15 files (5 December 2026, 04:59) ran 20 scripts (the CIC files
are not in the cloud), of which 18 agreed, r05 differed only in Logistic Regression as in every cloud run, and the two
outputs in data/ were byte-identical; it is not stored here.

## 2j. Analyses added after the academic review (cloud, 6 December 2026; not yet released)

Scripts r28 to r36 (`src/04_revision/`) were written after a comprehensive academic review of the thesis, with the
labels and the review's findings known. They are EXPLORATORY: they use the stored outputs and the data files only,
refit no model, and replace no result of the primary analysis. Each was run twice in the cloud workspace (Python
3.13.18, the library versions of `requirements-lock.txt`); the two outputs of every script were byte-identical
(`results/reproduction/20261206_review_analyses/RERUN_SUMMARY.txt` and `RERUN_SUMMARY_r36.txt`).

A focused check of the new statistics then led to three changes, each run twice again with identical outputs
(`results/reproduction/20261206_review_analyses_fix/`): r30 reads the validation threshold for a 1% false-positive
rate from r17 (0.9123) instead of the rounded 0.912; r34 rounds severity errors to six decimals before comparing them
with 0.30, as r03 does; and r29 adds Bonferroni intervals for all 20 comparisons of Table 5.4, every earlier field
unchanged.

The author then re-ran r28 to r36 on his computer (6 December 2026, 04:26 to 04:40) with
`src/04_revision/run_review_analyses.py`, written by the AI assistant, which runs each script twice, compares each
output with the stored one value by value and puts the stored file back. He used a package of commit 773801f, Python
3.14.7 with the library versions of `requirements-lock.txt`, and UNSW-NB15 files with LF line endings, whose content
is that of the files in r23. Every script exited without error, and its two runs gave identical files. For eight
scripts every value equals the stored one; their files differ from the stored ones only in Windows line endings. For
r35 every value equals the stored one except the text field `source`, the path of the file it reads, which Python on
Windows writes with a backslash (`results\ciciot2023_family_holdout_results.json`); because the runner compares
every value exactly, its report lists this field as one differing value. Report:
`results/reproduction/20261206_042621_author_r28_r36/` (zip received with SHA-256
352920aa3487ac6b0094117f09a6176d12be2aec424fe4882ce2745c2b31db1d).

r35 was then changed to write that path with forward slashes on every system (`as_posix`, commit c95091d; on Linux
its output stays byte-identical to the stored file), and the author ran it again on his computer with
`run_review_analyses.py --only=r35_ciciot2023_family_holdout_report` (6 December 2026, 04:50): both runs equal the
stored output in every value, and their files differ from it only in Windows line endings. Report:
`results/reproduction/20261206_045055_author_r28_r36/` (zip received with SHA-256
0f7e8fb5ac96cdfd086e299df197a77bc23a9c3b6f768a1ce1ed84f9e0913073).

| Script | Analysis | Output |
| --- | --- | --- |
| r28_external_panel_intervals.py | A1: intervals for the comparisons against the four practitioners | r28_external_panel_intervals.json |
| r29_h1_inference.py | A2, A3: two-way bootstrap, Bonferroni intervals, each expert left out, best cut-offs for B1 and DADE | r29_h1_inference.json |
| r30_alert_load_and_detector_part.py | A4, A6: DADE levels of all test-file alerts per profile; ROC-AUC among alerts | r30_alert_load_and_detector_part.json |
| r31_scenario_mls_calibration.py | A5: attack share at each scenario score; base-rate correction of the scenario scores | r31_scenario_mls_calibration.json |
| r32_criteria_and_weights_sensitivity.py | A7: RTO and RPO removed; rank weights; the literal September key | r32_criteria_and_weights_sensitivity.json |
| r33_label_quality.py | A8: position in the form; comparisons without E3's labels | r33_label_quality.json |
| r34_alert_level_checks.py | A9: category and severity on alerts; conditional redraws; partition overlap | r34_alert_level_checks.json |
| r35_ciciot2023_family_holdout_report.py | A10: stored CICIoT2023 family hold-out checked from its confusion matrices | r35_ciciot2023_family_holdout_report.json |
| r36_feedback_round_check.py | Extension of A7: the October AHP feedback round | r36_feedback_round_check.json |

## 2k. Changes to the tools after the author's run (6 December 2026; not yet released)

- **r06**, block `projected_targeted_revision_effect` (finding F-149): it applied the values suggested to E1, E2 and E6
  in October to their final answers, which already held the accepted suggestions, so its "CR_before" was the final
  consistency ratio and the projected value equalled it. It now applies them to the September answers and reports the
  September, projected and final ratios. No other value of r06 changed (checked key by key in the cloud workspace), and
  no number of the thesis came from this block. The earlier output is kept by the author (in this public version the
  block, like every value of a single expert, is removed; `docs/REDACTION.md`). The author reruns r06 on his computer.
- **`reproduce.py`** no longer leaves rewritten results in `results/revision`: after all scripts (so that later scripts
  still read the fresh outputs of earlier ones), and also if a run stops early, it keeps every rewritten file in
  `outputs/` of its report folder and puts the stored version back. `run_review_analyses.py` already did this.
- **CIC hashes**: `record_cic_hashes.py` records the full SHA-256, size and line count of the two CIC files on the
  computer that holds them (`results/revision/r23_cic_hashes.json`); `reproduce.py` checks the files against it.
- **Environment**: `requirements-lock-full.txt` lists every package of the cloud environment, direct and indirect.
- **The author's run of these changes** (6 December 2026, 06:26; `results/reproduction/20261206_062609/`, zip received
  with SHA-256 576d2fa08a2afb1b7f2c28cbb236b4e4808f7219addb8936ff91524c15e646df): `record_cic_hashes.py` recorded the
  two CIC files used for the thesis (717,247,573 and 943,971,925 bytes; 2,520,752 and 2,878,963 lines with the header;
  their hashes begin with the 16 characters printed by all four of his earlier runs), `reproduce.py` then found both
  files equal to the recorded hashes, the corrected r06 gave values identical to the stored output, and the stored
  files were put back unchanged, with the rewritten r06 output kept in the report folder.
- **Data instructions**: `docs/DATA_SETUP.md`.

## 3. Who executed what

| Work | Executed by | Where |
| --- | --- | --- |
| Scripts r01–r06, r09–r11, r13–r16 (first revision, 16–28 October 2026) | AI assistant, on instructions and review of the author | cloud workspace |
| Scripts r07, r08, r12 (CIC files) | the author | author's computer (library versions not recorded) |
| Expert and practitioner data collection, form content, consent | the author | form service |
| Building the online forms and closing them on 25 October 2026 (with read access to the form account, which holds the named responses) | AI assistant, at the author's request | form service, through a connector |
| Second revision r17–r24 and the clean-room re-run above (30 October 2026) | AI assistant, on the author's instructions | cloud workspace |
| Manuscript figures and related-work coverage search (`src/05_manuscript`, 30 October 2026) | AI assistant, on the author's instructions | cloud workspace |
| Re-run of every analysis script r01–r22, including r07, r08, r12 and r22 (31 October 2026) | the author, with `reproduce.py` | author's computer; report in `results/reproduction/20261031_153220/` |
| Scripts r25 and r26, `compare_outputs.py`, `hash_line_endings.py` and the content comparison of the author's re-run (31 October 2026) | AI assistant, on the author's instructions | cloud workspace |
| Re-run of r25 and r26 (31 October 2026, 18:38) | the author, with `reproduce.py --only=...` | author's computer; report in `results/reproduction/20261031_183833/`, committed from his account (6fa0142); both outputs identical |
| Reading the submission times of the October AHP revisions and of the experts' scenario labels from the form service (read only; names not recorded), and `data/label_submission_times.csv` with `label_timing.py` (4 November 2026) | AI assistant, at the author's request | form service through a connector; cloud workspace |
| `ahp_min_changes.py`, the fewest changes E5's September answers needed (4 November 2026) | AI assistant, at the author's request | cloud workspace |
| Recording the specifications of the author's computer (`docs/author_computer_hardware.md`, 4 November 2026) | the author ran the command; the AI assistant transcribed the output | author's computer |
| Clean-room re-run of r01–r06, r09–r11, r13–r21, r25, r26 with `reproduce.py` (4 November 2026; section 2c) | AI assistant, at the author's request | cloud workspace; report in `results/reproduction/20261104_195135/` |
| Re-run of every analysis script r01–r22, r25, r26, including the CIC scripts, and of `label_timing.py` and `ahp_min_changes.py` (4 November 2026; section 2d) | the author, with `reproduce.py` | author's computer; report in `results/reproduction/20261104_204819/`, committed from his account (ac5f66e) |
| Second implementation of the main decision-layer and base-rate results, written by the AI assistant from the manuscript's definitions, and a full-precision re-run of r20 (23 November 2026; section 2e) | AI assistant, at the author's request | cloud workspace; `src/06_verification`, `results/verification/` |
| Re-run of the corrected r03 and of the recomputation (23 November 2026; section 2f) | the author | author's computer; report in `results/reproduction/20261123_190850/` (r03), recomputation output in the message of commit 3ee2b2e |
| Re-run of all 24 scripts on the version without the UNSW-NB15 labels (commit ff07b9d), and the label check (5 December 2026; section 2g) | the author, with `reproduce.py` and `unsw_labels.py check` | author's computer; report in `results/reproduction/20261205_030023/` |
| Part 5 of r22 (own scores under each duration unit) written by the AI assistant; run of r22 and of the IAT timestamp check (5 December 2026; section 2h) | the author, with `reproduce.py --only=r22_cross_dataset_audit` | author's computer; report in `results/reproduction/20261205_040124/` |
| Re-run of all 24 scripts on the final version (commit 9e69114) and the label check (5 December 2026, 14:33; section 2i) | the author, with `reproduce.py` and `unsw_labels.py check` | author's computer; report in `results/reproduction/20261205_143313/` |
| Reading back the plotted values of the r15 figures, and an extended label scan of the release tree (5 December 2026) | AI assistant, at the author's request | cloud workspace; scripts and results kept with the thesis records, not in this repository |
| Scripts r28–r36, added after the academic review of the thesis, their two runs each, the correction of r29, r30 and r34, and `run_review_analyses.py` (6 December 2026; section 2j) | AI assistant, at the author's request | cloud workspace; reports in `results/reproduction/20261206_review_analyses/` and `results/reproduction/20261206_review_analyses_fix/` |
| Re-run of r28–r36, twice each, with `run_review_analyses.py` (6 December 2026, 04:26; section 2j) | the author | author's computer; report in `results/reproduction/20261206_042621_author_r28_r36/`; every value identical except the path separator in the `source` field of r35 |
| Change of r35 to write its source path with forward slashes (`as_posix`, 6 December 2026) | AI assistant, at the author's request | cloud workspace; output on Linux byte-identical to the stored file |
| Re-run of the changed r35, twice (6 December 2026, 04:50; section 2j) | the author | author's computer; report in `results/reproduction/20261206_045055_author_r28_r36/`; every value identical |
| Corrected r06, CIC hash recorder, `reproduce.py` that puts stored results back, full lock file, `docs/DATA_SETUP.md` (6 December 2026; section 2k) | AI assistant, at the author's request | cloud workspace |
| Recording of the CIC hashes and re-run of the corrected r06 (6 December 2026, 06:26; section 2k) | the author | author's computer; report in `results/reproduction/20261206_062609/`; CIC files equal to the recorded hashes, r06 identical |

The manuscript does not claim reproducibility on the strength of its own statements: the re-run reports
in `results/reproduction/` are the evidence, and the author's re-run is listed separately from the cloud runs.
The re-runs the author reported on 17, 21 and 24 October 2026 left no report or log in this repository and are
not used as evidence. Scripts r17 to r24 were first run on 30 October 2026, so the clean-room comparison above
does not cover them.

## 4. Re-running everything yourself

```
pip install -r requirements-lock.txt
python src/04_revision/reproduce.py
python src/04_revision/reproduce.py --only=r25_decision_sensitivity,r26_ttl_and_label_conflicts   # the two scripts added on 31 October 2026
```
The script records the user, machine and versions, checks the SHA-256 of each dataset file, copies the stored
results, runs every analysis script (r01 to r22, r25, r26) whose data are present, compares each output with the stored version
(JSON values within 1e-9; CSV, NPZ and text files by content with `compare_outputs.py`) and writes
`results/reproduction/<date>/REPRODUCTION_REPORT.md`. Scripts whose data are missing are skipped and their
stored results are kept.

From the release after v2.1.2 on, the three model-score files (`r01_test_scores.npz`, `r03_test_predicted_severity.npz`,
`r17_test_isotonic_scores.npz`) and their copies under `results/reproduction/` no longer hold the UNSW-NB15 labels of
the test flows, and `results/ablation_sample.csv` no longer holds those of its 200 flows (`README.md`, section Data).
With `UNSW_NB15_testing-set.csv` present, `reproduce.py` first puts the arrays back with `src/04_revision/unsw_labels.py
restore`, which checks every rebuilt array against `results/unsw_labels_manifest.json` before writing (the arrays are
byte-identical to those of release v2.1.2), and removes them again at the end with `unsw_labels.py strip`, also if a
step fails; without that file, r20 is skipped as well. Its report ends with a section Completeness that names the
scripts not run (not selected or data missing), those that failed, those whose output could not be compared with a
stored one, the stored result files of a script (its files rNN_* under results/revision, the figures of r15 and its
outputs in data/) that the run did not rewrite, and missing stored model-score files; it says that the run was complete
only if all are none. A complete run is not an identical one: a second section, Agreement, names the scripts with a
result file that differs from the stored one (for example the Logistic Regression of r01 and r05, sections 2b and 2d),
those whose figures were redrawn without comparison (r15) and those not assessed. reproduce.py runs r01 to r22, r25 and
r26; r23, r24 (Figures 6 to 9), r27 and the helper scripts are not run by it. (The check of files a script did not
rewrite, and of the two outputs in data/, was added on 5 December 2026, after the author's re-run of section 2g; in that
run every script rewrote all its stored files.) Before running r04, r09, r20 or
`src/06_verification/recompute_decision_layer.py` on their own on the stored results, run
`python src/04_revision/unsw_labels.py restore`; they read the removed arrays. `python src/02_dade_engine/01_ablation_study.py`
rewrites `results/ablation_sample.csv` byte for byte (then `git checkout results/ablation_results.json`, whose weights it
rewrites with a different last digit). The five illustrative examples of the withdrawn cross-sector analysis in
`results/cross_sector_results.json` were removed for the same reason; release v2.1.2 keeps them. The copies of these files in the folders of the earlier re-runs
(sections 2 to 2f) are therefore not the unedited files; release v2.1.2 holds those.

## 5. Repository history

Until 25 and 28 October 2026 the data files recorded the field and experience band of each expert and
practitioner code and the sector of each practitioner. These were then reduced to panel totals, but the old versions stayed in the
history, where a code could be linked to a person in a small panel. The original repository is therefore
kept unchanged and private as evidence (its commits, all with signatures verified by GitHub, date the pre-labeling
protocol), and this public repository, created on 30 October 2026, carries a copy of the same history with only those
fields removed (the 64 copied commits have new identifiers and no signatures). `docs/COMMIT_MAP.md` maps every
original commit to its public counterpart. A Git bundle of the original repository is kept by the author
(SHA-256 8a97adaab451b514eea98ff3da50f192d7819761da6b7eff9363e5df6102502e) and can be given to examiners.
