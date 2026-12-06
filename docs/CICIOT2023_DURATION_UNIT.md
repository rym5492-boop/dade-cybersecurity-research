# The unit of `flow_duration` in CICIoT2023 (checks of 4 and 5 December 2026)

The CICIoT2023 subsample used in r07 and r22 (`balanced_7classes_500000_each.csv`, 46 features of the original CSV
release) has a column `flow_duration` whose unit is not documented. r07 reads it as seconds; r22 repeats the transfer
with milliseconds and microseconds. This file records every check made to settle the unit. Result: the unit is not
confirmed; seconds is supported by the authors' code and by the timestamps behind the IAT column. It stays a stated
limitation of the thesis, bounded by the sensitivity analysis.

## Documentation
- Dataset paper (Neto et al., Sensors 23(13):5941, 2023), Table 4: "flow duration: Duration of the packet's flow";
  no time unit anywhere in the paper. Features are extracted with DPKT and averaged over windows of 10 packets (100 for
  DDoS, DoS and Mirai).
- Dataset page (unb.ca/cic/datasets/iotdataset-2023.html): summary statistics without units. The download folder
  requires registration and was not read.
- No paper or dataset note found that states the unit, except an aggregator page (iotdataset.com) that says
  "microseconds" without a source and against the authors' code; it is set aside (the microsecond reading is in r22).

## The authors' extraction code (two independent public copies)
`Feature_extraction.py` and `Supporting_functions.py` of the authors' pcap2csv, as copied in
github.com/yejinhan11/edge_ai_iot_ids_optimization (data/legacy/pcap2csv_metadata_v1, declared "preserved
untouched") and described line by line in github.com/stermiix/SentryIoT (dados/README.md): `get_flow_info()` returns
the last minus the first DPKT timestamp of the packets of the flow seen so far, and DPKT's pcap reader returns
timestamps in seconds (`tv_sec + tv_usec / 1e6`, dpkt 1.9.8). That code writes 39 columns, not `flow_duration`; the
version that wrote the 46-feature release is not available.

## Checks on the data (run by the author on his computer)
- 4 Dec 2026: ranges of 44 of 45 features within the release statistics, window grids intact; the product
  Rate x flow_duration / Number does not decide the unit.
- 5 Dec 2026, `src/04_revision/ciciot_iat_check.py`: in the same code IAT is a difference of the same timestamps, and
  through a counter reset its window mean is about timestamp / 20 (100-packet windows) or timestamp / 10 (10-packet
  windows). Read as Unix seconds, the large IAT values of each of the eight classes give capture dates between
  22 July 2022 and 14 February 2023 (percentiles 1 to 99 by class, from his console output), before the paper was
  received (14 April 2023); read as milliseconds the same numbers would fall in January 1970. The
  version that wrote the files therefore used timestamps in seconds, and `flow_duration`, a difference of the same
  timestamps, is in seconds unless it was rescaled on output, for which there is no sign.
- Not done: matching rows of one pcap against the 46-feature CSV and a re-implementation of the duration definition
  (needs CIC registration and several hours); it could confirm the unit.

## Effect (r22, `results/revision/r22_cross_dataset_audit.json`)
Balanced accuracy without target labels: seconds 0.34 to 0.54, milliseconds 0.50 to 0.66, microseconds 0.50 to 0.55.
Own scores (part 5 of r22, run on 5 Dec 2026): CICIoT2023 0.7364 / 0.7373 / 0.7381, UNSW-NB15 0.9004 and CICIDS2017
0.976 under every unit; every direction stays below its target's own score. The decision layer (DADE), r08 and the
within-dataset scores of UNSW-NB15 and CICIDS2017 do not depend on the unit.
