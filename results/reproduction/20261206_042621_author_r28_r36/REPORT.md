# Run of r28 to r36, 20261206_042621

- Run by: the first author on his computer (Windows-11-10.0.26300-SP0)
- Started: 2026-12-06T04:26:21
- Python 3.14.7
- Package: commit 773801f (local branch prep/point1-zenodo-dois, not published); package built 2026-12-06
- Runs per script: 2
- numpy 2.5.3
- pandas 3.0.5
- sklearn 1.9.1
- scipy 1.18.1

## Dataset files

| File | Size (bytes) | SHA-256 as found | Matches r23 | SHA-256 with LF endings |
| --- | --- | --- | --- | --- |
| UNSW_NB15_training-set.csv | 32117676 | 0ebd9eb06d53ae223fbe7948737985e851e00e9c20140508d653de4b1655fdd6 | same content, other line endings | 0ebd9eb06d53ae223fbe7948737985e851e00e9c20140508d653de4b1655fdd6 |
| UNSW_NB15_testing-set.csv | 15298467 | 7ec02e7e44d72bd265716b33fda0c7f2188b658e3a4ae1aa2c4b306134cd818c | same content, other line endings | 7ec02e7e44d72bd265716b33fda0c7f2188b658e3a4ae1aa2c4b306134cd818c |
| cicids2017_cleaned.csv | — | not found | — | — |
| balanced_7classes_500000_each.csv | — | not found | — | — |

## Scripts

| Script | Run 1 | Seconds | Output compared with the stored one | Run 2 same as run 1 |
| --- | --- | --- | --- | --- |
| r28_external_panel_intervals | exit 0 | 316.5 | identical values | yes |
| r29_h1_inference | exit 0 | 6.2 | identical values | yes |
| r30_alert_load_and_detector_part | exit 0 | 2.3 | identical values | yes |
| r31_scenario_mls_calibration | exit 0 | 2.5 | identical values | yes |
| r32_criteria_and_weights_sensitivity | exit 0 | 2.3 | identical values | yes |
| r33_label_quality | exit 0 | 64.8 | identical values | yes |
| r34_alert_level_checks | exit 0 | 51.2 | identical values | yes |
| r35_ciciot2023_family_holdout_report | exit 0 | 2.2 | 1 values differ | yes |
| r36_feedback_round_check | exit 0 | 35.1 | identical values | yes |

## Result

Not every script ran or agreed with the stored output; see the table and the *.differences.json files.

- Finished: 2026-12-06T04:40:50
- The stored files in results/revision were left as they were; the new outputs are in new/.
