"""
R28 - Intervals for the comparisons against the four external practitioners (analysis A1).

Added on 6 December 2026, after the comprehensive academic review of the thesis (findings R01-005,
R04-002 and R08-006). EXPLORATORY: these intervals were not part of the protocol committed before the
labels were collected; the point estimates they accompany were reported before (r10, r13, r21).

Why: the external practitioners (X1-X4) did not supply the AHP weights, so their labels are the only
reference independent of the weights. The thesis reported the comparisons against them without intervals.

Design (each practitioner labeled all 30 scenarios, so raters and scenarios are fully crossed):
  * Pre-specified external reference (one majority label per scenario, data/external_reference_labels.csv,
    n = 30): paired bootstrap over scenarios.
  * Individual practitioner labels (n = 120): (a) paired cluster bootstrap over scenarios, as in the primary
    analysis; (b) paired two-way bootstrap over raters and scenarios, because the four raters are also a
    sample and labels of one rater are not independent.
DADE uses the group AHP weights of the six experts (the practitioners supplied no weights), as in r10.
Differences are method A minus method B: higher is better for kappa and High recall, lower is better
for the mean misprioritization cost.

Output: results/revision/r28_external_panel_intervals.json
"""
import json

import numpy as np
import pandas as pd

import decision_common as dc
from common import REPO_ROOT, SEED

N_BOOT = 4000
KEYS = ["quadratic_kappa", "mean_cost", "high_recall"]
OUT = dc.OUT_DIR / "r28_external_panel_intervals.json"

S = dc.load_scenarios()
SID = list(S["scenario_id"])
M = {k: dict(zip(SID, v)) for k, v in dc.all_methods(S, dc.W_AHP).items()}
METHODS = list(M)
ref = pd.read_csv(REPO_ROOT / "data" / "external_reference_labels.csv").set_index("scenario_id")["external_reference"]
X = dc.load_external()
RATERS = sorted(X["expert_id"].unique())
lab = {(r, s): l for r, s, l in zip(X["expert_id"], X["scenario_id"], X["label"])}
assert len(lab) == 120 and len(RATERS) == 4


def summarize(vals):
    v = np.array([x for x in vals if x is not None])
    return {"ci95": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)],
            "ci99": [round(float(np.percentile(v, 0.5)), 4), round(float(np.percentile(v, 99.5)), 4)]}


def point(y, method, sids):
    return dc.scores(y, [M[method][s] for s in sids])


out = {"design": __doc__.strip().splitlines()[0], "n_boot": N_BOOT, "seed": SEED,
       "majority_reference": {}, "label_level": {}}

# ---- (1) pre-specified majority reference, n = 30
y30 = [ref[s] for s in SID]
pt = {m: dc.rnd({k: point(y30, m, SID)[k] for k in KEYS}) for m in METHODS}
rng = np.random.default_rng(SEED)
boot = {m: {k: [] for k in KEYS} for m in METHODS if m != "DADE_AHP"}
for _ in range(N_BOOT):
    idx = rng.integers(0, 30, 30)
    ss = [SID[i] for i in idx]
    yy = [ref[s] for s in ss]
    a = point(yy, "DADE_AHP", ss)
    for m in boot:
        b = point(yy, m, ss)
        for k in KEYS:
            if a[k] is not None and b[k] is not None:
                boot[m][k].append(a[k] - b[k])
out["majority_reference"] = {"point": pt, "DADE_minus": {
    m: {k: {"diff": round(pt["DADE_AHP"][k] - pt[m][k], 4), **summarize(v)} for k, v in d.items()}
    for m, d in boot.items()}}

# ---- (2) individual practitioner labels, n = 120
pairs = [(r, s) for r in RATERS for s in SID]
y120 = [lab[p] for p in pairs]
pt120 = {m: dc.rnd({k: dc.scores(y120, [M[m][s] for _, s in pairs])[k] for k in KEYS}) for m in METHODS}


def boot_label(scheme):
    rng = np.random.default_rng(SEED + (1 if scheme == "two_way" else 0))
    res = {m: {k: [] for k in KEYS} for m in METHODS if m != "DADE_AHP"}
    for _ in range(N_BOOT):
        ss = [SID[i] for i in rng.integers(0, 30, 30)]
        rr = [RATERS[i] for i in rng.integers(0, 4, 4)] if scheme == "two_way" else RATERS
        pp = [(r, s) for r in rr for s in ss]
        yy = [lab[p] for p in pp]
        a = dc.scores(yy, [M["DADE_AHP"][s] for _, s in pp])
        for m in res:
            b = dc.scores(yy, [M[m][s] for _, s in pp])
            for k in KEYS:
                if a[k] is not None and b[k] is not None:
                    res[m][k].append(a[k] - b[k])
    return {m: {k: {"diff": round(pt120["DADE_AHP"][k] - pt120[m][k], 4), **summarize(v)} for k, v in d.items()}
            for m, d in res.items()}


out["label_level"] = {"point": pt120,
                      "DADE_minus_scenario_cluster_bootstrap": boot_label("scenario"),
                      "DADE_minus_two_way_bootstrap": boot_label("two_way")}
out["notes"] = ["Exploratory, added after the academic review of December 2026; not in the committed protocol.",
                "Majority reference: ties 2-2 resolved to the higher priority, as pre-declared in r13.",
                "ci99 is given for readers who adjust for the five comparisons with Bonferroni (0.05 / 5)."]
OUT.write_text(json.dumps(out, indent=1))
print(json.dumps({"majority_DADE_minus_B1": out["majority_reference"]["DADE_minus"]["B1_ML_only"],
                  "majority_DADE_minus_B5": out["majority_reference"]["DADE_minus"]["B5_ML_x_impact"],
                  "label_two_way_DADE_minus_B1": out["label_level"]["DADE_minus_two_way_bootstrap"]["B1_ML_only"],
                  "label_cluster_DADE_minus_B1": out["label_level"]["DADE_minus_scenario_cluster_bootstrap"]["B1_ML_only"],
                  "label_two_way_DADE_minus_B5": out["label_level"]["DADE_minus_two_way_bootstrap"]["B5_ML_x_impact"]}, indent=1))
