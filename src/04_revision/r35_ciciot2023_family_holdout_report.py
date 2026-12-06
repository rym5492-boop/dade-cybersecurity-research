"""
R35 - The stored CICIoT2023 attack-family hold-out, checked and reported (analysis A10).

Added on 6 December 2026, after the comprehensive academic review of the thesis (finding R07-012).
No computation on the data: the CICIoT2023 sample is not in the repository. This script reads the stored
result of src/01_predictive_layer/03b_ciciot2023_attack_family_holdout.py (results/ciciot2023_family_holdout_results.json),
recomputes every reported metric from the stored confusion matrices, and writes the result with the caveats the
thesis must state when it reports it.

Protocol of the stored run (from the script): balanced 7-class CICIoT2023 sample from a third party; three of the
seven attack families drawn once at random as unseen (BruteForce, DDoS, Spoofing); HistGradientBoosting trained on
benign rows and the four seen families (DoS, Mirai, Recon, Web); scaler fitted on the training rows only; default
threshold 0.5; unseen-family test = all rows of the held-out families plus benign rows not used for training.

Output: results/revision/r35_ciciot2023_family_holdout_report.json
The source path is written with forward slashes on every system (as_posix; changed on 6 December 2026 after the
author's run on Windows had written it with a backslash; no value changed).
"""
import json

import decision_common as dc
from common import REPO_ROOT

SRC = REPO_ROOT / "results" / "ciciot2023_family_holdout_results.json"
OUT = dc.OUT_DIR / "r35_ciciot2023_family_holdout_report.json"
d = json.loads(SRC.read_text())


def from_cm(cm):
    (tn, fp), (fn, tp) = cm
    n = tn + fp + fn + tp
    return {"n": n, "accuracy": round((tn + tp) / n, 4), "recall": round(tp / (tp + fn), 4),
            "precision": round(tp / (tp + fp), 4), "false_positive_rate": round(fp / (fp + tn), 4)}


chk = {}
for part in ("seen_family_test", "unseen_family_test"):
    rec = from_cm(d[part]["confusion_matrix"])
    stored = {k: d[part][k] for k in ("accuracy", "recall", "precision", "false_positive_rate")}
    chk[part] = {"recomputed": rec, "stored": stored,
                 "consistent": all(abs(rec[k] - stored[k]) < 6e-4 for k in stored), "roc_auc_stored": d[part]["roc_auc"]}
res = {"source": SRC.relative_to(REPO_ROOT).as_posix(), "held_out_families": d["held_out_categories"],
       "seen_families": d["seen_categories"], "check": chk,
       "caveats": ["One random draw of three unseen families; DDoS was unseen while DoS, a close family, was seen.",
                   "CICIoT2023 records are packet windows, not flows; the sample is a third-party balanced sample.",
                   "Default threshold 0.5, not one chosen on validation data; no repeated draws.",
                   "Produced by the earlier analysis scripts (src/01_predictive_layer), not re-run in the revision."],
       "notes": ["Reported after the academic review of December 2026 because the thesis had omitted it."]}
OUT.write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
