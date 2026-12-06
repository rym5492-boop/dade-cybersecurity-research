# Revision experiments (response to the supervisor review, October 2026)

These scripts replace the analyses the review flagged. The original scripts in
`src/01_predictive_layer` and `src/02_dade_engine` are kept unchanged so every
change can be audited. All outputs go to `results/revision/`.

Run each script from `src/04_revision` (or all of them with `python src/04_revision/reproduce.py` from the
repository root), with the dataset files in the root or in `data/`.

The thesis lists the same scripts and their main output files in Appendix E (Table E.2).

| Script | Review item | Runs where | What it fixes |
| --- | --- | --- | --- |
| `r01_unsw_detection.py` | 3.1 | anywhere (UNSW-NB15) | Pipeline fitted on training data only; thresholds chosen on validation; prevalence, majority baseline, balanced accuracy, macro-F1, MCC, FPR, confusion counts, per-category recall; leakage-free CV-vs-test gap |
| `r02_calibration.py` | 3.1 | anywhere (UNSW-NB15) | Calibrator fitted on a disjoint split; sigmoid vs isotonic; ECE with bootstrap CI; reliability table; prevalence shift with prior correction |
| `r03_attack_category_severity.py` | Critical 1 | anywhere (UNSW-NB15) | Threat Severity predicted from a category classifier trained on training data only; severity error reported |
| `r04_ablation_leakage_audit.py` | Critical 1 | anywhere (UNSW-NB15) | Reproduces the published ablation exactly, then swaps only Threat Severity (oracle / predicted / none) |
| `r05_nslkdd_official_split.py` | Section 4, abstract | anywhere (NSL-KDD) | Official KDDTrain+/KDDTest+ split next to the paper's random split |
| `r06_ahp_robustness.py` | Critical 4, 3.3 | anywhere (expert data in `data/`) | CR by two estimators, straight-lining flag, five aggregation variants, expert-bootstrap CIs and rank probabilities |
| `r07_cross_dataset_v2.py` | 3.1 | **your machine** (needs CICIDS2017 and CICIoT2023) | Held-out diagonal, unit and semantic harmonisation, prevalence and majority baseline, two adaptation tests |
| `r08_cicids2017_holdout_v2.py` | 3.1 | **your machine** (needs CICIDS2017) | Thresholds chosen on validation for unseen-family evaluation |
| `r09_build_scenarios.py` | 3.2, Critical 4/5 | anywhere (UNSW-NB15, needs r03) | 30 balanced hypothetical scenarios anchored on real test flows; forms A/B/C |
| `r10_decision_evaluation.py` | 3.2, Critical 4/5 | anywhere (needs r09; stage 2 needs `data/scenario_labels.csv`) | Pre-registered decision evaluation: DADE vs ML-only, equal-weight, BIA-only, severity x impact and ML x impact baselines; results by sector and traffic type, failure cases; monotonicity and weight/threshold stability; Krippendorff's alpha, leave-one-expert-out comparison, asymmetric cost, paired cluster bootstrap |
| `r11_unsw_duplicates.py` | 3.1 | anywhere (UNSW-NB15) | Duplicate and train-test overlap audit; CV with duplicate-grouped folds; test metrics on rows unseen in training |
| `r12_dataset_manifest.py` | 3.1, Week-2 gate | anywhere for NSL-KDD/UNSW-NB15; **your machine** for the CIC files | Rows, attack share and label counts of every dataset file (Table 4) |
| `r13_external_panel.py` | 3.2 (independent validation) | anywhere (needs `data/external_panel_labels.csv`) | Secondary analysis declared in `PREREG_ADDENDUM_external_panel.md`: Krippendorff's alpha among four external raters, majority reference label per scenario, sensitivity checks |
| `r14_final_checks.py` | Critical 4, 3.2 | anywhere (needs r09, r10 stage 1, r13 and `data/scenario_labels.csv`) | Checks declared before the final run, kept out of r10 so r10 stays unchanged: CR of every expert before and after the October revisions, leave-one-expert-out without E3's AHP answers, external panel item 3 (DADE and baselines vs the external reference), exploratory panel-vs-external agreement |
| `r15_figures.py` | Figures 4–5 | anywhere (needs r06 and r10 stage 2 outputs) | Draws Figure 4 (group AHP weights with bootstrap intervals, with and without E3) and Figure 5 (difference between DADE and each baseline in quadratic κ and mean cost, with 95% intervals) from the result files; computes nothing new |
| `r16_level_bounds.py` | Thesis §4.4 (not in the paper) | anywhere (expert data in `data/`) | Analytic check, no new experiment: lowest and highest DPS and level attainable on each BIA profile P1–P6 under the fixed cut-offs (MLS and TS at 0, and MLS = 1 with TS = 0.95), with the AHP weights of all six experts and with equal weights |
| `r17_base_rate_thresholds.py` | Review 30 Oct, P0-2 | anywhere (UNSW-NB15) | Base-rate correction made explicit: equivalent threshold, TP/FP/FN/TN per prevalence, oracle vs EM-estimated vs misspecified prior, validation-chosen threshold; ranking unchanged |
| `r18_threshold_study.py` | P0-5 | anywhere (expert and external labels) | Fixed, cost-tuned, High-recall-constrained and nested-selected cut-offs evaluated on held-out scenarios (leave-one-form-out; grouped 5-fold x 100); thresholds locked before scoring the external practitioners; trade-off curves |
| `r19_ablation_and_paired.py` | P0-4/5, evidence items 3-4 | anywhere | Paired clustered comparisons with High recall, escalation and cost by criticality; confusion matrices; removal of each criterion, of the BIA block and of the detector inputs; equal weights; weight aggregation variants |
| `r20_error_propagation.py` | Experiments | anywhere (UNSW-NB15; needs r03, r17, and the testing file to restore their labels with `unsw_labels.py`) | Monte Carlo propagation of detector and BIA uncertainty into the decisions of DADE and B1-B5 |
| `r21_panel_audit.py` | P0-4, evidence item 5 | anywhere | Per-rater variability, pairwise agreement, per-scenario consensus uncertainty, consensus-rule sensitivity, expert vs practitioner panels, effective sample size |
| `r22_cross_dataset_audit.py` | P0-7 | **your machine** for the CIC parts | Subsets of the stored transfer results; feature distributions by dataset; sensitivity to byte features, CICIoT2023 duration unit and forward-only bytes; adaptation rows disjoint from evaluation rows; since 5 Dec 2026 the targets' own scores under each duration unit |
| `ciciot_iat_check.py` | Data check, 5 Dec 2026 | **your machine** (`balanced_7classes_500000_each.csv`) | Reads the timestamps behind the CICIoT2023 IAT column as Unix seconds, by class (`docs/CICIOT2023_DURATION_UNIT.md`); not run by reproduce.py |
| `r25_decision_sensitivity.py` | Further review, 31 Oct | anywhere | Exploratory: cost-matrix variants, two-way (scenario and expert) bootstrap, and the effect of correcting the scenario MLS to deployment priors on every rule's decisions |
| `r26_ttl_and_label_conflicts.py` | Further review, 31 Oct | UNSW-NB15 files | Exploratory: HGB without the TTL features, TTL-only tree, and label conflicts between identical training and test rows |
| `r27_cicids2017_official_holdout.py` | Data check, 4 Dec 2026 | **your machine** (official CICIDS2017 MachineLearningCVE files; `cicids2017_cleaned.csv` for the check) | Exploratory: r08 on the official release, files merged in the provider's order; value-by-value check against the cleaned file; 52, 60 and 78 columns, ten seeds each; released rows with all columns; not in reproduce.py |
| `r28_external_panel_intervals.py` | Academic review, 6 Dec 2026 (A1) | stored outputs, `data/` | Exploratory: bootstrap intervals (scenario and two-way) for the comparisons against the four external practitioners |
| `r29_h1_inference.py` | Academic review, 6 Dec 2026 (A2, A3) | stored outputs, `data/` | Exploratory: H1 with experts and scenarios resampled; Bonferroni for 5 and for 20 comparisons; each expert left out; best in-sample cut-offs |
| `r30_alert_load_and_detector_part.py` | Academic review, 6 Dec 2026 (A4, A6) | UNSW-NB15 test file, stored scores | Exploratory: DADE levels of all test-file alerts per profile at 0.5 and at r17's validation threshold; ROC-AUC among alerts |
| `r31_scenario_mls_calibration.py` | Academic review, 6 Dec 2026 (A5) | UNSW-NB15 test file, stored scores | Exploratory: observed attack share at each scenario score; scenario scores corrected to attack shares of 10%, 5% and 1% |
| `r32_criteria_and_weights_sensitivity.py` | Academic review, 6 Dec 2026 (A7) | `data/`, stored outputs | Exploratory: RTO and RPO removed; rank-order-centroid and rank-sum weights; the literal September scale key |
| `r33_label_quality.py` | Academic review, 6 Dec 2026 (A8) | `data/` | Exploratory: effect of position in the form; comparisons without E3's labels |
| `r34_alert_level_checks.py` | Academic review, 6 Dec 2026 (A9) | UNSW-NB15 files, stored outputs | Exploratory: category and severity error on alerts; redraws kept to alerts and to the confidence band; overlap of FIT, VAL, CAL and test rows |
| `r35_ciciot2023_family_holdout_report.py` | Academic review, 6 Dec 2026 (A10) | stored result | Report of the stored CICIoT2023 family hold-out, checked from its confusion matrices; no new computation |
| `r36_feedback_round_check.py` | Academic review, 6 Dec 2026 (A7) | `data/` | Exploratory: each suggested value of the October feedback round against the most consistent value; fewest changes reaching CR 0.10 |
| `run_review_analyses.py` | Author's run, 6 Dec 2026 | **your machine** (UNSW-NB15 files in `data/`) | Runs r28 to r36 (twice by default), compares each output with the stored one, puts the stored files back, and writes a report under `results/reproduction/`; not part of `reproduce.py` |
| `r23_provenance_manifest.py` | P0-6 | anywhere | SHA-256 of the dataset files, FIT/VAL/CAL row ids, scenario test rows, versions |
| `r24_figures_revision2.py` | Figures 6-9 | anywhere | Workflow, threshold trade-off, ablation and error-propagation figures from the result files |
| `reproduce.py` | P0-6 | your machine | Runs r01 to r22, r25 and r26 when their data are present (not r23, r24, r27 or the helper scripts), checks dataset hashes, compares every file a script writes with the stored one and reports stored result files it did not rewrite (the figures of r15 are redrawn, not compared); writes a dated report that states separately whether the run was complete and which results differ from the stored ones |
| `compare_outputs.py` | P0-6 | anywhere | Compares two result folders by content (JSON values, parsed CSV, NPZ arrays, text without line endings); used by reproduce.py |
| `hash_line_endings.py` | P0-6 | anywhere | SHA-256 of a file as stored, with LF and with CRLF line endings |
| `unsw_labels.py` | Dataset terms, 4 Dec 2026 | **your machine** (`UNSW_NB15_testing-set.csv`; `check` needs no data) | Removes the UNSW-NB15 labels of the test flows from the three model-score files, `results/ablation_sample.csv` and the examples in `results/cross_sector_results.json` (`strip`), puts them back into the model-score files from your copy of the dataset after checking them against `results/unsw_labels_manifest.json` (`restore`), and fails if it finds a label outside the pinned exceptions, looking at field names and values in `results/`, `data/`, `docs/` and the top-level text files (with `--data`, also comparing with the dataset) (`check`; what it does not cover is listed in its docstring); reads NPZ files without running pickled code; called by reproduce.py |
| `label_timing.py` | Thesis §3.4 and Table 3.8 (added 4 Nov 2026) | anywhere (needs only `data/`) | Minutes between each expert's October AHP revision and the same expert's scenario labels, from `data/label_intervals.csv` (the submission times are not published, `docs/REDACTION.md`; they were checked against the revision log on 4 November 2026) |
| `ahp_min_changes.py` | Thesis §3.4 (added 4 Nov 2026) | anywhere (needs only `data/`) | Fewest changed pairs that would have brought one expert's September AHP answers to CR ≤ 0.10 (thesis Section 3.4); its output is not in the public release because it describes one expert's answers |

Order: as in `reproduce.py`: r01 to r22, then r25 and r26. r04 needs r03; r10 needs r09; r14 needs r09, r10 and
r13; r20 needs r03 and r17. r07, r08, r12 and the CIC parts of r22 run on the machine that holds the CIC datasets.
r15 and r24 only draw figures and r23 only writes the provenance manifest, so they can run last.

Data integrity: the UNSW-NB15 files used to produce `results/revision` have the official sizes
(175,341 / 82,332 rows) and category counts, and re-running the original
`src/02_dade_engine/01_ablation_study.py` on them reproduces the published ablation numbers exactly.

## Where each number of the manuscript comes from

### Current manuscript version (3 December 2026)

| Manuscript item | Script | Output file |
| --- | --- | --- |
| Section 2 (coverage search of the related work) | `src/05_manuscript/crossref_coverage_search.py`, `coverage_screening.py` | `results/manuscript/` |
| Table 1 (decision inputs, normalization, group weights) | r06; normalizations in `common.py` | r06_ahp_robustness.json |
| Table 2 (hypothetical service profiles) | r09 | r09_scenarios.csv |
| Section 3.5 (protocol chronology, planned and exploratory analyses) | none | `docs/PREREGISTRATION_AUDIT.md` |
| Table 3, Figure 2 (decision quality against 120 expert labels; DADE minus each baseline) | r10 (stage 2); escalation rates r19; other cost matrices and two-way bootstrap r25 | r10_stage2.json, r19_ablation_and_paired.json, r25_decision_sensitivity.json |
| Section 4.1 (consensus errors, criticality, attainable levels) | r19, r16 | r19_ablation_and_paired.json, r16_level_bounds.json |
| Table 4, Figure 3 (thresholds on held-out scenarios; external practitioners) | r18; external panel r13, r14 | r18_threshold_study.json, r18_locked_thresholds.json, r18_tradeoff_curves.csv, r13_external_panel.json, r14_final_checks.json |
| Section 4.2 (practitioner agreement, panel comparison) | r13, r14, r21 | r13_external_panel.json, r14_final_checks.json, r21_panel_audit.json |
| Figure 4, Figure 5, Section 4.3 (ablations, weights, uncertainty propagation, label audit, leakage audit) | r19, r06, r20, r21, r04 | r19_ablation_and_paired.json, r06_ahp_robustness.json, r20_error_propagation.json, r21_panel_audit.json, r04_ablation_leakage_audit.json |
| Section 4.4 (official splits, duplicates, TTL features, predicted category, unseen families) | r05, r01, r11, r26, r03, r08 | r05_nslkdd.json, r01_unsw_detection.json, r11_unsw_duplicates.json, r26_ttl_and_label_conflicts.json, r03_attack_category.json, r08_cicids2017_holdout_v2.json |
| Figure 6 (transfer between datasets) | r07, r22 | r07_cross_dataset_v2.json, r22_cross_dataset_audit.json |
| Figure 7, Section 4.4 (calibration and base rate) | r02, r17, r25 | r02_calibration.json, r17_base_rate_thresholds.json, r25_decision_sensitivity.json |

In this version, Figures 1 to 5 are figures 1 to 5 of `results/manuscript/figures/`, and Figures 6 and 7 are its figures 7 and 8; its figure 6 (error propagation) is not used.

### Manuscript version of 4 November 2026

The table follows the numbering of the manuscript version of 4 November 2026. The map for the version of
24 October 2026 is in the archived release (commit 310b029). Files are in `results/revision/` unless a path is given.

| Manuscript item | Script | Output file |
| --- | --- | --- |
| Table 1, Supplementary Tables S1 and S2 (related work, coverage search) | `src/05_manuscript/crossref_coverage_search.py`, `coverage_screening.py`, `build_supplementary.py` | `results/manuscript/crossref_coverage_search_2026-10-30.json`, `results/manuscript/coverage_screening_2026-10-30.csv` |
| Table 2 (group AHP weights) | r06 | r06_ahp_robustness.json |
| Table 3, §4.1 (datasets, partitions, hash prefixes) | r12, r23; partitions from r01, r05, r07 and r08 | r12_dataset_manifest.json, r23_provenance_manifest.json, splits/ |
| Table 4, §4.1 (BIA profiles and scenarios) | r09 | r09_scenarios.csv, r09_scenario_cards_ar.md |
| Table 5, §4.9 (planned and exploratory analyses) | none | `docs/PREREGISTRATION_AUDIT.md` |
| §4.10 (execution record) | reproduce.py | `results/reproduction/` |
| Table 6, Fig. 2, §5.1 (primary comparison) | r10 (stage 2); escalation rates r19; other cost matrices and two-way bootstrap r25 | r10_stage2.json, r19_ablation_and_paired.json, r25_decision_sensitivity.json |
| Tables 7 and 8, §5.2 (scenario-level confusion, criticality) | r19; attainable levels r16 | r19_ablation_and_paired.json, r16_level_bounds.json |
| Table 9, Fig. 3, §5.3 (thresholds on held-out scenarios and independent raters) | r18 | r18_threshold_study.json, r18_locked_thresholds.json, r18_tradeoff_curves.csv |
| Figs. 4 and 5, §5.4 (ablations, weights) | r19 (ablations, equal weights, aggregation); r06 (weights) | r19_ablation_and_paired.json, r06_ahp_robustness.json |
| Fig. 6, §5.5 (propagation of detector and BIA uncertainty) | r20 | r20_error_propagation.json |
| §5.6 (label reference) | r21 | r21_panel_audit.json |
| §5.7 (external practitioners) | r13, r14, r21 | r13_external_panel.json, r14_final_checks.json, r21_panel_audit.json |
| §5.8, Supplementary Table S10 (leakage audit of the earlier result) | r04 | r04_ablation_leakage_audit.json |
| §6.1 (official splits, duplicates, TTL features, predicted category) | r05, r01, r11, r26, r03 | r05_nslkdd.json, r01_unsw_detection.json, r11_unsw_duplicates.json, r26_ttl_and_label_conflicts.json, r03_attack_category.json |
| §6.2 (unseen attack families) | r08 | r08_cicids2017_holdout_v2.json |
| Fig. 7, §6.3 (transfer between datasets) | r07, r22 | r07_cross_dataset_v2.json, r22_cross_dataset_audit.json |
| Table 10, Fig. 8, §6.4 (calibration and base rate) | r02, r17, r25 | r02_calibration.json, r17_base_rate_thresholds.json, r25_decision_sensitivity.json |
| Thesis §4.4 (bounds on the level of each BIA profile) | r16 | r16_level_bounds.json |
| Thesis §3.4 and Table 3.8 (labels 4 to 41 minutes after the AHP revision) | label_timing.py | label_timing.json |
| Thesis §3.4 (E5 would have needed at least eight changes) | ahp_min_changes.py | ahp_min_changes_E5.json |

Figs. 1 to 8 of the manuscript are written by `src/05_manuscript/make_figures.py` (to `results/manuscript/figures`):
Figs. 1, 3, 4 and 6 are copies of the figures drawn by r24, and Figs. 2, 5, 7 and 8 are drawn there from r10, r06,
r07 and r02. The supplementary tables are built by `src/05_manuscript/build_supplementary.py`, which names the
source file under each table.

All AHP revision answers arrived (E1, E2, E6 targeted pairs; E3, E5 full repeat). They are in
`data/ahp_expert_judgments_anonymized.json` (`pairwise_responses`; the September answers are kept in
`pairwise_responses_original_sept2026`, with a `revision_log`). r06, r10, r13 and r14 were then run on
20–21 October 2026; r10 is unchanged since commit a5788aa of the original repository (public copy 873c3a7).

## When the expert scenario answers arrive (step-by-step; done 21 Oct 2026)

1. In Tally, open each expert's personal scenario form → Submissions → Download CSV. There are six
   forms, one per expert, each holding two of the scenario sets A, B and C as fixed in the protocol
   (E1 and E4: A and B; E2 and E5: B and C; E3 and E6: C and A).
2. Give the six CSV files to the assistant (or do it by hand): they are converted into
   `data/scenario_labels.csv` with columns `expert_id, form, scenario_id, label`, following
   `data/scenario_labels_TEMPLATE.csv`. Labels may be written as High/Medium/Low or مرتفع/متوسط/منخفض.
   Each expert's anonymous ID (E1–E6) must match the ID used in `data/ahp_expert_judgments_anonymized.json`.
3. Run `python r10_decision_evaluation.py` from `src/04_revision`. Stage 2 runs automatically and writes
   `results/revision/r10_stage2.json`.
4. If the revised AHP answers (E1, E2, E6 targeted; E3, E5 full repeat) have arrived, update `data/ahp_expert_judgments_anonymized.json`
   first, then re-run `r06_ahp_robustness.py` and `r10_decision_evaluation.py`.
5. Copy the numbers into Table 13, the abstract and Section 6.4 of the manuscript, replacing every [PENDING].
   Do not edit `r10_decision_evaluation.py` after the labels arrive; any extra analysis goes in a new file
   and is reported as exploratory.

### Decision log — E3 AHP re-elicitation (2026-10-18, revised 2026-10-20)
- One expert's original answers allowed no weights, and the same expert's repeat (18 October 2026) was inconsistent (CR > 0.10) with a same-side response pattern; the individual answers are not in the public release (thesis Section 3.4).
- 18 Oct: E3 was first marked for exclusion. **20 Oct: that decision is withdrawn.** The rule fixed in Section 4.6 before any answer was received is that revised answers replace the originals. Excluding E3 alone would also treat E3 differently from another expert whose slightly inconsistent original answers are kept.
- Primary analysis: E3's repeat replaces the original, as the rule requires. Sensitivity: the variant without E3 (in r06 as "AIJ_consistent_only" / "AIJ_excluding_most_inconsistent [E3]", and in r14 for the leave-one-expert-out decisions).
- Effect, checked on 20 Oct with E1 and E6 revised and E2 and E5 original: DADE gives the same level for all 30 scenarios with or without E3; under leave-one-expert-out, 1 of 120 decisions differs.
- Final check (21 Oct, all answers in): without E3, 2 of 30 group decisions (A10, C05) and 3 of 120 leave-one-expert-out decisions differ (r14).
- Experts who were shown suggested values accepted them; because the suggestions were shown, their new consistency partly reflects the feedback; the thesis says so.
- E3's scenario labels are a separate task and are kept.
