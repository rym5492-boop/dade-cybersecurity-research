# Reproduction report 20261205_143313

- Run by: the first author on his computer (Windows-11-10.0.26300-SP0)
- Started: 2026-12-05T14:33:13
- Python 3.13.17
- UNSW-NB15 labels put back into 24 stored file(s) from the local copy of the dataset and checked (unsw_labels.py restore)
- numpy 2.5.3
- pandas 3.0.5
- sklearn 1.9.1
- scipy 1.18.1
- matplotlib 3.11.2

## Dataset files

| File | Expected SHA-256 | Found | Match |
| --- | --- | --- | --- |
| UNSW_NB15_training-set.csv | bec7dd5ec88dc2a0... | 0ebd9eb06d53ae22... | NO |
| UNSW_NB15_testing-set.csv | 734fe6642edf758f... | 7ec02e7e44d72bd2... | NO |
| KDDTrain+.txt | 1b86d2f957b33082... | 1b86d2f957b33082... | yes |
| KDDTest+.txt | fa46b0935342616a... | fa46b0935342616a... | yes |
| cicids2017_cleaned.csv | (not recorded)... | 0ce5a39edffcde3f... | recorded now |
| balanced_7classes_500000_each.csv | (not recorded)... | e09635e13f7562d0... | recorded now |

## Scripts

| Script | Exit | Seconds | Output comparison |
| --- | --- | --- | --- |
| r01_unsw_detection | 0 | 460 | r01_test_scores.npz: arrays differ: LogisticRegression (largest absolute difference 0.186786); attack_cat (text array, identical stored bytes); r01_unsw_detection.json: 61 values differ, e.g. [('/models/LogisticRegression/validation_at_0.5/attack_recall', 0.9878, 0.9874), ('/models/LogisticRegression/test/val_fpr_1pct/confusion/tn', 36431, 36499), ('/models/LogisticRegression/test/val_fpr_1pct/roc_auc', 0.9559, 0.9561)] |
| r02_calibration | 0 | 111 | r02_calibration.json: identical |
| r03_attack_category_severity | 0 | 58 | r03_attack_category.json: identical; r03_test_predicted_severity.npz: same content (4 arrays; numeric arrays within 1e-9; pred_cat (text array, identical stored bytes), true_cat (text array, identical stored bytes)) |
| r04_ablation_leakage_audit | 0 | 49 | r04_ablation_leakage_audit.json: identical |
| r05_nslkdd_official_split | 0 | 76 | r05_nslkdd.json: 15 values differ, e.g. [('/official_KDDTest+/LogisticRegression/attack_f1', 0.7431, 0.743), ('/random_80_20_inside_KDDTrain+ (paper protocol)/LogisticRegression/attack_precision', 0.9763, 0.9764), ('/official_KDDTest+/LogisticRegression/macro_f1', 0.7538, 0.7537)] |
| r06_ahp_robustness | 0 | 3 | r06_ahp_robustness.json: identical |
| r07_cross_dataset_v2 | 0 | 137 | r07_cross_dataset_v2.json: identical |
| r08_cicids2017_holdout_v2 | 0 | 70 | r08_cicids2017_holdout_v2.json: identical |
| r09_build_scenarios | 0 | 17 | r09_scenarios.csv: same content (30 rows x 24 columns; line endings ignored); r09_scenario_cards_ar.md: same text (line endings ignored) |
| r10_decision_evaluation | 0 | 156 | r10_decisions_stage1.csv: same content (30 rows x 19 columns; line endings ignored); r10_stage1.json: identical; r10_stage2.json: identical; data/scenario_labels_TEMPLATE.csv: same content (120 rows x 4 columns; line endings ignored) |
| r11_unsw_duplicates | 0 | 167 | r11_unsw_duplicates.json: identical |
| r12_dataset_manifest | 0 | 28 | r12_dataset_manifest.json: identical |
| r13_external_panel | 0 | 3 | r13_external_panel.json: identical; data/external_reference_labels.csv: same content (30 rows x 4 columns; line endings ignored) |
| r14_final_checks | 0 | 2 | r14_final_checks.json: identical |
| r15_figures | 0 | 4 | fig4_ahp_weights.png: figure file, not compared (drawn from the compared result files); fig5_decision_differences.png: figure file, not compared (drawn from the compared result files) |
| r16_level_bounds | 0 | 0 | r16_level_bounds.json: identical |
| r17_base_rate_thresholds | 0 | 21 | r17_base_rate_thresholds.json: identical; r17_test_isotonic_scores.npz: same content (3 arrays; numeric arrays within 1e-9; attack_cat (text array, identical stored bytes)) |
| r18_threshold_study | 0 | 1355 | r18_locked_thresholds.json: identical; r18_threshold_study.json: identical; r18_tradeoff_curves.csv: same content (124 rows x 7 columns; line endings ignored) |
| r19_ablation_and_paired | 0 | 270 | r19_ablation_and_paired.json: identical |
| r20_error_propagation | 0 | 501 | r20_error_propagation.json: identical |
| r21_panel_audit | 0 | 3 | r21_panel_audit.json: identical |
| r22_cross_dataset_audit | 0 | 116 | r22_cross_dataset_audit.json: identical |
| r25_decision_sensitivity | 0 | 15 | r25_decision_sensitivity.json: identical |
| r26_ttl_and_label_conflicts | 0 | 9 | r26_ttl_and_label_conflicts.json: identical |

Finished 2026-12-05T15:33:51.

The UNSW-NB15 labels were then removed again from every file under results/ (unsw_labels.py strip); run unsw_labels.py restore before working on the stored results.

## Completeness

- Scripts not run: none
- Scripts that failed: none
- Scripts with an output that could not be compared with a stored one: none
- Expected result files that a script did not rewrite: none
- Stored model-score files missing: none
- Copies in other report folders not present: 0
- Complete run of all 24 scripts, every expected result file rewritten and compared (the figures of r15 are redrawn, not compared; r23, r24, r27 and the helper scripts are not run): yes.

## Agreement with the stored results

A complete run means only that every script ran and that each result file was compared with the stored one; whether the results agree is stated here.

- Scripts run: 24 of 24
- Scripts whose result files all agree with the stored ones (numbers within 1e-9, text and CSV by content): 21
- Scripts with at least one result file that differs from the stored one (details in the table above): r01_unsw_detection, r05_nslkdd_official_split
- Scripts whose figures were redrawn and not compared (drawn from compared result files): r15_figures
- Scripts not assessed here (failed, or an output not compared): none
