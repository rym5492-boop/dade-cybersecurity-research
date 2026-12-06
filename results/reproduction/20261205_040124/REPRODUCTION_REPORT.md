# Reproduction report 20261205_040124

- Run by: the first author on his computer (Windows-11-10.0.26200-SP0)
- Started: 2026-12-05T04:01:24
- Python 3.13.17
- UNSW-NB15 labels put back into 27 stored file(s) from the local copy of the dataset and checked (unsw_labels.py restore)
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
| r22_cross_dataset_audit | 0 | 190 | r22_cross_dataset_audit.json: 2 values differ, e.g. [('/sensitivity/V2_CICIoT_duration_us/CICIDS2017 -> CICIoT2023/roc_auc', 0.4253, 0.4256), ('/own_score_by_duration_unit/how', 'MISSING', 'balanced accuracy of each dataset on its own held-out 30% (as the diagonal of r07), with the CICIoT2023 duration read as seconds (V0, must equal r07), milliseconds and microseconds; the unit changes which durations are clipped at 1e-6 s before bytes_per_s is computed, so the CICIoT2023 score can change')] |

Finished 2026-12-05T04:04:38.

The UNSW-NB15 labels were then removed again from every file under results/ (unsw_labels.py strip); run unsw_labels.py restore before working on the stored results.

## Completeness

- Scripts not run: r01_unsw_detection (not selected), r02_calibration (not selected), r03_attack_category_severity (not selected), r04_ablation_leakage_audit (not selected), r05_nslkdd_official_split (not selected), r06_ahp_robustness (not selected), r07_cross_dataset_v2 (not selected), r08_cicids2017_holdout_v2 (not selected), r09_build_scenarios (not selected), r10_decision_evaluation (not selected), r11_unsw_duplicates (not selected), r12_dataset_manifest (not selected), r13_external_panel (not selected), r14_final_checks (not selected), r15_figures (not selected), r16_level_bounds (not selected), r17_base_rate_thresholds (not selected), r18_threshold_study (not selected), r19_ablation_and_paired (not selected), r20_error_propagation (not selected), r21_panel_audit (not selected), r25_decision_sensitivity (not selected), r26_ttl_and_label_conflicts (not selected)
- Scripts that failed: none
- Scripts with an output that could not be compared with a stored one: none
- Stored model-score files missing: none
- Copies in other report folders not present: 0
- Complete run of all 24 scripts with every result file compared (figures are redrawn and not compared): no.

## Agreement with the stored results

A complete run means only that every script ran and that each result file was compared with the stored one; whether the results agree is stated here.

- Scripts run: 1 of 24
- Scripts whose result files all agree with the stored ones (numbers within 1e-9, text and CSV by content): 0
- Scripts with at least one result file that differs from the stored one (details in the table above): r22_cross_dataset_audit
- Scripts whose figures were redrawn and not compared (drawn from compared result files): none
