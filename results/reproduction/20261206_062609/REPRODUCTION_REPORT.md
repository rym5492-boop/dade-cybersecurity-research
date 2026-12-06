# Reproduction report 20261206_062609

- Run by: the first author on his computer (Windows-11-10.0.26300-SP0)
- Started: 2026-12-06T06:26:09
- Python 3.14.7
- UNSW-NB15 labels not put back (UNSW_NB15_testing-set.csv missing); r20 is skipped
- numpy 2.5.3
- pandas 3.0.5
- sklearn 1.9.1
- scipy 1.18.1
- matplotlib 3.11.2

## Dataset files

| File | Expected SHA-256 | Found | Match |
| --- | --- | --- | --- |
| UNSW_NB15_training-set.csv | bec7dd5ec88dc2a0... | missing | |
| UNSW_NB15_testing-set.csv | 734fe6642edf758f... | missing | |
| KDDTrain+.txt | 1b86d2f957b33082... | missing | |
| KDDTest+.txt | fa46b0935342616a... | missing | |
| cicids2017_cleaned.csv | 0ce5a39edffcde3f... | 0ce5a39edffcde3f... | yes |
| balanced_7classes_500000_each.csv | e09635e13f7562d0... | e09635e13f7562d0... | yes |

## Scripts

| Script | Exit | Seconds | Output comparison |
| --- | --- | --- | --- |
| r06_ahp_robustness | 0 | 3 | r06_ahp_robustness.json: identical |

Finished 2026-12-06T06:26:17.

1 rewritten result file(s) kept in outputs/ of this folder; the stored files were put back unchanged.

## Completeness

- Scripts not run: r01_unsw_detection (not selected), r02_calibration (not selected), r03_attack_category_severity (not selected), r04_ablation_leakage_audit (not selected), r05_nslkdd_official_split (not selected), r07_cross_dataset_v2 (not selected), r08_cicids2017_holdout_v2 (not selected), r09_build_scenarios (not selected), r10_decision_evaluation (not selected), r11_unsw_duplicates (not selected), r12_dataset_manifest (not selected), r13_external_panel (not selected), r14_final_checks (not selected), r15_figures (not selected), r16_level_bounds (not selected), r17_base_rate_thresholds (not selected), r18_threshold_study (not selected), r19_ablation_and_paired (not selected), r20_error_propagation (not selected), r21_panel_audit (not selected), r22_cross_dataset_audit (not selected), r25_decision_sensitivity (not selected), r26_ttl_and_label_conflicts (not selected)
- Scripts that failed: none
- Scripts with an output that could not be compared with a stored one: none
- Expected result files that a script did not rewrite: none
- Stored model-score files missing: none
- Copies in other report folders not present: 0
- Complete run of all 24 scripts, every expected result file rewritten and compared (the figures of r15 are redrawn, not compared; r23, r24, r27 and the helper scripts are not run): no.

## Agreement with the stored results

A complete run means only that every script ran and that each result file was compared with the stored one; whether the results agree is stated here.

- Scripts run: 1 of 24
- Scripts whose result files all agree with the stored ones (numbers within 1e-9, text and CSV by content): 1
- Scripts with at least one result file that differs from the stored one (details in the table above): none
- Scripts whose figures were redrawn and not compared (drawn from compared result files): none
- Scripts not assessed here (failed, or an output not compared): none
