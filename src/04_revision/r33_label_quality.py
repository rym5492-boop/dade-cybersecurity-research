"""
R33 - Quality of the expert labels: position of a scenario set in the form, and the labels of E3
(analysis A8).

Added on 6 December 2026, after the comprehensive academic review of the thesis (findings R08-007,
R08-009, R04-012). EXPLORATORY: not part of the protocol committed before the labels were collected.

(a) Position. Each expert labelled two of the three scenario sets (A, B, C) on one form, one set after the
    other, and every set was first on two forms and second on two. So every scenario was labelled by two
    experts who met it in the first set of their form and two who met it in the second. The set order of
    each form is the one stated in Appendix F of the thesis (docs/forms, Section F.5): "the forms for E1 and E4
    held sets A and B, those for E2 and E5 sets B and C, and those for E3 and E6 sets C and A, in the order given".
    Compared within scenario: the share of High labels, and agreement with the leave-one-out consensus of
    the other three labels of the same scenario (median rule of r10), first minus second position, with a
    bootstrap over scenarios.
(b) E3. E3's repeated AHP answers follow a same-side pattern and E3 gave 16 of 20 labels High. E3's labels are
    removed and the pre-specified comparisons recomputed (leave-one-expert-out weights, cluster bootstrap
    over scenarios). Removing E3's AHP answers from the weights is reported in r06 and Table G.3.

Output: results/revision/r33_label_quality.json
"""
import json

import numpy as np
import pandas as pd

import decision_common as dc
from common import SEED

OUT = dc.OUT_DIR / "r33_label_quality.json"
N_BOOT = 4000
RK = dc.RANK
S = dc.load_scenarios()
L = dc.load_labels()
F = dc.loeo_frame(L, S)
first = {"E1": "A", "E4": "A", "E2": "B", "E5": "B", "E3": "C", "E6": "C"}   # Appendix F, Section F.5
F["position"] = np.where(F["scenario_id"].str[0] == F["expert_id"].map(first), "first", "second")
assert (F.groupby("scenario_id")["position"].apply(lambda s: (s == "first").sum()) == 2).all()
F["y"] = F["label"].map(RK)


def loo_consensus_agree(df):
    """1 if a label equals the median-rule consensus of the other labels of its scenario."""
    out = []
    for _, g in df.groupby("scenario_id"):
        for i, r in g.iterrows():
            others = g.drop(index=i)["label"].tolist()
            out.append((i, int(r["label"] == dc.consensus(others))))
    s = pd.Series(dict(out))
    return s.reindex(df.index)


F["agree_loo"] = loo_consensus_agree(F)
F["high"] = (F["y"] == 2).astype(int)
per = F.groupby(["scenario_id", "position"])[["high", "agree_loo"]].mean().unstack("position")
d_high = (per[("high", "first")] - per[("high", "second")]).to_numpy()
d_agree = (per[("agree_loo", "first")] - per[("agree_loo", "second")]).to_numpy()
rng = np.random.default_rng(SEED)
bh, ba = [], []
for _ in range(N_BOOT):
    i = rng.integers(0, len(d_high), len(d_high))
    bh.append(d_high[i].mean()); ba.append(d_agree[i].mean())
pos = {"share_High_by_position": F.groupby("position")["high"].mean().round(4).to_dict(),
       "agreement_with_others_consensus_by_position": F.groupby("position")["agree_loo"].mean().round(4).to_dict(),
       "within_scenario_difference_first_minus_second": {
           "share_High": {"mean": round(float(d_high.mean()), 4), "ci95": [round(float(np.percentile(bh, 2.5)), 4), round(float(np.percentile(bh, 97.5)), 4)]},
           "agreement_with_consensus": {"mean": round(float(d_agree.mean()), 4), "ci95": [round(float(np.percentile(ba, 2.5)), 4), round(float(np.percentile(ba, 97.5)), 4)]}}}

# (b) without E3's labels
G = F[F["expert_id"] != "E3"].reset_index(drop=True)
keys = ["quadratic_kappa", "mean_cost", "high_recall"]
without = {"n_labels": int(len(G)),
           "point": {m: {k: round(dc.scores(list(G["label"]), list(G[m]))[k], 4) for k in keys}
                     for m in ("DADE_AHP", "B1_ML_only", "B2_equal_weight", "B4_severity_x_impact", "B5_ML_x_impact")},
           "DADE_minus_baseline_cluster_bootstrap": {
               b: dc.cluster_bootstrap_diff(G, "DADE_AHP", b, keys, n_boot=2000)
               for b in ("B1_ML_only", "B4_severity_x_impact", "B5_ML_x_impact")}}
res = {"a_position": pos, "b_without_E3_labels": without,
       "E3_label_distribution": F[F["expert_id"] == "E3"]["label"].value_counts().to_dict(),
       "notes": ["Exploratory, added after the academic review of December 2026.",
                 "Two raters per scenario and position: the position comparison has low power."]}
OUT.write_text(json.dumps(dc.rnd(res), indent=1))
print(json.dumps(dc.rnd(res), indent=1))
