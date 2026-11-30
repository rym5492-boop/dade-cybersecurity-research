# Reproducibility record (30 October to 23 November 2026)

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

## 2b. Independent re-run by the author (31 October 2026)

The first author ran `python src/04_revision/reproduce.py` on his own computer (Windows 11, Python 3.13.17 with the
locked versions above) on a fresh download of this repository, with all six dataset files. The unedited report and
the console log of every script are in `results/reproduction/20261031_153220/`.

| Scripts | Result of the comparison |
| --- | --- |
| r02–r04, r06–r08, r10–r14, r16–r21 | every JSON result identical, including the CIC scripts r07, r08, r12 and the second-revision scripts r17–r21 |
| r05 | identical except Logistic Regression, which differs in the fourth decimal, as in the cloud re-run |
| r01 | Random Forest and HGB identical; Logistic Regression differs by up to 0.006 (for example FPR at the F1 threshold 0.3906 stored, 0.3849 re-run; that threshold 0.50 and 0.52), which is new in this run and changes some rounded Logistic Regression values by up to 0.6 percentage points (at the F1 threshold, which moved from 0.50 to 0.52) and by 0.1 point at 0.5 and at the 1% FPR threshold; DADE does not use this model |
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

## 2d. Independent re-run by the author (4 November 2026)

The first author downloaded the repository from GitHub at commit a3f3d47, added all six dataset files and ran
`python src/04_revision/reproduce.py` on his own computer (Windows 11, Python 3.13.17 with the locked versions). The
unedited report, the console log of every script and the stored reference are in
`results/reproduction/20261104_204819/`, committed from his account (ac5f66e). All 24 scripts ran without error,
including the CIC scripts r07, r08, r12 and r22. Every result was identical to the stored one except Logistic
Regression in r01 and r05, which differed exactly as in his re-run of 31 October 2026 (61 and 15 values; section 2b);
the UNSW-NB15 hashes differ only through line endings (section 1). In the same copy he also ran `label_timing.py`
(3.58 to 40.97 minutes) and `ahp_min_changes.py` (fewest changes 8), with the same results as the stored files; their
console output was shared as screenshots and is not stored here.

## 2e. Independent recomputation (cloud, 23 November 2026)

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

## 3. Who executed what

| Work | Executed by | Where |
| --- | --- | --- |
| Scripts r01–r06, r09–r11, r13–r16 (first revision, 16–28 October 2026) | AI assistant, on instructions and review of the author | cloud workspace |
| Scripts r07, r08, r12 (CIC files) | the author | author's computer (library versions not recorded) |
| Expert and practitioner data collection, form content, consent | the author | form service |
| Building the online forms and closing them on 25 October 2026 (with read access to the form account, which holds the named responses) | AI assistant, at the author's request | form service, through a connector |
| Second revision r17–r24 and the clean-room re-run above (30 October 2026) | AI assistant, on the author's instructions | cloud workspace |
| Manuscript figures and related-work coverage search (`src/05_manuscript`, 30 October 2026) | AI assistant, on the author's instructions | cloud workspace |
| Independent re-run of every analysis script r01–r22, including r07, r08, r12 and r22 (31 October 2026) | the author, with `reproduce.py` | author's computer; report in `results/reproduction/20261031_153220/` |
| Scripts r25 and r26, `compare_outputs.py`, `hash_line_endings.py` and the content comparison of the author's re-run (31 October 2026) | AI assistant, on the author's instructions | cloud workspace |
| Independent re-run of r25 and r26 (31 October 2026, 18:38) | the author, with `reproduce.py --only=...` | author's computer; report in `results/reproduction/20261031_183833/`, committed from his account (6fa0142); both outputs identical |
| Reading the submission times of the October AHP revisions and of the experts' scenario labels from the form service (read only; names not recorded), and `data/label_submission_times.csv` with `label_timing.py` (4 November 2026) | AI assistant, at the author's request | form service through a connector; cloud workspace |
| `ahp_min_changes.py`, the fewest changes E5's September answers needed (4 November 2026) | AI assistant, at the author's request | cloud workspace |
| Recording the specifications of the author's computer (`docs/author_computer_hardware.md`, 4 November 2026) | the author ran the command; the AI assistant transcribed the output | author's computer |
| Clean-room re-run of r01–r06, r09–r11, r13–r21, r25, r26 with `reproduce.py` (4 November 2026; section 2c) | AI assistant, at the author's request | cloud workspace; report in `results/reproduction/20261104_195135/` |
| Independent re-run of every analysis script r01–r22, r25, r26, including the CIC scripts, and of `label_timing.py` and `ahp_min_changes.py` (4 November 2026; section 2d) | the author, with `reproduce.py` | author's computer; report in `results/reproduction/20261104_204819/`, committed from his account (ac5f66e) |
| Independent recomputation of the main decision-layer and base-rate results, and a full-precision re-run of r20 (23 November 2026; section 2e) | AI assistant, at the author's request | cloud workspace; `src/06_verification`, `results/verification/` |
| Re-run of the corrected r03 and of the recomputation (23 November 2026; section 2f) | the author | author's computer; report in `results/reproduction/20261123_190850/` (r03), recomputation output in the message of commit 3ee2b2e |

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

## 5. Repository history

Until 25 and 28 October 2026 the data files recorded the field and experience band of each expert and
practitioner code and the sector of each practitioner. These were then reduced to panel totals, but the old versions stayed in the
history, where a code could be linked to a person in a small panel. The original repository is therefore
kept unchanged and private as evidence (its GitHub-signed commits date the pre-registration), and this public
repository carries the same history with only those fields removed. `docs/COMMIT_MAP.md` maps every
original commit to its public counterpart. A Git bundle of the original repository is kept by the author
(SHA-256 8a97adaab451b514eea98ff3da50f192d7819761da6b7eff9363e5df6102502e) and can be given to examiners.
