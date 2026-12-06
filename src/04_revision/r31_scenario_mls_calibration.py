"""
R31 - How well the detection scores shown in the scenarios are calibrated on the test file, and what a
base-rate correction would do to the scenario decisions (analysis A5).

Added on 6 December 2026, after the comprehensive academic review of the thesis (finding R07-002).
EXPLORATORY: computed from stored outputs only; no model is retrained.

The scenarios showed the experts the calibrated score (MLS) of one test flow each, described as the
probability that the flow is malicious. The isotonic map was fitted on the CAL split of the training file
(attack share 0.6806), and r02/r17 found that the calibration did not carry over to the test file.
  (1) For each distinct MLS value shown in a scenario, the share of real attacks among ALL test flows that
      received that same score (the isotonic map gives a few hundred distinct values, so the match is exact).
  (2) The scenario MLS values corrected for a deployment attack share of 10%, 5% and 1% (Bayes prior shift,
      Saerens et al. 2002, as in r17), and how many of the 30 scenario decisions of DADE (group weights), B1,
      B2 and B5 change. Agreement with the expert labels is NOT recomputed for the corrected scores: the
      experts labelled the scenarios with the uncorrected scores in front of them.

Output: results/revision/r31_scenario_mls_calibration.json
Run from a directory where the UNSW-NB15 test CSV can be found (repository root or data/).
"""
import json

import numpy as np
import pandas as pd

import decision_common as dc
from common import find_file, prior_shift

OUT = dc.OUT_DIR / "r31_scenario_mls_calibration.json"
PI_CAL = json.loads((dc.OUT_DIR / "r17_base_rate_thresholds.json").read_text())["calibration_split_prevalence"]
p = np.load(dc.OUT_DIR / "r17_test_isotonic_scores.npz", allow_pickle=False)["p"]
y = pd.read_csv(find_file("UNSW_NB15_testing-set.csv"), usecols=["label"])["label"].to_numpy().astype(int)
S = dc.load_scenarios()
rows30 = S["test_row_index"].to_numpy().astype(int)
assert np.allclose(np.round(p[rows30], 3), S["MLS"].to_numpy(), atol=1e-9)

# (1) empirical attack share at the exact score of each scenario flow
emp = {}
for sid, r in zip(S["scenario_id"], rows30):
    same = p == p[r]
    emp[sid] = {"MLS_shown": round(float(p[r]), 3), "test_flows_with_this_score": int(same.sum()),
                "attack_share_among_them": round(float(y[same].mean()), 4)}
over = [v for v in emp.values() if v["MLS_shown"] - v["attack_share_among_them"] > 0.10]
bins = np.linspace(0, 1, 11)
rel = []
for a, b in zip(bins[:-1], bins[1:]):
    m = (p >= a) & (p < b if b < 1 else p <= b)
    if m.any():
        rel.append({"bin": [round(a, 1), round(b, 1)], "n": int(m.sum()), "mean_score": round(float(p[m].mean()), 4),
                    "attack_share": round(float(y[m].mean()), 4)})

# (2) base-rate correction of the scenario scores and the decisions that change
base = dc.all_methods(S, dc.W_AHP)
chg = {}
for pi in (0.10, 0.05, 0.01):
    S2 = S.copy()
    S2["MLS"] = prior_shift(S["MLS"].to_numpy(), PI_CAL, pi)
    new = dc.all_methods(S2, dc.W_AHP)
    chg[str(pi)] = {
        "corrected_MLS_range": [round(float(S2["MLS"].min()), 4), round(float(S2["MLS"].max()), 4)],
        "decisions_changed_of_30": {m: int((np.asarray(new[m]) != np.asarray(base[m])).sum())
                                    for m in ("DADE_AHP", "B1_ML_only", "B2_equal_weight", "B5_ML_x_impact")},
        "DADE_vs_B2_disagree_of_30": int((np.asarray(new["DADE_AHP"]) != np.asarray(new["B2_equal_weight"])).sum()),
        "levels_after": {m: {lv: int((np.asarray(new[m]) == lv).sum()) for lv in dc.LEVELS}
                         for m in ("DADE_AHP", "B1_ML_only", "B5_ML_x_impact")}}

res = {"calibration_split_attack_share": PI_CAL,
       "scenario_scores_vs_test_file": emp,
       "scenarios_where_score_exceeds_observed_attack_share_by_more_than_0.10": len(over),
       "reliability_on_test_file_by_score_decile": rel,
       "base_rate_correction_of_scenario_scores": chg,
       "notes": ["Exploratory, added after the academic review of December 2026; stored outputs only.",
                 "Agreement with expert labels is not recomputed for corrected scores (labels were given with "
                 "the uncorrected scores shown)."]}
OUT.write_text(json.dumps(res, indent=1))
print(json.dumps({"over_by_0.10": len(over), "examples": {k: emp[k] for k in list(emp)[:6]}, "changes": chg}, indent=1))
