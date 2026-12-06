"""
R30 - Alert load within each business profile, and how well the detector part of the priority score
separates real attacks from false alarms (analyses A4 and A6).

Added on 6 December 2026, after the comprehensive academic review of the thesis (findings R05-001,
R06-004 and R05-002). EXPLORATORY: computed from stored outputs only; no model is retrained.
Corrected on 6 December 2026, after a focused check of the new statistics: the validation threshold is read from
r17 (0.9123) instead of the rounded value 0.912, which had also counted an isotonic plateau at 0.912281 (384 test
flows, 153 of them benign) as alerts and so did not match r17 (Table G.1).

Inputs (all stored or official):
  * results/revision/r17_test_isotonic_scores.npz  - the calibrated detection score (MLS) of every flow of the
    official UNSW-NB15 test file, from the detector used to build the scenarios (HGB + isotonic, r17/r09);
  * results/revision/r03_test_predicted_severity.npz - threat severity from the predicted attack category;
  * the official UNSW-NB15 test file (label column), read from the repository root or data/;
  * the six business profiles P1-P6 and the group AHP weights (r09, decision_common).
A4. For each profile, every test flow that raises an alert (MLS >= 0.5, the default cut-off, and MLS >= 0.9123,
    the cut-off with a 1% false-positive rate on validation data, as stored by r17) receives a DADE level. Reported: the share of
    real attacks and of false alarms that become High, Medium and Low, and the precision of the High queue at
    attack shares of 50%, 10%, 5% and 1% among the flows (reweighting attacks and benign flows). Because DADE's
    Table 4.4 associates High with considering the continuity plan, the number of false High alerts per true one
    at a 1% attack share is also given.
A6. Among alerts, ROC-AUC and average precision for separating real attacks from false alarms using MLS alone,
    threat severity alone, and the detector part of DPS (w_TS*TS + w_MLS*MLS), the only part that differs
    between two alerts on the same service.

Output: results/revision/r30_alert_load_and_detector_part.json
Run from a directory where the UNSW-NB15 test CSV can be found (repository root or data/).
"""
import io
import json
import zipfile

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score

import decision_common as dc
from common import find_file

OUT = dc.OUT_DIR / "r30_alert_load_and_detector_part.json"
p = np.load(dc.OUT_DIR / "r17_test_isotonic_scores.npz", allow_pickle=False)["p"]
with zipfile.ZipFile(dc.OUT_DIR / "r03_test_predicted_severity.npz") as z:
    ts = np.load(io.BytesIO(z.read("ts_pred.npy")), allow_pickle=False)
y = pd.read_csv(find_file("UNSW_NB15_testing-set.csv"), usecols=["label"])["label"].to_numpy().astype(int)
assert len(p) == len(ts) == len(y) == 82332

S = dc.load_scenarios()
# the stored scores and severities are those shown in the scenarios: check on the 30 scenario flows
rows30 = S["test_row_index"].to_numpy().astype(int)
assert np.allclose(np.round(p[rows30], 3), S["MLS"].to_numpy(), atol=1e-9), "stored MLS differ from the scenario MLS"
assert np.allclose(ts[rows30], S["TS_pred"].to_numpy(), atol=1e-9), "stored severity differs from the scenario TS"
prof = S.groupby("profile")[dc.BIA].first()
W = dc.W_AHP                                       # order: TS, AC, BI, HI, RTO, RPO, MLS
w_ts, w_mls = W[dc.CRIT.index("TS")], W[dc.CRIT.index("MLS")]
biz = {pr: float(sum(W[dc.CRIT.index(c)] * prof.loc[pr, c] for c in dc.BIA)) for pr in prof.index}
det = w_ts * ts + w_mls * p


def lv(score):
    return np.where(score >= dc.HIGH_T, 2, np.where(score < dc.LOW_T, 0, 1))


res = {"weights": dict(zip(dc.CRIT, [round(float(x), 4) for x in W])),
       "business_part_by_profile": {k: round(v, 4) for k, v in biz.items()},
       "n_test_flows": int(len(y)), "attack_share_in_test_file": round(float(y.mean()), 4)}
THR_VAL = json.loads((dc.OUT_DIR / "r17_base_rate_thresholds.json").read_text())["validation_threshold_fpr1pct"]
A4 = {}
for key, cut in (("0.5", 0.5), ("validation_fpr1pct", THR_VAL)):
    alert = p >= cut
    tpr_any = float((alert & (y == 1)).sum() / (y == 1).sum())
    fpr_any = float((alert & (y == 0)).sum() / (y == 0).sum())
    rows = {}
    for pr in prof.index:
        level = lv(biz[pr] + det)
        d = {}
        for name, mask in (("attacks", (y == 1) & alert), ("false_alarms", (y == 0) & alert)):
            n = int(mask.sum())
            d[name] = {"n": n, **{lvn: round(float((level[mask] == i).mean()), 4) for i, lvn in enumerate(dc.LEVELS)}}
        tprH = float(((level == 2) & alert & (y == 1)).sum() / (y == 1).sum())
        fprH = float(((level == 2) & alert & (y == 0)).sum() / (y == 0).sum())
        prec = {}
        for pi in (0.5, 0.10, 0.05, 0.01):
            num, den = pi * tprH, pi * tprH + (1 - pi) * fprH
            prec[str(pi)] = round(num / den, 4) if den > 0 else None
        fal = (0.99 * fprH) / (0.01 * tprH) if tprH > 0 else None
        d["high_queue_precision_by_attack_share"] = prec
        d["false_High_per_true_High_at_1pct"] = None if fal is None else round(fal, 1)
        rows[pr] = d
    A4[f"alert_cutoff_{key}"] = {"cutoff": cut, "alert_recall": round(tpr_any, 4), "alert_false_positive_rate": round(fpr_any, 4),
                                 "by_profile": rows}
res["A4_alert_load"] = A4

A6 = {}
for key, cut in (("0.0", 0.0), ("0.5", 0.5), ("validation_fpr1pct", THR_VAL)):
    m = p >= cut
    yy = y[m]
    A6[f"flows_with_MLS_ge_{key}"] = {
        "cutoff": cut, "n": int(m.sum()), "attack_share": round(float(yy.mean()), 4),
        "ROC_AUC": {"MLS": round(float(roc_auc_score(yy, p[m])), 4), "TS": round(float(roc_auc_score(yy, ts[m])), 4),
                    "detector_part_of_DPS": round(float(roc_auc_score(yy, det[m])), 4)},
        "average_precision": {"MLS": round(float(average_precision_score(yy, p[m])), 4),
                              "detector_part_of_DPS": round(float(average_precision_score(yy, det[m])), 4)}}
res["A6_discrimination_among_alerts"] = A6
res["notes"] = ["Exploratory, added after the academic review of December 2026; stored outputs only.",
                "Precision at a given attack share reweights the attack and benign rows of the test file; "
                "it assumes the detector's behaviour on each class does not change with the share.",
                "Profiles P1-P6 are the hypothetical business profiles of the scenarios."]
OUT.write_text(json.dumps(res, indent=1))
print(json.dumps({k: {pr: (v["attacks"]["High"], v["false_alarms"]["High"], v["high_queue_precision_by_attack_share"]["0.01"],
                           v["false_High_per_true_High_at_1pct"]) for pr, v in A4[k]["by_profile"].items()} for k in A4}, indent=0))
print(json.dumps(A6, indent=0))
