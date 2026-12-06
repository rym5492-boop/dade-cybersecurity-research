"""
R32 - What the recovery objectives and the AHP weights add, tested on the existing labels (analysis A7).

Added on 6 December 2026, after the comprehensive academic review of the thesis (findings R03-001,
R06-005, R09-004, R09-006, R01-010). EXPLORATORY: not part of the protocol committed before the labels.

(a) Removing RTO, RPO, or both from DADE (the remaining leave-one-expert-out weights renormalized to sum to 1):
    agreement with the 120 expert labels and the share of decisions that change.
(b) Rank-based weights instead of AHP intensities: rank-order-centroid (ROC) and rank-sum (RS) weights built
    from the order of each leave-one-expert-out AHP vector, i.e. the experts' ranking without their intensities.
(c) The September slider key. 72 of the 126 final AHP answers were given on the September form, whose key
    described positions 3 and 7 as "clear importance" and 2, 4, 6, 8 as intermediate values. The analysis maps a
    distance d from the midpoint to Saaty 3, 5, 7, 9 for d = 1, 2, 3, 4. Read literally, with "clear importance"
    as Saaty's 3 and the intermediate positions as even values, the September answers become 2, 3, 6, 9. Here
    those 72 answers are re-mapped that way (October-form answers keep the analysis mapping) and the weights
    and decisions recomputed. Which answers were given on the September form: E4's 21 (not asked to revise)
    and the answers of E1, E2 and E6 left unchanged by their targeted review; E3 and E5 repeated the whole form
    in October.

Output: results/revision/r32_criteria_and_weights_sensitivity.json
"""
import json

import numpy as np

import decision_common as dc
from common import SEED

OUT = dc.OUT_DIR / "r32_criteria_and_weights_sensitivity.json"
RK = dc.RANK
S = dc.load_scenarios()
L = dc.load_labels()
F = dc.loeo_frame(L, S)
y = F["label"].map(RK).to_numpy()
EXP = sorted(F["expert_id"].unique())
Si = S.set_index("scenario_id")
X = {e: Si.loc[F.loc[F["expert_id"] == e, "scenario_id"]][dc.CRIT].to_numpy() for e in EXP}
rows = {e: np.flatnonzero(F["expert_id"].to_numpy() == e) for e in EXP}


def qwk(y, p):
    o = np.zeros((3, 3)); np.add.at(o, (y, p), 1)
    e = np.outer(o.sum(1), o.sum(0)) / o.sum()
    w = np.subtract.outer(np.arange(3), np.arange(3)) ** 2
    return 1 - (w * o).sum() / (w * e).sum()


def lv(score):
    return np.where(score >= dc.HIGH_T, 2, np.where(score < dc.LOW_T, 0, 1))


def decide(weight_of):
    """Levels for the 120 labels, with weights given per left-out expert."""
    p = np.empty(len(y), dtype=int)
    for e in EXP:
        p[rows[e]] = lv(X[e] @ weight_of(e))
    return p


def summary(p, ref):
    return {"quadratic_kappa": round(float(qwk(y, p)), 4), "mean_cost": round(float(dc.COST[y, p].mean()), 4),
            "high_recall": round(float((p[y == 2] == 2).mean()), 4),
            "decisions_changed_of_120": int((p != ref).sum())}


W_LOEO = {e: dc.group_weights([x for x in dc.ALL_EXPERTS if x != e]) for e in EXP}
full = decide(lambda e: W_LOEO[e])
assert (full == F["DADE_AHP"].map(RK).to_numpy()).all()
res = {"full_DADE": summary(full, full)}


def drop(names):
    idx = [dc.CRIT.index(n) for n in names]

    def f(e):
        w = W_LOEO[e].copy(); w[idx] = 0
        return w / w.sum()
    return f


res["a_removed_criteria"] = {"-".join(n): summary(decide(drop(n)), full) for n in (["RTO"], ["RPO"], ["RTO", "RPO"])}


def rank_weights(w, kind):
    order = np.argsort(-w)                      # most important first
    n = len(w)
    if kind == "ROC":
        v = np.array([sum(1 / k for k in range(i + 1, n + 1)) / n for i in range(n)])
    else:                                       # rank sum
        v = np.array([(n + 1 - (i + 1)) for i in range(n)], dtype=float); v /= v.sum()
    out = np.empty(n); out[order] = v
    return out


res["b_rank_based_weights"] = {k: summary(decide(lambda e, k=k: rank_weights(W_LOEO[e], k)), full) for k in ("ROC", "RS")}
res["b_rank_based_weights"]["equal_weights_B2"] = summary(decide(lambda e: dc.W_EQ), full)

# (c) September slider key
FINAL, SEPT = dc.AHP["pairwise_responses"], dc.AHP["pairwise_responses_original_sept2026"]
FULL_REPEAT = {"E3", "E5"}
mask = {e: ([False] * 21 if e in FULL_REPEAT else [a == b for a, b in zip(FINAL[e], SEPT[e])]) for e in dc.ALL_EXPERTS}
n_sept = sum(sum(m) for m in mask.values())
assert n_sept == 72, n_sept
ALT = {0: 1, 1: 2, 2: 3, 3: 6, 4: 9}


def matrix_alt(e):
    A = np.ones((7, 7))
    for (i, j), v, sept in zip(dc.PAIRS, FINAL[e], mask[e]):
        s = (ALT if sept else dc.SAATY)[abs(v - 5)]
        if v < 5:
            A[i, j], A[j, i] = s, 1 / s
        elif v > 5:
            A[i, j], A[j, i] = 1 / s, s
    return A


def gw_alt(experts):
    G = np.exp(np.mean([np.log(matrix_alt(e)) for e in experts], axis=0))
    w = np.exp(np.log(G).mean(axis=1))
    return w / w.sum()


def cr(A):
    lam = np.max(np.real(np.linalg.eigvals(A)))
    return (lam - 7) / 6 / 1.32


W_ALT_ALL = gw_alt(dc.ALL_EXPERTS)
alt = decide(lambda e: gw_alt([x for x in dc.ALL_EXPERTS if x != e]))
base30 = np.array([RK[v] for v in dc.dade(S, dc.W_AHP)])
alt30 = lv(S[dc.CRIT].to_numpy() @ W_ALT_ALL)
res["c_september_key"] = {
    "answers_given_on_september_form": n_sept,
    "mapping_for_those_answers": {str(k): v for k, v in ALT.items()},
    "group_weights_analysis_mapping": dict(zip(dc.CRIT, [round(float(x), 4) for x in dc.W_AHP])),
    "group_weights_literal_september_key": dict(zip(dc.CRIT, [round(float(x), 4) for x in W_ALT_ALL])),
    "rank_order_unchanged": bool((np.argsort(-dc.W_AHP) == np.argsort(-W_ALT_ALL)).all()),
    "group_CR_literal_september_key": round(float(cr(np.exp(np.mean([np.log(matrix_alt(e)) for e in dc.ALL_EXPERTS], axis=0)))), 4),
    "scenario_decisions_changed_of_30": int((alt30 != base30).sum()),
    "loeo_with_literal_key": summary(alt, full)}
res["notes"] = ["Exploratory, added after the academic review of December 2026.",
                "Profiles P1-P6 move AC, BI, RTO and RPO together, so (a) and (b) can show little difference by design."]
OUT.write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
