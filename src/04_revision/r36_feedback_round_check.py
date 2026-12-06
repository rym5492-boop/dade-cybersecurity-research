"""
R36 - The October feedback round of the AHP as it was carried out (extension of analysis A7, AHP checks).

Added on 6 December 2026, after the comprehensive academic review of the thesis (finding R09-002, theme "the AHP
feedback round and what the experts were told"). EXPLORATORY and descriptive: it recomputes, from the stored answers,
what the review forms of E1, E2 and E6 told the experts. No answer is changed and no weight or decision is recomputed.

The three review forms showed each expert some of his September pairs, each with the earlier value and a suggested
value described as "the value most consistent with the rest of your answers" (thesis Appendix F.3, Table F.7). The
experts accepted every suggested value, so the suggestions are recovered here as the pairs where the final answer
differs from the September answer, and the script checks that this set matches Table F.7.
  (1) For each suggested pair: the slider value (1-9) that gives the lowest CR when only that pair changes, and the
      CR with the suggested value.
  (2) Rank of each shown pair among the 21 by |ln e_ij|, e_ij = a_ij w_j / w_i (Saaty's error of the pair).
  (3) Fewest changes on the slider that reach CR <= 0.10 (exhaustive search over 1 to 4 pairs, every slider value).
Scale, matrix, geometric-mean CR and RI = 1.32 as in r06 (and ahp_min_changes.py).

Output: results/revision/r36_feedback_round_check.json. Runs in about two minutes on one core.
"""
import itertools
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
D = json.loads((ROOT / "data" / "ahp_expert_judgments_anonymized.json").read_text("utf-8"))
OUT = ROOT / "results" / "revision" / "r36_feedback_round_check.json"
CRIT = D["criteria_order"]
N = 7
PAIRS = list(itertools.combinations(range(N), 2))
SEPT, FINAL = D["pairwise_responses_original_sept2026"], D["pairwise_responses"]
SAATY = {0: 1, 1: 3, 2: 5, 3: 7, 4: 9}   # as in r06
RI7 = 1.32
TABLE_F7 = {"E1": {1: 4, 2: 4, 7: 5, 12: 5, 17: 5, 18: 5}, "E2": {2: 5, 7: 5, 18: 5}, "E6": {15: 5, 17: 6, 19: 5}}


def logval(v):
    s = SAATY[abs(int(v) - 5)]
    return np.log(s) if v < 5 else (-np.log(s) if v > 5 else 0.0)


SLIDER = np.arange(1, 10)
SL = np.array([logval(v) for v in SLIDER])


def logmat(resp):
    X = np.zeros((N, N))
    for (i, j), v in zip(PAIRS, resp):
        X[i, j] = logval(v); X[j, i] = -X[i, j]
    return X


def cr(X):
    """Geometric-mean CR of r06; X may be (..., N, N)."""
    m = X.mean(axis=-1)
    lam = np.exp(X + m[..., None, :] - m[..., :, None]).sum(axis=(-1, -2)) / N
    return ((lam - N) / (N - 1)) / RI7


res = {}
for e in ("E1", "E2", "E6"):
    resp = list(SEPT[e])
    sug = {q + 1: int(FINAL[e][q]) for q in range(21) if FINAL[e][q] != resp[q]}
    assert sug == TABLE_F7[e], (e, sug)
    X = logmat(resp)
    m = X.mean(axis=1)
    eps = {q + 1: float(X[i, j] - m[i] + m[j]) for q, (i, j) in enumerate(PAIRS)}
    order = sorted(eps, key=lambda q: -abs(eps[q]))
    per = {}
    for q, v in sorted(sug.items()):
        crs = {}
        for s in SLIDER:
            r = list(resp); r[q - 1] = int(s)
            crs[int(s)] = float(cr(logmat(r)))
        best = min(crs, key=crs.get)
        per[f"Q{q} {CRIT[PAIRS[q - 1][0]]}-{CRIT[PAIRS[q - 1][1]]}"] = {
            "september": resp[q - 1], "suggested": v, "CR_with_suggested_alone": round(crs[v], 4),
            "value_with_lowest_CR_alone": best, "lowest_CR_alone": round(crs[best], 4),
            "rank_among_21_by_abs_ln_e": order.index(q) + 1}
    search = {}
    for k in (1, 2, 3, 4):
        best = np.inf
        n_ok = 0
        for sub in itertools.combinations(range(21), k):
            combos = np.array(list(itertools.product(*[[s for s in SLIDER if s != resp[q]] for q in sub])))
            Xs = np.repeat(X[None], len(combos), axis=0)
            for t, q in enumerate(sub):
                i, j = PAIRS[q]
                Xs[:, i, j] = SL[combos[:, t] - 1]; Xs[:, j, i] = -SL[combos[:, t] - 1]
            c = cr(Xs)
            n_ok += int((c <= 0.10).sum())
            best = min(best, float(c.min()))
        search[k] = {"lowest_CR": round(best, 4), "solutions_with_CR_le_0.10": n_ok}
        if n_ok:
            break
    res[e] = {"CR_september": round(float(cr(X)), 4), "CR_final": round(float(cr(logmat(FINAL[e]))), 4),
              "pairs_shown": len(sug), "fewest_changes_needed": max(search), "search": search, "per_pair": per}
res["notes"] = ["Exploratory, added after the academic review of December 2026; descriptive check of the feedback round.",
                "The review forms called each suggested value the most consistent with the expert's other answers."]
OUT.write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
