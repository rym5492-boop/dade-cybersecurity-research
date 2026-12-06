"""
R29 - Inference on H1 that resamples experts as well as scenarios, multiplicity, and the limits of
baseline B1 (analyses A2 and A3).

Added on 6 December 2026, after the comprehensive academic review of the thesis (findings R08-001,
R08-002, R04-001, R03-003). EXPLORATORY: not part of the protocol committed before the labels were
collected. The pre-specified analysis (r10: leave-one-expert-out kappa, paired cluster bootstrap over
scenarios) is reproduced here unchanged for reference and is not replaced.

A2. The 120 expert labels come from six experts, each labelling 20 of the 30 scenarios (four labels per
    scenario). The pre-specified interval resamples scenarios only, so it treats the six experts as fixed.
    Here experts and scenarios are resampled together (two-way bootstrap of an incomplete crossed design:
    a resample keeps every label whose expert and scenario were both drawn, with multiplicity). DADE uses
    leave-one-expert-out weights, as in r10. For the five pre-specified comparisons, 99% intervals are also
    given (Bonferroni: 0.05 / 5).
A3. B1 (detection score alone) cannot output Low on these scenarios with the fixed cut-offs 0.66 / 0.33,
    because the lowest MLS shown is 0.338. To bound how much of the H1 gap is due to that, B1 and DADE are
    given the cut-offs that maximize kappa on the same 120 labels (in-sample, so optimistic for both). The
    held-out tuning of r18 (cut-offs chosen without the scenarios scored) is summarised next to it.

Output: results/revision/r29_h1_inference.json
Extended on 6 December 2026, after a focused check of the new statistics: each difference also gets a Bonferroni
interval for all 20 comparisons of Table 5.4 (five baselines x four metrics; 99.75%), in addition to the interval
for the five comparisons of one metric (99%). The resamples are unchanged.
"""
import json

import numpy as np

import decision_common as dc
from common import SEED

N_BOOT = 4000
OUT = dc.OUT_DIR / "r29_h1_inference.json"
BASE = ["B1_ML_only", "B2_equal_weight", "B3_BIA_only", "B4_severity_x_impact", "B5_ML_x_impact"]
RK = dc.RANK


def qwk(y, p):
    """Quadratic-weighted kappa for three ordered levels (same value as sklearn's cohen_kappa_score)."""
    o = np.zeros((3, 3))
    np.add.at(o, (y, p), 1)
    n = o.sum()
    e = np.outer(o.sum(1), o.sum(0)) / n
    w = (np.subtract.outer(np.arange(3), np.arange(3))) ** 2
    den = (w * e).sum()
    return 1 - (w * o).sum() / den if den > 0 else np.nan


def cost(y, p):
    return dc.COST[y, p].mean()


def high_recall(y, p):
    h = y == 2
    return (p[h] == 2).mean() if h.any() else np.nan


METRICS = {"quadratic_kappa": qwk, "mean_cost": cost, "high_recall": high_recall}

S = dc.load_scenarios()
L = dc.load_labels()
F = dc.loeo_frame(L, S)                       # one row per expert label, methods with LOEO weights
y = F["label"].map(RK).to_numpy()
P = {m: F[m].map(RK).to_numpy() for m in ["DADE_AHP"] + BASE}
# consistency with the scorer used everywhere else in the repository
for m in P:
    assert abs(qwk(y, P[m]) - dc.scores(list(F["label"]), list(F[m]))["quadratic_kappa"]) < 1e-9
EXP = sorted(F["expert_id"].unique())
SID = sorted(F["scenario_id"].unique())
e_idx = F["expert_id"].map({e: i for i, e in enumerate(EXP)}).to_numpy()
s_idx = F["scenario_id"].map({s: i for i, s in enumerate(SID)}).to_numpy()
cell = {}
for i, (a, b) in enumerate(zip(e_idx, s_idx)):
    cell.setdefault((a, b), []).append(i)


def ci(v, lo, hi):
    v = np.asarray([x for x in v if np.isfinite(x)])
    return [round(float(np.percentile(v, lo)), 4), round(float(np.percentile(v, hi)), 4)]


def bootstrap(scheme):
    rng = np.random.default_rng(SEED + (7 if scheme == "two_way" else 0))
    diffs = {b: {k: [] for k in METRICS} for b in BASE}
    for _ in range(N_BOOT):
        ss = rng.integers(0, len(SID), len(SID))
        if scheme == "two_way":
            ee = rng.integers(0, len(EXP), len(EXP))
            ce = np.bincount(ee, minlength=len(EXP))
            cs = np.bincount(ss, minlength=len(SID))
            idx = [i for (a, b), rows in cell.items() for i in rows for _ in range(ce[a] * cs[b])]
        else:
            idx = [i for s in ss for i in np.flatnonzero(s_idx == s)]
        idx = np.asarray(idx)
        if len(idx) == 0:
            continue
        yy = y[idx]
        a = {k: f(yy, P["DADE_AHP"][idx]) for k, f in METRICS.items()}
        for b in BASE:
            for k, f in METRICS.items():
                diffs[b][k].append(a[k] - f(yy, P[b][idx]))
    return diffs


point = {m: {k: round(float(f(y, P[m])), 4) for k, f in METRICS.items()} for m in P}
res = {"n_labels": int(len(y)), "experts": EXP, "n_boot": N_BOOT, "seed": SEED, "point_loeo": point}
for scheme in ("scenario_cluster", "two_way"):
    D = bootstrap(scheme)
    res[f"DADE_minus_baseline_{scheme}"] = {
        b: {k: {"diff": round(point["DADE_AHP"][k] - point[b][k], 4), "ci95": ci(v, 2.5, 97.5),
                "ci99_bonferroni_5": ci(v, 0.5, 99.5), "ci99_75_bonferroni_20": ci(v, 0.125, 99.875)}
            for k, v in d.items()} for b, d in D.items()}

# H1 leaving out each expert's labels (stability of the direction)
loo = {}
for e in EXP:
    keep = F["expert_id"].to_numpy() != e
    loo[e] = round(float(qwk(y[keep], P["DADE_AHP"][keep]) - qwk(y[keep], P["B1_ML_only"][keep])), 4)
res["H1_kappa_difference_leaving_out_each_expert"] = loo

# ---- A3: cut-offs that maximise kappa on the same labels (in-sample; optimistic for both rules)
mls = F["scenario_id"].map(S.set_index("scenario_id")["MLS"]).to_numpy()
dps = np.empty(len(F))
Si = S.set_index("scenario_id")
for e in EXP:
    rows = np.flatnonzero(F["expert_id"].to_numpy() == e)
    w = dc.group_weights([x for x in dc.ALL_EXPERTS if x != e])
    sub = Si.loc[F["scenario_id"].to_numpy()[rows]].reset_index()
    dps[rows] = dc.dade_score(sub, w)
assert (np.where(dps >= dc.HIGH_T, 2, np.where(dps < dc.LOW_T, 0, 1)) == P["DADE_AHP"]).all()
grid = [(round(h, 2), round(l, 2)) for h in np.arange(0.30, 0.96, 0.01) for l in np.arange(0.05, 0.90, 0.01) if l < h - 1e-9]


def best(score):
    bestv, bestc = -9, None
    for h, l in grid:
        p = np.where(score >= h, 2, np.where(score < l, 0, 1))
        v = qwk(y, p)
        if v > bestv + 1e-12:
            bestv, bestc = v, (h, l)
    p = np.where(score >= bestc[0], 2, np.where(score < bestc[1], 0, 1))
    return {"cutoffs_high_low": list(bestc), "quadratic_kappa": round(float(bestv), 4),
            "mean_cost": round(float(cost(y, p)), 4), "levels_output": {lv: int((p == i).sum()) for i, lv in enumerate(dc.LEVELS)}}


res["A3_in_sample_best_cutoffs"] = {"B1_ML_only": best(mls), "DADE_AHP": best(dps),
                                   "fixed_cutoffs_0.66_0.33": {"B1_ML_only": point["B1_ML_only"], "DADE_AHP": point["DADE_AHP"]},
                                   "lowest_MLS_shown": round(float(S["MLS"].min()), 3),
                                   "B1_levels_with_fixed_cutoffs": {lv: int((P["B1_ML_only"] == i).sum()) for i, lv in enumerate(dc.LEVELS)},
                                   "expert_label_counts": {lv: int((y == i).sum()) for i, lv in enumerate(dc.LEVELS)}}
r18 = json.loads((dc.OUT_DIR / "r18_threshold_study.json").read_text())["S2_repeated_grouped_5fold_100x"]
res["A3_held_out_tuning_from_r18_S2"] = {m: {pol: {k: r18[m][pol][k]["mean"] for k in ("quadratic_kappa", "mean_cost")}
                                            for pol in ("FIXED", "COST", "RECALL90", "NESTED")} for m in ("DADE_AHP", "B1_ML_only", "B5_ML_x_impact")}
res["notes"] = ["Exploratory, added after the academic review of December 2026.",
                "Two-way bootstrap: incomplete crossed design (each expert labelled 20 of 30 scenarios).",
                "In-sample best cut-offs are an upper bound for both rules; r18 gives held-out tuning."]
OUT.write_text(json.dumps(res, indent=1))
h1 = {s: res[f"DADE_minus_baseline_{s}"]["B1_ML_only"]["quadratic_kappa"] for s in ("scenario_cluster", "two_way")}
print(json.dumps({"point": point, "H1": h1, "loo": loo, "A3": res["A3_in_sample_best_cutoffs"]}, indent=1))
