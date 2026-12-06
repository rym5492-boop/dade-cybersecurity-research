"""
R34 - Detection-layer checks on the flows that DADE would actually score, a conditional version of the
error-propagation experiment, and overlap between the training partitions (analysis A9).

Added on 6 December 2026, after the comprehensive academic review of the thesis (findings R07-003, R07-004,
R07-005). EXPLORATORY: stored outputs and the official files only; no model is refitted.
Corrected on 6 December 2026, after a focused check of the new statistics: severity errors are rounded to six
decimals before they are compared with 0.30, as r03 has done since 23 November 2026, so that a difference of
exactly 0.30 is not counted as above it.

(a) Category and severity error on ALERTS. r03 reports the attack-category classifier on all test flows. DADE
    only scores flows that raise an alert, so the same measures are given for flows with MLS >= 0.5 and >= 0.912.
    The predicted category is recovered from the stored predicted severity (the severity values of the
    categories are distinct, common.SEVERITY_MAP); the true category is the attack_cat of the official test file.
(b) Error propagation (r20, D_detector) redraws each scenario's detector inputs from any test flow of the same
    true category. Repeated here (2,000 draws, seed 42) with the redraw pool restricted to (V1) flows that raise
    an alert, and (V2) flows of the same category inside the scenario's own confidence band (r09 tiers).
    V0 repeats r20's pool and should reproduce its stored share.
(c) Overlap of the training partitions. The FIT / VAL / CAL rows (results/revision/splits) are compared on the
    42 model features: the share of VAL, CAL and test rows identical to some FIT row.

Output: results/revision/r34_alert_level_checks.json
Run from a directory where the UNSW-NB15 CSVs can be found (repository root or data/).
"""
import io
import json
import zipfile

import numpy as np
import pandas as pd

import decision_common as dc
from common import SEED, SEVERITY_MAP, feature_cols, load_unsw

OUT = dc.OUT_DIR / "r34_alert_level_checks.json"
train, test = load_unsw()
p = np.load(dc.OUT_DIR / "r17_test_isotonic_scores.npz", allow_pickle=False)["p"]
with zipfile.ZipFile(dc.OUT_DIR / "r03_test_predicted_severity.npz") as z:
    ts_pred = np.load(io.BytesIO(z.read("ts_pred.npy")), allow_pickle=False)
INV = {round(v, 6): k for k, v in SEVERITY_MAP.items()}
assert len(INV) == len(SEVERITY_MAP)
pred = np.array([INV[round(float(v), 6)] for v in ts_pred])
true = test["attack_cat"].replace({"": "Normal", "nan": "Normal"}).to_numpy().astype(str)
true = np.where(np.isin(true, list(SEVERITY_MAP)), true, "Normal")
ts_true = np.array([SEVERITY_MAP[c] for c in true])
err = np.round(np.abs(ts_pred - ts_true), 6)   # as in r03: a difference of exactly 0.30 is not counted as above 0.30

res = {}
a = {}
for name, m in (("all_test_flows", np.ones(len(p), bool)), ("alerts_MLS_ge_0.5", p >= 0.5), ("alerts_MLS_ge_0.912", p >= 0.9123)):
    b = m & (true == "Normal")
    a[name] = {"n": int(m.sum()), "category_accuracy": round(float((pred[m] == true[m]).mean()), 4),
               "severity_MAE": round(float(err[m].mean()), 4), "share_abs_error_gt_0.30": round(float((err[m] > 0.30).mean()), 4),
               "benign_share": round(float(b.sum() / m.sum()), 4),
               "benign_with_positive_severity": round(float((ts_pred[b] > 0).mean()), 4) if b.any() else None}
assert abs(a["all_test_flows"]["category_accuracy"] - 0.6742) < 0.001, a["all_test_flows"]   # r03 reports 67.4%
res["a_category_and_severity_on_alerts"] = a

# (b) conditional redraws
S = dc.load_scenarios()
TIERS = {"high": (0.90, 1.01), "moderate": (0.60, 0.90), "low": (0.30, 0.60)}
base = dc.all_methods(S, dc.W_AHP)


def pool(variant):
    out = []
    for _, r in S.iterrows():
        m = true == r["true_category"]
        if variant == "V1":
            m &= p >= 0.5
        if variant == "V2":
            lo, hi = TIERS[r["confidence_tier"]]
            m &= (p >= lo) & (p < hi)
        out.append(np.flatnonzero(m))
    return out


def run(variant, n=2000):
    rng = np.random.default_rng(SEED)
    pl = pool(variant)
    share = {m: [] for m in base}
    for _ in range(n):
        d = S.copy()
        js = [rng.choice(pl[i]) for i in range(len(d))]
        d["MLS"] = p[js]
        d["TS"] = ts_pred[js]
        meth = dc.all_methods(d, dc.W_AHP)
        for m in base:
            share[m].append(float((np.asarray(meth[m]) != np.asarray(base[m])).mean()))
    return {m: round(float(np.mean(v)), 4) for m, v in share.items()}, [int(len(x)) for x in pl]


b = {}
for v in ("V0", "V1", "V2"):
    sh, sizes = run(v)
    b[v] = {"mean_share_of_30_decisions_changed": sh, "smallest_pool": int(min(sizes))}
stored = json.loads((dc.OUT_DIR / "r20_error_propagation.json").read_text())
res["b_error_propagation_conditional"] = {"pools": {"V0": "same true category (as r20)", "V1": "V0 and MLS >= 0.5 (alerts)",
                                                    "V2": "V0 and inside the scenario's confidence band"}, **b}

# (c) partition overlap on the 42 features
ids = pd.read_csv(dc.OUT_DIR / "splits" / "unsw_fit_val_cal_ids.csv")
part = dict(zip(ids["id"], ids["split"]))
train["split"] = train["id"].map(part)
assert train["split"].value_counts().to_dict() == {"FIT": 122738, "CAL": 26302, "VAL": 26301}
cols = feature_cols(train.drop(columns=["split"]))
sig = lambda d: pd.util.hash_pandas_object(d[cols], index=False).to_numpy()
fit_sig = set(sig(train[train["split"] == "FIT"]))
c = {}
for name, d in (("VAL", train[train["split"] == "VAL"]), ("CAL", train[train["split"] == "CAL"]), ("TEST", test)):
    inn = np.isin(sig(d), list(fit_sig))
    ben = d["label"].to_numpy() == 0
    c[name] = {"rows_identical_to_a_FIT_row": round(float(inn.mean()), 4), "benign": round(float(inn[ben].mean()), 4),
               "attacks": round(float(inn[~ben].mean()), 4)}
res["c_partition_overlap"] = c
res["notes"] = ["Exploratory, added after the academic review of December 2026; no model refitted."]
OUT.write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
