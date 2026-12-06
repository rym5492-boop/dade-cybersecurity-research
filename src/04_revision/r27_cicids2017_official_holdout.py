"""
R27 - CICIDS2017 unseen attack-family test repeated on the OFFICIAL release, decomposing the effect of the columns.
RUN LOCALLY (about 30 to 40 minutes; about 2 GB of memory at peak).

Why (added 4 December 2026, after the expert labels were collected; a check of the detection layer only):
  The cleaned CICIDS2017 file used by r08 (Kaggle, cicids2017_cleaned.csv) was prepared by a third party. Its provider's
  notebook (github.com/anacletu/ml-intrusion-detection-cicids2017, cicids2017-comprehensive-data-processing-for-ml.ipynb)
  removed 26 of the 78 feature columns: 12 identical to another column, 1 with a single value, 5 nearly perfectly
  correlated with another column, and, last, 8 ranked lowest by a Kruskal-Wallis test and Random Forest importance
  computed with the class labels of the whole file, including the Bots and Brute Force families that r08 withholds.

Design (what changed after run 1, results/revision/r27_cicids2017_official_holdout_run1.json):
  * The eight files are merged in the provider's order (notebook cell 13: PortScan, WebAttacks, Tuesday, DDoS, Monday,
    Friday-Morning, Thursday-Afternoon, Wednesday), so that the provider's row treatment gives the cleaned file's rows
    in the cleaned file's order. Run 1 merged them alphabetically, which changed every seeded draw.
  * Check of the data: if cicids2017_cleaned.csv is present, the 52 columns of A are compared value by value with it
    (same rows, same order, same values, same families); the stored r08 result is also compared with C52 and seed 42.
  * Three column sets on these rows: C52 = the 52 columns of the cleaned file, in its order; C60 = C52 plus the 8
    columns ranked with labels; C78 = all columns.
  * Each set is run with r08's seed 42 and with nine further seeds for the sample and the splits (the withheld
    families stay Bots and Brute Force), so that the difference between column sets can be compared with the
    variation that comes from the sample alone.
  * B: all rows as released (except Heartbleed and Infiltration), C78, the same ten seeds.
Unchanged from r08: family grouping and names, SAMPLE_SIZE, the 70/15/15 splits, the fresh benign rows of the unseen
  test, the model (HistGradientBoostingClassifier, max_iter=100), the thresholds chosen on validation data, the metrics.

Input : the eight CSV files of MachineLearningCSV.zip from https://www.unb.ca/cic/datasets/ids-2017.html
        (folder MachineLearningCVE). Pass --data-dir, or place the folder in data/ or the repository root.
        Optional: cicids2017_cleaned.csv (repository root or data/, or --cleaned) for the check of the data.
Output: results/revision/r27_cicids2017_official_holdout.json
"""
import argparse
import gc
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import train_test_split

from common import OUT_DIR, REPO_ROOT, SEED, detection_metrics, find_file, save_json, threshold_at_fpr, threshold_max_f1

PROVIDER_ROWS = {"after_duplicate_removal": 2_522_362, "after_missing_removal": 2_520_798,
                 "after_excluding_heartbleed_infiltration": 2_520_751}      # notebook cells 29, 43 and 56
SAMPLE_SIZE = 400_000          # as r08
HOLDOUT_FRACTION = 0.40        # as r08
EXTRA_SEEDS = [1, 2, 3, 4, 5, 6, 7, 8, 9]
EXCLUDED = ("Heartbleed", "Infiltration")
PROVIDER_ORDER = ["Friday-WorkingHours-Afternoon-PortScan", "Thursday-WorkingHours-Morning-WebAttacks",
                  "Tuesday-WorkingHours", "Friday-WorkingHours-Afternoon-DDos", "Monday-WorkingHours",
                  "Friday-WorkingHours-Morning", "Thursday-WorkingHours-Afternoon-Infilteration",
                  "Wednesday-workingHours"]
IDENTICAL = ["Subflow Fwd Packets", "Subflow Bwd Packets", "SYN Flag Count", "Bwd URG Flags", "Fwd Avg Bytes/Bulk",
             "Fwd Avg Packets/Bulk", "Fwd Avg Bulk Rate", "Bwd Avg Bytes/Bulk", "Bwd Avg Packets/Bulk",
             "Bwd Avg Bulk Rate", "CWE Flag Count", "Fwd Header Length.1"]              # notebook cell 31
SINGLE_VALUED = ["Bwd PSH Flags"]                                                     # cell 45
CORRELATED = ["Total Backward Packets", "Total Length of Bwd Packets", "Subflow Bwd Bytes",
              "Avg Fwd Segment Size", "Avg Bwd Segment Size"]                         # cell 66
LABEL_RANKED = ["ECE Flag Count", "RST Flag Count", "Fwd URG Flags", "Idle Std", "Fwd PSH Flags", "Active Std",
                "Down/Up Ratio", "URG Flag Count"]                                     # cell 91


def family(label: str) -> str:
    """Grouping of the provider (notebook cell 51), with the same family names."""
    l = label.strip()
    if l == "BENIGN":
        return "Normal Traffic"
    if l.startswith("DoS"):
        return "DoS"
    if l == "DDoS":
        return "DDoS"
    if l == "PortScan":
        return "Port Scanning"
    if l in ("FTP-Patator", "SSH-Patator"):
        return "Brute Force"
    if l == "Bot":
        return "Bots"
    if l.startswith("Web Attack"):
        return "Web Attacks"
    if l.startswith("Infilt"):
        return "Infiltration"
    if l == "Heartbleed":
        return "Heartbleed"
    raise ValueError(f"unknown label {label!r}")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def find_dir(arg):
    cands = [Path(arg)] if arg else [REPO_ROOT / "data" / "MachineLearningCVE", REPO_ROOT / "MachineLearningCVE",
                                    REPO_ROOT / "data", REPO_ROOT]
    for c in cands:
        if c.is_dir() and len(sorted(c.glob("*.pcap_ISCX.csv"))) == 8:
            return c
    raise FileNotFoundError("The eight *.pcap_ISCX.csv files of MachineLearningCVE were not found; use --data-dir.")


def load(folder: Path):
    files = [folder / f"{stem}.pcap_ISCX.csv" for stem in PROVIDER_ORDER]
    assert all(f.exists() for f in files), [f.name for f in files if not f.exists()]
    feats, X_parts, fam_parts, hash_parts, prov = None, [], [], [], []
    for f in files:
        df = pd.read_csv(f, encoding="latin-1", low_memory=False)
        names, seen = [], {}
        for c in (c.strip() for c in df.columns):          # strip spaces; keep repeated names distinct
            seen[c] = seen.get(c, -1) + 1
            names.append(c if seen[c] == 0 else f"{c}.{seen[c]}")
        df.columns = names
        cols = [c for c in df.columns if c != "Label"]
        if feats is None:
            feats = cols
        assert cols == feats, f"columns differ in {f.name}"
        for c in feats:
            if not pd.api.types.is_numeric_dtype(df[c]):
                df[c] = pd.to_numeric(df[c], errors="coerce")
        hash_parts.append(pd.util.hash_pandas_object(df[feats + ["Label"]], index=False).to_numpy())
        fam_parts.append(df["Label"].astype(str).map(family).to_numpy())
        X = df[feats].to_numpy(dtype=np.float64)
        X[~np.isfinite(X)] = np.nan
        X_parts.append(X.astype(np.float32))
        prov.append({"file": f.name, "sha256": sha256(f), "rows": int(len(df)),
                     "labels": {k: int(v) for k, v in df["Label"].astype(str).str.strip().value_counts().items()}})
        print(f"{f.name}: {len(df):,} rows")
        del df, X
        gc.collect()
    return feats, np.vstack(X_parts), np.concatenate(fam_parts), np.concatenate(hash_parts), prov


def holdout(X, attack_type, seed):
    """r08 with the seed of the sample and the splits as a parameter; the withheld families use r08's seed draw."""
    y_all = (attack_type != "Normal Traffic").astype(int)
    cats = sorted(np.unique(attack_type[y_all == 1]).tolist())
    rng = np.random.RandomState(SEED)
    held = sorted(rng.choice(cats, size=max(1, round(len(cats) * HOLDOUT_FRACTION)), replace=False).tolist())
    assert held == ["Bots", "Brute Force"], held
    idx_benign = np.where(attack_type == "Normal Traffic")[0]
    idx_seen = np.where(np.isin(attack_type, [c for c in cats if c not in held]))[0]
    idx_unseen = np.where(np.isin(attack_type, held))[0]
    pool = np.concatenate([idx_benign, idx_seen])
    if len(pool) > SAMPLE_SIZE:
        pool, _ = train_test_split(pool, train_size=SAMPLE_SIZE, stratify=y_all[pool], random_state=seed)
    tr, rest = train_test_split(pool, test_size=0.30, stratify=y_all[pool], random_state=seed)
    val, test_seen = train_test_split(rest, test_size=0.50, stratify=y_all[rest], random_state=seed)
    fresh = np.setdiff1d(idx_benign, pool)
    fresh = pd.Series(fresh).sample(n=min(len(idx_unseen), len(fresh)), random_state=seed).to_numpy()
    test_unseen = np.concatenate([idx_unseen, fresh])
    model = HistGradientBoostingClassifier(random_state=SEED, max_iter=100)
    model.fit(X[tr], y_all[tr])
    p_val = model.predict_proba(X[val])[:, 1]
    thresholds = {"default_0.5": 0.5,
                  "val_max_f1": threshold_max_f1(y_all[val], p_val),
                  "val_fpr_1pct": threshold_at_fpr(y_all[val], p_val, 0.01),
                  "val_fpr_5pct": threshold_at_fpr(y_all[val], p_val, 0.05)}
    out = {"seed": seed, "held_out_families": held,
           "sizes": {"train": len(tr), "validation": len(val), "seen_test": len(test_seen),
                     "unseen_test": len(test_unseen), "held_out_attacks": len(idx_unseen), "fresh_benign": len(fresh)},
           "thresholds_chosen_on_validation": {k: round(v, 6) for k, v in thresholds.items()},
           "seen_family_test": {}, "unseen_family_test": {}}
    for name, rows in [("seen_family_test", test_seen), ("unseen_family_test", test_unseen)]:
        y = y_all[rows]
        p = model.predict_proba(X[rows])[:, 1]
        for k, t in thresholds.items():
            out[name][k] = detection_metrics(y, p, t)
    u = out["unseen_family_test"]
    print(f"    seed {seed}: unseen recall@0.5 {u['default_0.5']['attack_recall']}, ROC-AUC {u['default_0.5']['roc_auc']}, "
          f"recall@val1% {u['val_fpr_1pct']['attack_recall']}, recall@val5% {u['val_fpr_5pct']['attack_recall']}")
    return out


def summary(runs):
    keys = [("recall_default_0.5", "default_0.5", "attack_recall"), ("roc_auc", "default_0.5", "roc_auc"),
            ("recall_val_fpr_1pct", "val_fpr_1pct", "attack_recall"), ("recall_val_fpr_5pct", "val_fpr_5pct", "attack_recall")]
    s = {}
    for name, thr, m in keys:
        v = np.array([r["unseen_family_test"][thr][m] for r in runs], dtype=float)
        s[name] = {"seed_42": float(v[0]), "mean": round(float(v.mean()), 4), "min": round(float(v.min()), 4),
                   "max": round(float(v.max()), 4), "sd": round(float(v.std(ddof=1)), 4)}
    return s


def compare_with_cleaned(path, X52, fam):
    """Value-by-value comparison of A (52 columns) with the cleaned file, in chunks to keep memory low."""
    head = [c for c in pd.read_csv(path, nrows=0).columns]
    out = {"file": path.name, "sha256": sha256(path), "columns": head}
    start, rows_diff, fam_diff = 0, 0, 0
    for chunk in pd.read_csv(path, chunksize=500_000):
        n = len(chunk)
        if start + n > len(X52):
            out["rows_in_cleaned_file_exceed_rows_of_A"] = True
            break
        C = chunk[[c for c in head if c != "Attack Type"]].to_numpy(dtype=np.float32)
        A = X52[start:start + n]
        rows_diff += int((~((A == C) | (np.isnan(A) & np.isnan(C)))).any(axis=1).sum())
        fam_diff += int((chunk["Attack Type"].to_numpy() != fam[start:start + n]).sum())
        start += n
    out.update({"rows_in_cleaned_file": start, "rows_of_A": int(len(X52)), "rows_with_any_different_value": rows_diff,
                "rows_with_different_family": fam_diff})
    out["identical"] = bool(start == len(X52) and rows_diff == 0 and fam_diff == 0)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default=None)
    ap.add_argument("--cleaned", default=None)
    args = ap.parse_args()
    folder = find_dir(args.data_dir)
    feats, X, fam, hashes, prov = load(folder)
    keep_family = ~np.isin(fam, EXCLUDED)
    first = ~pd.Series(hashes).duplicated(keep="first").to_numpy()
    complete = ~np.isnan(X).any(axis=1)
    rows_a = np.where(first & complete & keep_family)[0]

    removed = IDENTICAL + SINGLE_VALUED + CORRELATED + LABEL_RANKED
    assert all(c in feats for c in removed) and len(set(removed)) == 26
    sets = {"C52": [c for c in feats if c not in removed],
            "C60": [c for c in feats if c not in IDENTICAL + SINGLE_VALUED + CORRELATED],
            "C78": list(feats)}
    assert [len(v) for v in sets.values()] == [52, 60, 78]
    fa = fam[rows_a]
    counts = {"after_duplicate_removal": int(first.sum()), "after_missing_removal": int((first & complete).sum()),
              "after_excluding_heartbleed_infiltration": int(len(rows_a))}
    print("rows:", counts, "same as the provider's notebook:", counts == PROVIDER_ROWS)
    result = {"script": "r27_cicids2017_official_holdout.py (version 2)", "input_folder": folder.name,
              "files_in_merge_order": prov, "rows_in_release": int(len(fam)), "feature_columns": len(feats),
              "column_sets": sets, "provider_rows": {"rows": counts, "rows_in_provider_notebook": PROVIDER_ROWS,
                  "rows_same_as_provider_notebook": counts == PROVIDER_ROWS,
                  "family_counts": {c: int((fa == c).sum()) for c in sorted(set(fa.tolist()))}}}

    # Check of the data against the cleaned file (if present)
    try:
        cleaned = Path(args.cleaned) if args.cleaned else find_file("cicids2017_cleaned.csv")
    except FileNotFoundError:
        cleaned = None
    if cleaned is not None and cleaned.exists():
        X52 = X[np.ix_(rows_a, [feats.index(c) for c in sets["C52"]])]
        result["check_against_cleaned_file"] = compare_with_cleaned(cleaned, X52, fa)
        assert result["check_against_cleaned_file"]["columns"][:-1] == sets["C52"], "column order differs"
        print("A with 52 columns is identical to the cleaned file:", result["check_against_cleaned_file"]["identical"])
        del X52
        gc.collect()
    else:
        result["check_against_cleaned_file"] = "cicids2017_cleaned.csv not found; check not run"
    for name, cols in sets.items():
        idx = [feats.index(c) for c in cols]
        Xs = X[np.ix_(rows_a, idx)]
        print(f"A {name}: {len(rows_a):,} rows, {len(cols)} columns")
        runs = [holdout(Xs, fa, s) for s in [SEED] + EXTRA_SEEDS]
        result["provider_rows"][name] = {"seed_42": runs[0], "other_seeds": runs[1:], "summary_over_10_seeds": summary(runs)}
        del Xs
        gc.collect()

    # Check: C52 with seed 42 must reproduce the stored r08 result exactly.
    r08 = json.load(open(OUT_DIR / "r08_cicids2017_holdout_v2.json", encoding="utf-8"))
    mine = result["provider_rows"]["C52"]["seed_42"]
    same = (mine["thresholds_chosen_on_validation"] == r08["thresholds_chosen_on_validation"] and
            all(mine[t][k] == r08[t][k] for t in ("seen_family_test", "unseen_family_test") for k in r08[t]))
    result["C52_seed42_reproduces_stored_r08_exactly"] = bool(same)
    print("C52 with seed 42 reproduces the stored r08 result exactly:", same)

    rows_b = np.where(keep_family)[0]
    print(f"B released rows, C78: {len(rows_b):,} rows")
    Xb, fb = X[rows_b], fam[rows_b]
    del X
    gc.collect()
    runs = [holdout(Xb, fb, s) for s in [SEED] + EXTRA_SEEDS]
    result["released_rows_C78"] = {"seed_42": runs[0], "other_seeds": runs[1:], "summary_over_10_seeds": summary(runs)}
    result["released_rows_C78"]["rows"] = {"after_excluding_heartbleed_infiltration": int(len(rows_b)),
                                           "rows_with_missing_or_infinite_values": int((~complete & keep_family).sum()),
                                           "duplicate_rows": int((~first & keep_family).sum())}
    import platform, sklearn
    result["environment"] = {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__,
                             "scikit_learn": sklearn.__version__, "platform": platform.platform()}
    save_json(result, "r27_cicids2017_official_holdout.json")


if __name__ == "__main__":
    main()
