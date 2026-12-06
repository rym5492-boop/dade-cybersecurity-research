# DADE: code, data and results (second revision, 30 October to 1 November 2026)

Code and results for the journal manuscript **"From Intrusion Detection to Business Continuity: A Context-Aware Decision Framework for Cyber Incident Prioritization"** (Khalid Khadhear Alenezi and Mohamed Ayari, Northern Border University) and for the MSc thesis
on the same study. In the manuscript and the thesis, DADE (dynamic adaptive decision engine) names the decision rule; both define the
narrow senses in which the rule is called dynamic and adaptive. Table, figure and section numbers in the records
below refer to the manuscript version current when each record was written; `src/04_revision/README.md` maps
the current version.

**Every number in the manuscript comes from the analysis scripts in `src/04_revision` (r01 to r22, r25,
r26; r23 writes the provenance manifest and r24 draws figures) and
their outputs in `results/revision`,** except the group consistency ratio of the September AHP answers
(0.050), which comes from the earlier analysis file `results/ahp_weights_results.json`. The thesis also cites a few values of the earlier analysis (files in `results/`), each named where it is used. The figures and related-work coverage records of the manuscript are made
by `src/05_manuscript`. See `src/04_revision/README.md` for what each script does and the order to run them,
`docs/REPRODUCIBILITY.md` for dataset hashes, the split manifest, the clean-room re-run and who executed what,
`src/06_verification/README.md` for an independent recomputation of the main results from the raw inputs, `docs/PREREGISTRATION_AUDIT.md` for planned versus exploratory analyses, and `docs/COMMIT_MAP.md` for the
original commit identifiers quoted in the thesis and the manuscript. The scripts and results of the earlier
draft (`src/01_*`, `src/02_*`, `src/03_*`, `results/*.json`) are kept unchanged so that every correction can be
audited; the sections further below describe that earlier draft, and some of its practices were corrected in
the revision (see "What changed").

## Forms, licences and citation

From release v2.2.0 the individual coded expert data are withheld pending the ethics determination; see
`data/README.md` for what this release holds and which scripts cannot be rerun from it.

Archived versions on Zenodo: all versions https://doi.org/10.5281/zenodo.23856794 (this DOI always resolves to the latest); v2.0-revision2 (commit 310b029; listed on Zenodo under the version label "revision-2") https://doi.org/10.5281/zenodo.23856795; v2.1-revision3 (commit 3ee2b2e) https://doi.org/10.5281/zenodo.24472918; v2.1.1 (commit bfd4624; supplementary builder, figure files and metadata of 23 November 2026, no result changed) https://doi.org/10.5281/zenodo.24481359; v2.1.2 (commit c09ee8a; documentation of 3 December 2026: journal-neutral wording and a map of the current manuscript version, no result changed) https://doi.org/10.5281/zenodo.24789554 is the version cited by the manuscript and the version that accompanies the MSc thesis.

The full text of every expert judgment form and consent statement (Arabic original with English
translation, thesis Appendix F) is in `docs/forms/`. Code under `src/` is under the MIT licence (`LICENSE`);
results, documentation and forms are under CC BY 4.0 (`LICENSES.md`); the public datasets are not included
and keep their providers' terms. Citation metadata are in `CITATION.cff` and `.zenodo.json`; the steps for an
archived release with a DOI are in `docs/ZENODO_DEPOSIT.md`.

## Data (download and place in `data/` or the repository root)

Step-by-step instructions, file sizes and hashes, the environment and the run commands: `docs/DATA_SETUP.md`.

| Dataset | Official source | Files used | Rows |
| --- | --- | --- | --- |
| NSL-KDD | https://www.unb.ca/cic/datasets/nsl.html | `KDDTrain+.txt`, `KDDTest+.txt` | 125,973 / 22,544 |
| UNSW-NB15 | https://research.unsw.edu.au/projects/unsw-nb15-dataset | `UNSW_NB15_training-set.csv`, `UNSW_NB15_testing-set.csv` | 175,341 / 82,332 |
| CICIDS2017 (cleaned) | https://www.unb.ca/cic/datasets/ids-2017.html; cleaned version on Kaggle `ericanacletoribeiro/cicids2017-cleaned-and-preprocessed` | `cicids2017_cleaned.csv` | 2,520,751 |
| CICIoT2023 (subsample capped at 500,000 rows per class) | https://www.unb.ca/cic/datasets/iotdataset-2023.html; subsample on Kaggle `kibremogesf/kibremoges` | `balanced_7classes_500000_each.csv` | 2,878,962 |

Binary label: NSL-KDD attack = label not `normal`; UNSW-NB15 `label` = 1; CICIDS2017 `Attack Type` not
`Normal Traffic`; CICIoT2023 `MappedLabel` not `Benign`. Identifier and label columns are never used as features.

Notes on the two third-party CIC files (checked 4 December 2026): the cleaned CICIDS2017 file is released on Kaggle
under CC0. According to its provider's notebook (github.com/anacletu/ml-intrusion-detection-cicids2017), the provider
merged the release files; removed duplicate rows, identical and single-valued columns, and rows with missing or
infinite values; grouped the labels into normal traffic and six attack families and removed the Heartbleed and
Infiltration records; dropped five columns nearly perfectly correlated with others; and finally dropped eight columns
that ranked lowest in a Kruskal-Wallis test and a Random Forest importance analysis run with the labels of the whole
file. These eight columns were therefore chosen with the labels of the Bots and Brute Force families that r08
withholds. r27 (added 4 December 2026; run locally on the eight files of the official MachineLearningCSV.zip, MD5
4f83860afbf29cac8163854095bf6cf7, as published by the CIC) merges the files in the provider's order; with the
provider's row treatment its 52 columns are identical to the cleaned file value by value (float32), and seed 42
reproduces every stored value of r08. It then runs r08 with these 52 columns, with the eight label-ranked columns
restored (60), and with all 78 columns, each with seed 42 and seeds 1 to 9 for the sample and the splits. On the
withheld families, with 52 columns: recall at 0.5 at most 0.3%; ROC-AUC 0.890 to 0.964 (median 0.947); recall at
the validation thresholds for 1% / 5% false-positive rates 5.9% to 50.2% (median 22.7%) / 44.0% to 87.2% (median
79.1%). The seed of r08 gave the highest recall at 1% and the highest ROC-AUC of the ten. Under the rule fixed before
the run (same sign in at least 9 of 10 seeds, compared seed by seed), restoring the eight columns gave no consistent
difference at 1% and a small consistent increase at 5% (9 of 10 seeds; median +0.3 points), and all 78 columns gave
no consistent difference. There was thus no sign that the label-based selection favoured r08, although with ten
seeds only a difference present in nearly every seed could be shown. A first version (result
`r27_cicids2017_official_holdout_run1.json`) merged the files alphabetically, which changed the sample, and was
replaced. r27 is not part of reproduce.py. The CICIoT2023 subsample (Kaggle page "Modified CICIoT2023 for AI
Cybersecurity") is released under CC BY-SA 4.0; its page refers to its preprocessing only as "[balancing, smoothing,
etc.]" and does not describe it. Its
Recon, Spoofing, Web-based and Brute Force row counts equal the totals that the dataset paper gives for these categories; how the benign, DDoS, DoS and
Mirai rows were cut to 500,000 is not described. CICIoT2023 records summarize fixed windows of 10 packets (100 for some
attacks) by their means (dataset paper, Section 4), and its `flow_duration` has no documented unit: r07 reads it as
seconds (`CICIOT_DURATION_TO_SECONDS = 1.0`). Read as seconds, its 95th-percentile durations are close to those of
CICIDS2017, but read as milliseconds its median benign duration is close to those of CICIDS2017 and UNSW-NB15 (r22), so
milliseconds cannot be ruled out; r22 reports the transfer results, and since 5 December 2026 the targets' own
scores, with it read as milliseconds or microseconds. The authors' extraction code and the timestamps behind the IAT
column support seconds without proving it (`docs/CICIOT2023_DURATION_UNIT.md`).

Terms of use (as stated by the providers, read 4 December 2026; thesis Table A.1): the four datasets are publicly
available from their providers, but not all under open licences. The CIC allows its datasets (NSL-KDD, CICIDS2017,
CICIoT2023) to be redistributed, republished and mirrored in any form, provided any use cites the dataset and its
paper. UNSW-NB15 is free for academic research; its project page says commercial use should be agreed by the authors,
whereas its UNSWorks record (https://unsworks.unsw.edu.au/items/4dc0e35c-6196-4c9d-945a-c50b981e5955) says commercial
use is strictly prohibited; five papers must be cited. Of the two Kaggle files, the cleaned CICIDS2017 file is
released under CC0 and the CICIoT2023 subsample under CC BY-SA 4.0. This study used all four for academic research
only. The dataset files are not in this repository. Because the UNSW-NB15 terms do not mention redistribution, from the
release after v2.1.2 on the result files no longer hold the UNSW-NB15 labels of the 82,332 test flows that the three
model-score files kept beside the scores (`r01_test_scores.npz`, `r03_test_predicted_severity.npz`,
`r17_test_isotonic_scores.npz` and their copies under `results/reproduction/`), nor those of the 200-flow sample of
the earlier analysis (`results/ablation_sample.csv`, where the label columns and the four columns computed from the
true severity are left empty; and the five illustrative examples in `results/cross_sector_results.json`, removed
because their scores add the true severity and the way they were chosen tells something about the other flows;
release v2.1.2 keeps them). `python src/04_revision/unsw_labels.py restore` puts the arrays back from your own copy
of `UNSW_NB15_testing-set.csv` after checking them against `results/unsw_labels_manifest.json` (the arrays are
byte-identical to those of release v2.1.2); `reproduce.py` does this itself, and `unsw_labels.py strip` removes them
again. `python src/02_dade_engine/01_ablation_study.py` rewrites `results/ablation_sample.csv` byte for byte (it also
rewrites `results/ablation_results.json`, whose weights then differ in the last digit; restore it with `git checkout
results/ablation_results.json`). The
copies in the folders of the earlier re-runs under `results/reproduction/` are therefore no longer the unedited
files; release v2.1.2 holds those. From v2.2.0 the true categories of the 30 test flows on which
the expert scenarios are built (`r09_scenarios.csv`, `r10_decisions_stage1.csv`, `r10_stage2.json`,
`r21_panel_audit.json`, their copies under `results/reproduction/` and the console logs of r09; thesis Table C.5) and the category of the one training row identical
to scenario flow C08 (`results/verification/recompute_decision_layer.json`) are removed as well; `unsw_labels.py restore`
puts the 30 categories back from the user's copy of the dataset (byte for byte, checked) and
`results/unsw_labels_manifest.json` records only their dataset rows. The
archived releases v2.0-revision2 to v2.1.2 hold all these labels (the training-row label from v2.1-revision3 on);
there too they are not covered by CC BY 4.0, although the licence statements of those releases did not say so
(`LICENSES.md`).

## Analyses added after the academic review (6 December 2026; not yet released)

Scripts r28 to r36 in `src/04_revision/` were added after a comprehensive academic review of the thesis. They are
exploratory, use the stored outputs and data files only, refit no model, and replace no result of the primary
analysis. Their outputs are in `results/revision/` and their run records in `results/reproduction/20261206_review_analyses/`
and `results/reproduction/20261206_review_analyses_fix/` (cloud), and `results/reproduction/20261206_042621_author_r28_r36/`
and `20261206_045055_author_r28_r36/` (the author's runs: every value identical, after r35 was changed to write a
file path with forward slashes on Windows too);
`docs/REPRODUCIBILITY.md` (section 2j) lists them. They are
not part of release v2.1.2 and are not run by `reproduce.py`; run each with `python src/04_revision/rNN_*.py` from a
folder where the UNSW-NB15 files can be found.

## Environment and re-runs

Python 3.13.18, NumPy 2.5.3, pandas 3.0.5, scikit-learn 1.9.1, SciPy 1.18.1, Matplotlib 3.11.2
(`requirements-lock.txt`); random seed 42 everywhere (r27 also uses seeds 1 to 9). `python src/04_revision/reproduce.py` checks the dataset
hashes, re-runs every script of r01 to r22, r25 and r26 whose data are present (r23, r24 and r27 are not re-run by it),
compares each result file it writes with the stored one and reports stored result files it did not rewrite (the
figures of r15 are redrawn, not compared), and writes a dated report to `results/reproduction/` that states separately whether the run
was complete and which results differ from the stored ones; with `UNSW_NB15_testing-set.csv` present it puts the removed
UNSW-NB15 labels back first and removes them again at the end (`unsw_labels.py`). Only such logged reports count as evidence of
reproduction: the re-runs the first author reported on 17, 21 and 24 October 2026 left no report and are not
used as evidence. The clean-room re-run of 30 October 2026 and the first author's re-run of 31 October 2026
(report in `results/reproduction/20261031_153220/`, with his output files and a content comparison) are described in
`docs/REPRODUCIBILITY.md`. Scripts r25 and r26 were added after that re-run;
he re-ran them the same evening with identical results (`results/reproduction/20261031_183833/`):
`python src/04_revision/reproduce.py --only=r25_decision_sensitivity,r26_ttl_and_label_conflicts`. His re-run of
5 December 2026 on the version without the UNSW-NB15 labels (`results/reproduction/20261205_030023/`) was complete
(24 of 24 scripts) and agreed with the stored results except Logistic Regression in r01 and r05, which gave exactly the
values of his re-run of 31 October 2026 (`docs/REPRODUCIBILITY.md`, section 2g). He re-ran the final version the same
day (`results/reproduction/20261205_143313/`): complete, with every expected output compared, including the two in
`data/`, and the same agreement (section 2i).

## What changed in the revision (summary)

* Preprocessing is fitted inside a pipeline on the training split only (the earlier draft fitted the label
  encoder on train + test).
* NSL-KDD and UNSW-NB15 are evaluated on their official test files; thresholds and calibrators are chosen on
  validation / calibration splits carved from the training file, never on test data.
* Threat severity is read from a *predicted* attack category; the earlier ablation used the true category (r04).
* The earlier sensitivity and cross-sector analyses drew business-context values at random and are withdrawn.
* Decision quality is evaluated against blinded expert priority labels on 30 scenarios (r09, r10). r10 was
  committed (original a5788aa, public 873c3a7, 17 October 2026) before any label was collected; the 120 labels are in
  `data/scenario_labels.csv` and r10 was run unchanged (21 October 2026).
* A secondary panel of four external practitioners, who took no part in the AHP, labelled all 30 scenarios (r13; compared with DADE and the baselines in r14).
  It was declared in `src/04_revision/PREREG_ADDENDUM_external_panel.md`, committed two minutes after the first external answer
  arrived and before the answers were analysed, so this analysis is reported as secondary (`docs/PREREGISTRATION_AUDIT.md`).

---

# Earlier draft (kept for audit)

> The text below describes the earlier draft of September 2026 and is kept unchanged for audit. Several of its
> practices were withdrawn in the revision (see "What changed" above), and the files at the top level of
> `results/` are outputs of that draft, not of the revised analysis in `results/revision/`.
> Its statement that all datasets are "under their respective open licenses" is not correct for UNSW-NB15; the
> terms of the four datasets are given in the section Data above.

DADE: Dynamic Adaptive Decision Engine — Reproducibility Package
This repository contains the complete, reproducible code pipeline for the paper
"Dynamic Adaptive Decision Engine for Integrating Machine Learning-Based Cyber
Risk Prediction with Business Continuity" (Khalid Khadhear Alenezi, MSc
Cybersecurity, Northern Border University).
This package addresses the reproducibility requirements identified in the
supervisor technical review (Section 3.14): explicit preprocessing, feature
definitions, random seeds, hyperparameters, split protocols, normalization
steps, AHP calculations, and threshold selection are documented below and in
the code itself.
Repository Structure
```
dade-cybersecurity-research/
├── README.md                          <- this file
├── requirements.txt                   <- Python package versions
├── data/
│   └── ahp\_expert\_judgments\_anonymized.json  <- six experts' AHP comparisons + scenario votes (no names)
├── results/                            <- all JSON/CSV output files from every experiment
└── src/
    ├── 01\_predictive\_layer/           <- ML models (NSL-KDD + three modern datasets)
    │   ├── 00\_nsl\_kdd\_preliminary.py            <- Table 1 / Figures 2-4 (re-implementation, see note)
    │   ├── 01\_unsw\_nb15\_experiment.py
    │   ├── 02\_cicids2017\_experiment.py
    │   ├── 02b\_cicids2017\_attack\_family\_holdout.py
    │   ├── 03\_ciciot2023\_experiment.py
    │   ├── 03b\_ciciot2023\_attack\_family\_holdout.py
    │   ├── 04\_probability\_calibration.py
    │   └── 05\_cross\_dataset\_validation.py
    ├── 02\_dade\_engine/                 <- DADE weighting, scoring and validation
    │   ├── 00\_ahp\_expert\_weights.py              <- AHP weights, CR, AIJ, leave-one-out (Section 4.3)
    │   ├── 00b\_dade\_priority\_engine.py           <- Equation (1), thresholds, score-to-action mapping
    │   ├── 01\_ablation\_study.py                  <- Section 5.5 / supervisor note 3.9 (conditions A-D)
    │   ├── 02\_sensitivity\_analysis.py
    │   ├── 03\_cross\_sector\_analysis.py
    │   └── 04\_scenario\_validation.py             <- Table 4 / Section 5.7 (S1, S2, S3 priority scores)
    └── 03\_analysis/                    <- figure-generation scripts
        └── make\_\*.py (7 scripts, one per figure)
```
Data
Due to file size (largest file ~1 GB), raw datasets are not included in
this repository. They must be downloaded separately from their official
sources and placed in `data/`:
Dataset	Official source	Files needed
NSL-KDD	https://www.unb.ca/cic/datasets/nsl.html	`KDDTrain+.txt`
UNSW-NB15	https://research.unsw.edu.au/projects/unsw-nb15-dataset	`UNSW\_NB15\_training-set.csv`, `UNSW\_NB15\_testing-set.csv`
CICIDS2017 (cleaned)	Kaggle: `ericanacletoribeiro/cicids2017-cleaned-and-preprocessed`	`cicids2017\_cleaned.csv`
CICIoT2023 (balanced sample)	Kaggle: `kibremogesf/kibremoges`	`balanced\_7classes\_500000\_each.csv`
All datasets are publicly available under their respective open licenses
(see each source for citation requirements).
Environment
```
Python 3.11+
pandas==2.x
numpy==1.26+
scikit-learn==1.8+
matplotlib==3.x
```
Install with: `pip install -r requirements.txt`
Reproducibility Details (per supervisor Section 3.14)
Preprocessing (all datasets)
Categorical features (protocol, service, state/flag) encoded with `LabelEncoder`,
fit jointly on train+test to avoid unseen-category errors at inference time.
Numeric features standardized with `StandardScaler` (fit on training data only,
applied to test data — never fit on test data).
Missing/infinite values: none found in any of the four datasets after using
their official "cleaned" distributions (verified via `isnull().sum()` and
explicit infinity checks; see inline comments in each script).
Random seeds
All scripts fix `random\_state=42` (scikit-learn) and `np.random.seed(42)` /
`np.random.RandomState(42)` wherever stochastic sampling occurs, to ensure
exact reproducibility of splits, model initialization, and illustrative
sampling.
Train/test split protocol
UNSW-NB15: uses the dataset's official pre-defined train/test split
(not a random resplit), since this is the split most comparable to prior
literature and reveals genuine distribution shift (see Section 5.1 of the
paper).
NSL-KDD, CICIDS2017, CICIoT2023: 80/20 stratified random split
(`train\_test\_split`, `stratify=y`, `random\_state=42`), disclosed as a
limitation relative to grouped/temporal splitting (Section 5.3).
CICIDS2017 and CICIoT2023: due to compute-environment memory limits, a
stratified subsample of 400,000 records (from ~2.5–2.9 million) is used;
this is disclosed explicitly in-code and in the paper.
Hyperparameters
Random Forest: `n\_estimators=100–200`, `max\_depth=12–20` (dataset-dependent
for memory feasibility; exact value stated at the top of each script),
`random\_state=42`.
HistGradientBoostingClassifier: `max\_iter=100`, `random\_state=42` (default
scikit-learn regularization otherwise).
Logistic Regression (baseline): `max\_iter=500–1000`, `random\_state=42`.
5-fold `StratifiedKFold` (`shuffle=True`, `random\_state=42`) used for all
cross-validation reported in the paper.
DADE Priority Score calculation (Equation 1)
```
PS = w1\*TS + w2\*AC + w3\*BI + w4\*HI + w5\*RTO + w6\*RPO + w7\*MLS
```
`MLS`: real predicted probability of the attack class from the trained
Random Forest (`predict\_proba`).
`TS` (Threat Severity): derived independently of MLS, from an
attack-category severity taxonomy (DoS/Probe/R2L/U2R convention for
NSL-KDD; dataset-native `attack\_cat`/`MappedLabel` for UNSW-NB15/CICIoT2023).
See `02\_dade\_engine/01\_ablation\_study.py` for the exact `SEVERITY\_MAP`.
`AC, BI, HI, RTO, RPO`: illustrative representative values (uniform random,
fixed seed) pending real organizational data or expert elicitation — this
is disclosed as a limitation throughout the paper (Sections 5.3, 5.4).
Baseline weights: equal (`1/7` each) unless a specific AHP-informed
sector profile is being tested (see `03\_cross\_sector\_analysis.py` for the
Healthcare/Finance illustrative weight vectors and their derivation
rationale).
Threshold selection (Priority Level mapping)
High: PS >= 0.66
Medium: 0.33 <= PS < 0.66
Low: PS < 0.33
These thresholds are provisional (evenly spaced terciles), pending the
expert-based validation described in the paper's Section 4.4. Sensitivity
of these exact threshold values is tested in
`02\_dade\_engine/02\_sensitivity\_analysis.py`.
Evaluation metrics
Accuracy, Precision, Recall, F1-score, ROC-AUC, PR-AUC (average precision),
False Positive Rate, Brier score, Expected Calibration Error (ECE, 10
equal-width bins), and Cohen's Kappa (for ablation agreement) are all
computed via standard `scikit-learn.metrics` functions; see each script for
exact function calls.
How to Reproduce a Result
Example — reproducing the UNSW-NB15 predictive-layer results (Table 1-equivalent
for UNSW-NB15, Section 5.1 discussion):
```bash
cd src/01\_predictive\_layer
python 01\_unsw\_nb15\_experiment.py
```
Output: printed metrics table + `unsw\_results.json` (already provided in
`results/` for reference without re-running).
Citation
If you use this code, please cite the associated paper (full citation to be
finalized upon publication).
Contact
Khalid Khadhear Alenezi — st202506139@stu.nbu.edu.sa

AHP expert weighting (Section 4.3)
`src/02\_dade\_engine/00\_ahp\_expert\_weights.py` reads `data/ahp\_expert\_judgments\_anonymized.json`
(six experts, 21 pairwise comparisons each, collected with a two-part online instrument).
Slider responses (1-9, 5 = equal) are mapped to Saaty intensities {1, 3, 5, 7, 9}; individual
weights use the row geometric-mean method; consistency uses CR = CI / RI with RI(7) = 1.32 and an
acceptance threshold of CR <= 0.10 fixed before analysis. All six matrices are aggregated with
AIJ (element-wise geometric mean). Output (`results/ahp\_weights\_results.json`) reproduces the
paper exactly: group CR = 0.0495; TS 0.262, BI 0.211, AC 0.189, MLS 0.131, RTO 0.083, RPO 0.077,
HI 0.048. The script also reports leave-one-expert-out stability and inter-expert agreement on
the validation scenarios. Participant names and affiliations are not included.
Ablation study, condition (D) (Section 5.5, supervisor note 3.9)
`src/02\_dade\_engine/01\_ablation\_study.py` compares four decision conditions on the same
n=200 UNSW-NB15 test sample: (A) ML-only, (B) business-context-only, (C) equal-weight DADE,
and (D) expert-weighted DADE, which scores the same seven criteria with the real AHP group
weights from `results/ahp\_weights\_results.json` (Section 4.3) instead of the 1/7 equal-weight
baseline. Condition (D) was previously deferred pending expert elicitation; it is now
implemented now that the AHP weights are available. Run `00\_ahp\_expert\_weights.py` first so
`results/ahp\_weights\_results.json` exists, then run `01\_ablation\_study.py`; the script prints
and saves accuracy/F1/Cohen's kappa for all four conditions plus all pairwise agreement rates
(including A-D, B-D, C-D), and `03\_analysis/make\_ablation\_chart.py` regenerates Figure 10 with
all conditions present in `results/ablation\_results.json`.
Illustrative calculations (Tables 2 and 4)
Tables 2 and 4 are illustrative applications of Equation (1) to example inputs.
`src/02\_dade\_engine/00b\_dade\_priority\_engine.py` implements the scoring engine used for them
(normalized criteria, equal or AHP weights, thresholds High >= 0.66 and Low < 0.33, and the
score-to-action mapping), so any input vector can be scored reproducibly.
NSL-KDD preliminary experiment (Table 1, Figures 2-4)
`src/01\_predictive\_layer/00\_nsl\_kdd\_preliminary.py` re-implements the preliminary NSL-KDD run
from the protocol stated in the paper (binary labels, label-encoded categorical features,
standardization, stratified 80/20 split, random_state = 42, 5-fold CV). With scikit-learn 1.8
it reproduces Table 1 within 0.3 percentage points (Random Forest 0.9990 vs. 0.9992, Decision
Tree 0.9977 vs. 0.9979, Logistic Regression 0.9520 vs. 0.9548) and the same two most important
features (src_bytes, dst_bytes). XGBoost requires `pip install xgboost`.
