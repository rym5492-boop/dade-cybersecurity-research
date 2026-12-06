"""Minutes between each expert's October AHP revision and the same expert's scenario labels.

Added on 4 November 2026. The submission times were read from the form service (Tally) on 4 November 2026 without
names and checked then against the revision_log of data/ahp_expert_judgments_anonymized.json. In this version the
absolute times, the form identifiers and the submission identifiers are no longer in the repository (docs/REDACTION.md):
the script reads data/label_intervals.csv, which keeps only the minutes between each expert's revision and labels,
and writes results/revision/label_timing.json without times. Run from src/04_revision or from the repository root.
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

rows = list(csv.DictReader(open(ROOT / "data" / "label_intervals.csv", encoding="utf-8")))
out = {"source": "data/label_intervals.csv (minutes between the form-service submission times; the times are not published)",
       "experts": {}}
for r in rows:
    rec = {"scenario_forms": r["scenario_forms"], "ahp_revision": r["ahp_revision"]}
    if r["minutes_from_revision_to_labels"]:
        rec["minutes_from_revision_to_labels"] = float(r["minutes_from_revision_to_labels"])
        assert rec["minutes_from_revision_to_labels"] > 0
    out["experts"][r["expert_id"]] = rec

mins = [v["minutes_from_revision_to_labels"] for v in out["experts"].values() if "minutes_from_revision_to_labels" in v]
out["feedback_round"] = {"n_experts": len(mins), "min_minutes": min(mins), "max_minutes": max(mins),
                         "range_in_whole_minutes": [round(min(mins)), round(max(mins))]}
dst = ROOT / "results" / "revision" / "label_timing.json"
dst.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(out["feedback_round"]))
