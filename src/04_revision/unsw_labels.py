"""
UNSW-NB15 labels in the stored results.

The UNSW-NB15 terms allow free use for academic research and do not mention redistribution. From the release after
v2.1.2 on, the files under results/ therefore no longer hold the UNSW-NB15 labels of the 82,332 test flows that the
model-score files kept beside the scores, nor the labels of the 200-flow sample of the earlier analysis:

  * results/revision/r01_test_scores.npz and r17_test_isotonic_scores.npz: arrays y and attack_cat removed;
  * results/revision/r03_test_predicted_severity.npz: arrays true_cat and ts_true (severity of the true category)
    removed; and the copies of these three files under results/reproduction/;
  * results/ablation_sample.csv (earlier analysis): the columns true_label, attack_cat, Threat_Severity, the two DADE
    scores and Decisions C and D are left empty, because the last four add the true severity to the other stored
    inputs, so the labels could be computed back from them. `python src/02_dade_engine/01_ablation_study.py`
    rebuilds the whole file byte for byte from the dataset (checked on 4 December 2026); it also rewrites
    results/ablation_results.json with the same metrics and weights that differ in the last digit, so restore that
    file afterwards with `git checkout results/ablation_results.json`;
  * results/cross_sector_results.json (withdrawn cross-sector analysis of the earlier draft): its five illustrative
    examples, flows of the same sample, are removed (empty list) for the same reason: their scores add the true
    severity, and the way they were chosen (the first flows whose two sector levels differ) also tells something about
    the flows not listed. The script that wrote them (src/02_dade_engine/03_cross_sector_analysis.py) reads a path
    outside the repository; release v2.1.2 keeps the original examples.

Kept, as part of the study design: the true categories of the 30 test flows on which the expert scenarios are built
(r09_scenarios.csv, r10_decisions_stage1.csv, r10_stage2.json, r21_panel_audit.json, their copies under
results/reproduction/ and the console logs of r09; they are
also listed in the thesis, Table C.5, and can be worked out from the scenario design), and the category of the one
training row that is identical to scenario flow C08 (results/verification/recompute_decision_layer.json). The manifest
pins these 30 + 1 (with the flow of each scenario) so that check can compare every copy with them. These keep the
UNSW-NB15 terms (LICENSES.md).

Commands, from the repository root:
  restore  puts the removed arrays back into the NPZ files from your own copy of UNSW_NB15_testing-set.csv (repository
           root or data/), after checking that its labels are those the study used; every rebuilt array is checked
           against results/unsw_labels_manifest.json before any file is written (the arrays are byte-identical to
           those of release v2.1.2; only the compressed container differs, as it does whenever a script rewrites it);
  strip    removes them again (run it before you commit results/); it refuses a copy of the dataset whose labels
           differ from those recorded in the manifest;
  check    exits with an error if a label of a flow is found outside the exceptions above, in the files a release would
           hold under results/, data/, docs/ and at the top level (tracked or new files that .gitignore does not
           exclude; your dataset copies are skipped). It looks at field names and at values: category names in any
           NPZ array, CSV column, JSON value or list, or in a text line next to a scenario or numeric identifier,
           other than the categories that the model predicted (pred_cat, shown_category) and lists of class names.
           Exceptions count only at their own paths and must match the pinned 30 + 1, flow by flow. With --data it
           also compares every NPZ array, CSV column and JSON list of 82,332 or 175,341 values, and the 200-flow
           sample, with the labels, the inverted labels and the severities of the dataset. Not covered: a numeric
           copy of only part of the labels, or of all of them in another row order, under an unknown name; figures,
           PDF files and the git history; files under src/ and top-level files other than text, JSON, CFF and CSV
           files; and, in the files that hold an excepted category, the values of their other fields (in
           r10_stage2.json and r21_panel_audit.json the field names and the number of records are pinned; in the
           CSV files an added column is not detected). A pass therefore means that none of the checked forms was
           found, not that no label can be inferred from the results.
NPZ files are read without running pickled code: object arrays go through an unpickler that accepts only numpy arrays
of text, so a tampered file is refused instead of executed (the files are written as before).
reproduce.py calls restore before it runs the scripts and strip after. Run restore yourself before you run r04, r09,
r20 or src/06_verification/recompute_decision_layer.py on the stored results; they read the removed arrays.

    python src/04_revision/unsw_labels.py restore [--data PATH_TO_UNSW_NB15_testing-set.csv]
    python src/04_revision/unsw_labels.py strip   [--data ...]
    python src/04_revision/unsw_labels.py check   [--data ...]
"""
from __future__ import annotations

import hashlib
import hmac
import io
import json
import pickle
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "results"
MANIFEST = RESULTS / "unsw_labels_manifest.json"
TEST_FILE = "UNSW_NB15_testing-set.csv"
N_TEST = 82332
# severity of a category (src/04_revision/common.py)
SEVERITY = {"Normal": 0.00, "Fuzzers": 0.35, "Reconnaissance": 0.40, "Analysis": 0.55, "DoS": 0.70,
            "Backdoor": 0.85, "Exploits": 0.80, "Shellcode": 0.90, "Worms": 0.95, "Generic": 0.60}
NPZ = {"r01_test_scores.npz": {"y": "label", "attack_cat": "attack_cat"},
       "r17_test_isotonic_scores.npz": {"y": "label", "attack_cat": "attack_cat"},
       "r03_test_predicted_severity.npz": {"true_cat": "attack_cat", "ts_true": "severity"}}
ABLATION = "ablation_sample.csv"
ABLATION_EMPTY = ["true_label", "attack_cat", "Threat_Severity", "DADE_Score_EqualWeight",
                  "DADE_Score_ExpertWeighted", "Decision_C_DADE_EqualWeight", "Decision_D_DADE_ExpertWeighted"]
CROSS = "cross_sector_results.json"                       # its "illustrative_examples" list is emptied
# fields that hold a label of a flow; allowed only where listed in EXCEPTIONS
LABEL_ARRAYS = {"y", "attack_cat", "true_cat", "ts_true", "label", "true_label", "y_true", "y_test"}
LABEL_KEYS = {"attack_cat", "label", "true_cat", "true_label", "ts_true", "true_category", "training_labels",
              "y", "y_true", "y_test", "target",
              "Threat_Severity"}
# where the declared exceptions may stand (paths relative to the repository), and in which field
_COPIES = r"results/(revision|reproduction/[^/]+/(outputs|reference))/"
EXCEPTIONS = [(re.compile(_COPIES + r"(r09_scenarios|r10_decisions_stage1)\.csv"), "true_category"),
              (re.compile(_COPIES + r"(r10_stage2|r21_panel_audit)\.json"), "true_category"),
              (re.compile(r"results/verification/recompute_decision_layer\.json"), "training_labels")]
LOG_EXCEPTION = re.compile(r"results/reproduction/[^/]+/log_r09_build_scenarios\.txt")
ID_KEYS = {"test_row_index", "test_id", "row", "row_index", "index", "flow", "flow_id", "id"}
CATS = set(SEVERITY)
PREDICTED_FIELDS = {"shown_category", "pred_cat"}         # categories predicted by the model: study outputs
CLASS_LISTS = {"labels", "seen_categories", "seen_families", "held_out_families"}  # lists of class names, each name once
# (the two *_families lists of r35 name CICIoT2023 attack families, added 6 Dec 2026 for the release check)
SCAN = ["results", "data", "docs"]
TEXT_SUFFIXES = {".txt", ".md", ".log", ".tsv"}
TOP_SUFFIXES = TEXT_SUFFIXES | {".json", ".cff", ".csv"}
SCENARIO_ID = re.compile(r"^[A-C](0[1-9]|10)$")


def rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def excepted(r: str, field: str) -> bool:
    return any(rx.fullmatch(r) and field == f for rx, f in EXCEPTIONS)


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------- dataset
def find_test(arg: str | None) -> Path:
    for c in ([Path(arg)] if arg else []) + [ROOT / TEST_FILE, ROOT / "data" / TEST_FILE]:
        if c.exists():
            return c
    sys.exit(f"{TEST_FILE} not found in the repository root or data/ (or give --data PATH). Download UNSW-NB15 from "
             "its providers first (README, section Data).")


def load_labels(path: Path) -> dict:
    t = pd.read_csv(path)
    if len(t) != N_TEST:
        sys.exit(f"{path} has {len(t)} rows, expected {N_TEST}; nothing changed.")
    cat = t["attack_cat"].astype(str).str.strip()                  # as common.load_unsw()
    content = "\n".join(f"{a},{b}" for a, b in zip(t["label"].tolist(), cat.tolist())).encode()
    return {"label": t["label"].values, "attack_cat": cat.values,
            "severity": np.array([SEVERITY[c] for c in cat.values]),
            "fingerprint": sha(content),                            # public: identifies the copy of the dataset
            "key": hashlib.sha256(b"unsw-labels-hmac|" + content).digest()}   # only a holder of the labels has it


def array_bytes(a: np.ndarray) -> bytes:
    body = ("\n".join(str(x) for x in a.tolist()).encode("utf-8") if a.dtype == object or a.dtype.kind in "US"
            else np.ascontiguousarray(a).tobytes())
    return f"{a.dtype.str}|{a.shape}|".encode() + body


def keyed(L: dict, a: np.ndarray) -> str:
    """Fingerprint of a label array that only a holder of the dataset's labels can compute."""
    return hmac.new(L["key"], array_bytes(a), hashlib.sha256).hexdigest()


def truth(L: dict, what: str, dtype: np.dtype) -> np.ndarray:
    return np.asarray({"label": L["label"], "attack_cat": L["attack_cat"], "severity": L["severity"]}[what]).astype(dtype)


# ---------------------------------------------------------------- NPZ helpers
def member_names(p: Path) -> list[str]:
    with zipfile.ZipFile(p) as z:                                   # no array is loaded
        return [n[:-4] if n.endswith(".npy") else n for n in z.namelist()]


class _ArrayUnpickler(pickle.Unpickler):
    """Unpickles a numpy object array and refuses every other class, so that a tampered file cannot run code."""
    ALLOWED = {("numpy.core.multiarray", "_reconstruct"), ("numpy._core.multiarray", "_reconstruct"),
               ("numpy", "ndarray"), ("numpy", "dtype")}

    def find_class(self, module, name):
        if (module, name) in self.ALLOWED:
            return super().find_class(module, name)
        raise pickle.UnpicklingError(f"refused: {module}.{name}")


def read_member(raw: bytes) -> np.ndarray:
    f = io.BytesIO(raw)
    version = np.lib.format.read_magic(f)
    if version == (1, 0):
        shape, _, dtype = np.lib.format.read_array_header_1_0(f)
    elif version == (2, 0):
        shape, _, dtype = np.lib.format.read_array_header_2_0(f)
    else:
        raise ValueError(f"unsupported .npy version {version}")
    if not dtype.hasobject:
        f.seek(0)
        return np.lib.format.read_array(f, allow_pickle=False)
    a = _ArrayUnpickler(f).load()
    if (not isinstance(a, np.ndarray) or a.dtype != dtype or a.shape != tuple(shape)
            or not all(isinstance(x, str) for x in a.ravel().tolist())):
        raise ValueError("object array that does not hold only text")
    return a


def load_npz(p: Path) -> dict:
    """The arrays of an NPZ file, in their stored order, read without np.load(allow_pickle=True)."""
    with zipfile.ZipFile(p) as z:
        return {n[:-4]: read_member(z.read(n)) for n in z.namelist() if n.endswith(".npy")}


def npz_bytes(arrays: dict) -> bytes:
    """Same layout as np.savez_compressed, with a fixed date and system in the zip headers so that the same arrays give
    the same file with the same zlib build (the manifest then does not change when strip is run again)."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for k, v in arrays.items():
            member = io.BytesIO()
            np.lib.format.write_array(member, np.asanyarray(v), allow_pickle=True)
            info = zipfile.ZipInfo(f"{k}.npy", date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3                                 # the same header on every operating system
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, member.getvalue())
    return buf.getvalue()


def npz_targets():
    for p in sorted(RESULTS.rglob("*.npz")):
        if p.name in NPZ:
            yield p


# ---------------------------------------------------------------- ablation sample
def blank_columns(data: bytes, cols_to_empty: list[str]) -> bytes:
    lines = data.split(b"\n")
    header = lines[0].rstrip(b"\r").decode("utf-8-sig").split(",")
    idx = [header.index(c) for c in cols_to_empty]
    out = [lines[0]]
    for line in lines[1:]:
        cr = line.endswith(b"\r")
        body = line[:-1] if cr else line
        if not body:
            out.append(line)
            continue
        if b'"' in body:
            sys.exit("strip: quoted CSV field in the ablation sample; nothing changed.")
        f = body.split(b",")
        if len(f) != len(header):
            sys.exit("strip: ragged line in the ablation sample; nothing changed.")
        for i in idx:
            f[i] = b""
        out.append(b",".join(f) + (b"\r" if cr else b""))
    return b"\n".join(out)


# ---------------------------------------------------------------- commands

# ---- the true categories of the 30 scenario flows and the one training label (removed from v2.2.0) -------------------
# They are taken out of every result file, report copy and log like the other labels: strip blanks each value and
# records where it stood (offset and scenario, never the value) and the SHA-256 of the file before and after; restore
# puts the categories back from the user's UNSW_NB15_testing-set.csv (row test_row_index of each scenario) and checks
# that the file is then byte-identical to the one stripped. The training label of C08 is rebuilt only by
# src/06_verification/recompute_decision_layer.py, which reads the training file.
def category_targets():
    out = []
    for q in sorted(RESULTS.rglob("*")):
        if not q.is_file():
            continue
        r = rel(q)
        if excepted(r, "true_category") or excepted(r, "training_labels") or LOG_EXCEPTION.fullmatch(r):
            out.append(q)
    return out


def _csv_spans(line: str):
    spans, start, inq, k = [], 0, False, 0
    while k < len(line):
        ch = line[k]
        if ch == '"':
            inq = not inq
        elif ch == "," and not inq:
            spans.append((start, k))
            start = k + 1
        k += 1
    spans.append((start, len(line.rstrip("\r\n")) if line.endswith(("\n", "\r")) else len(line)))
    return spans


def category_spans(path: Path, text: str) -> list:
    """(start, end, scenario) of every true category (scenario 'train:Xnn' for a training label) in a target file."""
    out = []
    if path.suffix == ".csv":
        pos, lines = 0, text.splitlines(keepends=True)
        head = [text[a:b].lstrip("﻿") for a, b in _csv_spans(lines[0])]
        ci, si = head.index("true_category"), head.index("scenario_id")
        pos = len(lines[0])
        for line in lines[1:]:
            sp = _csv_spans(line)
            if len(sp) > max(ci, si):
                a, b = sp[ci]
                out.append((pos + a, pos + b, line[sp[si][0]:sp[si][1]]))
            pos += len(line)
    elif path.suffix == ".json":
        sids = []

        def walk(o, parent=None):
            if isinstance(o, dict):
                if "true_category" in o:
                    sids.append(o.get("scenario_id", parent))
                for k, v in o.items():
                    walk(v, k if SCENARIO_ID.match(str(k)) else parent)
            elif isinstance(o, list):
                for v in o:
                    walk(v, parent)
        walk(json.loads(text))
        hits = list(re.finditer(r'"true_category": "([^"]*)"', text))
        if len(hits) != len(sids):
            raise ValueError(f"{rel(path)}: true_category occurrences and objects differ")
        out += [(m.start(1), m.end(1), sid) for m, sid in zip(hits, sids)]
        obj = json.loads(text)
        tr = obj.get("scenario_flows_equal_to_training_rows", []) if isinstance(obj, dict) else []
        for m, e in zip(re.finditer(r'"training_labels": \[([^\]]*)\]', text), tr):
            for s in re.finditer(r'"([^"]*)"', m.group(1)):
                out.append((m.start(1) + s.start(1), m.start(1) + s.end(1), "train:" + e["scenario"]))
    else:                                                     # console log of r09: index, scenario, category, ...
        pos = 0
        for line in text.splitlines(keepends=True):
            mm = re.match(r"(\s*\d+\s+)([A-C]\d\d)(\s+)(\S+)", line)
            if mm and SCENARIO_ID.match(mm.group(2)):
                out.append((pos + mm.start(4), pos + mm.end(4), mm.group(2)))
            pos += len(line)
    return out


def strip_categories(L, man, quiet=False) -> int:
    scen = man.get("exceptions", {}).get("scenarios", {})
    n = 0
    for q in category_targets():
        r, raw = rel(q), q.read_bytes()
        text = raw.decode("utf-8")
        spans = [x for x in category_spans(q, text) if x[1] > x[0] and text[x[0]:x[1]] != "-"]
        if not spans:
            continue                                                   # already stripped
        for a, b, sid in spans:
            if not sid.startswith("train:") and text[a:b] != str(L["attack_cat"][scen[sid]["test_row_index"]]):
                sys.exit(f"strip: {r}: category of {sid} differs from the dataset; nothing changed.")
        ph = "-" if q.suffix not in (".csv", ".json") else ""
        new, rec, shift = text, [], 0
        for a, b, sid in sorted(spans):
            new = new[:a + shift] + ph + new[b + shift:]
            rec.append([a + shift, len(ph), sid])
            shift += len(ph) - (b - a)
        nb = new.encode("utf-8")
        man["files"][r] = {"kind": "categories", "sha256_original": sha(raw), "sha256_after": sha(nb), "spans": rec}
        q.write_bytes(nb)
        n += 1
        if not quiet:
            print("stripped categories", r)
    return n


def restore_categories(L, man, quiet=False) -> tuple:
    scen = man.get("exceptions", {}).get("scenarios", {})
    writes, problems, skipped = {}, [], []
    for r, ent in man["files"].items():
        if ent["kind"] != "categories":
            continue
        q = ROOT / r
        if not q.exists():
            continue
        raw = q.read_bytes()
        if sha(raw) == ent["sha256_original"]:
            continue                                                   # already restored
        if any(sid.startswith("train:") for _, _, sid in ent["spans"]):
            skipped.append(r)                                          # rebuilt by recompute_decision_layer.py
            continue
        if sha(raw) != ent["sha256_after"]:
            problems.append(f"{r}: changed since the removal")
            continue
        text = raw.decode("utf-8")
        for off, ln, sid in sorted(ent["spans"], reverse=True):
            text = text[:off] + str(L["attack_cat"][scen[sid]["test_row_index"]]) + text[off + ln:]
        nb = text.encode("utf-8")
        if sha(nb) != ent["sha256_original"]:
            problems.append(f"{r}: rebuilt file differs from the one stripped")
            continue
        writes[q] = nb
    return writes, problems, skipped


def strip(data_arg=None, quiet=False):
    L = load_labels(find_test(data_arg))
    man = json.loads(MANIFEST.read_text("utf-8")) if MANIFEST.exists() else {"files": {}}
    if man.get("dataset") and man["dataset"]["label_fingerprint"] != L["fingerprint"]:
        sys.exit("strip: the labels in this UNSW_NB15_testing-set.csv differ from those the study used; nothing changed.")
    writes = {}
    for p in npz_targets():
        r = rel(p)
        rule = NPZ[p.name]
        if not any(k in member_names(p) for k in rule):
            continue                                                   # already stripped
        arr = load_npz(p)
        removed = {}
        for k, what in rule.items():
            t = truth(L, what, arr[k].dtype)
            if arr[k].shape != t.shape or not np.array_equal(arr[k], t):
                sys.exit(f"strip: {r}: array {k} differs from the dataset; nothing changed.")
            removed[k] = {"holds": what, "dtype": arr[k].dtype.str, "shape": list(arr[k].shape),
                          "keyed_sha256": keyed(L, arr[k])}
        keep = {k: v for k, v in arr.items() if k not in rule}
        new = npz_bytes(keep)
        man["files"][r] = {"kind": "npz", "order": list(arr), "removed": removed,
                           "kept_sha256": {k: sha(array_bytes(v)) for k, v in keep.items()}, "sha256_after": sha(new)}
        writes[p] = new
    ab = RESULTS / ABLATION
    if ab.exists():
        df = pd.read_csv(ab)
        if df[ABLATION_EMPTY].notna().any().any():
            np.random.seed(42)                                         # rows of the sample, as in 01_ablation_study.py
            rows = np.random.choice(N_TEST, size=200, replace=False)
            if not ((df["true_label"].values == L["label"][rows]).all()
                    and (df["attack_cat"].values == L["attack_cat"][rows]).all()):
                sys.exit(f"strip: {rel(ab)}: labels differ from the dataset rows of the sample; nothing changed.")
            writes[ab] = blank_columns(ab.read_bytes(), ABLATION_EMPTY)
        man["files"][rel(ab)] = {"kind": "csv_emptied", "columns": ABLATION_EMPTY,
                                 "rebuild": "python src/02_dade_engine/01_ablation_study.py (rewrites the file byte for byte)"}
    cs = RESULTS / CROSS
    if cs.exists():
        data = cs.read_bytes()
        obj = json.loads(data.decode("utf-8"))
        if obj.get("illustrative_examples"):
            key = b'"illustrative_examples": '
            start = data.index(key) + len(key)
            depth, end = 0, None
            for k in range(start, len(data)):                     # the list holds no brackets inside strings
                if data[k:k + 1] == b"[":
                    depth += 1
                elif data[k:k + 1] == b"]":
                    depth -= 1
                    if depth == 0:
                        end = k + 1
                        break
            new = data[:start] + b"[]" + data[end:]
            new_obj = json.loads(new.decode("utf-8"))
            if new_obj["illustrative_examples"] != [] or {k: v for k, v in new_obj.items() if k != "illustrative_examples"} \
                    != {k: v for k, v in obj.items() if k != "illustrative_examples"}:
                sys.exit(f"strip: {rel(cs)}: unexpected layout; nothing changed.")
            writes[cs] = new
        man["files"][rel(cs)] = {"kind": "json_emptied", "field": "illustrative_examples",
                                 "rebuild": "none in this repository; release v2.1.2 keeps the original examples"}
    man["about"] = ("UNSW-NB15 labels removed from the result files listed below. src/04_revision/unsw_labels.py "
                    "restore rebuilds the NPZ arrays from UNSW_NB15_testing-set.csv and checks them against the keyed "
                    "fingerprints below before writing; results/ablation_sample.csv is rebuilt by "
                    "src/02_dade_engine/01_ablation_study.py.")
    man["dataset"] = {"file": TEST_FILE, "rows": N_TEST, "label_fingerprint": L["fingerprint"]}
    if "json_objects" not in man.get("exceptions", {}):           # pinned once; check compares every copy with it
        sc = pd.read_csv(RESULTS / "revision" / "r09_scenarios.csv", encoding="utf-8-sig")
        if len(sc) != 30 or not (sc["true_category"].values == L["attack_cat"][sc["test_row_index"].values]).all():
            sys.exit("strip: r09_scenarios.csv does not hold the 30 scenario flows with their dataset categories.")
        tr = [e for e in json.loads((RESULTS / "verification" / "recompute_decision_layer.json").read_text("utf-8"))
              ["scenario_flows_equal_to_training_rows"]]
        man["exceptions"] = {
            "scenarios": {r.scenario_id: {"category": r.true_category, "test_row_index": int(r.test_row_index),
                                          "test_id": int(r.test_id)} for r in sc.sort_values("scenario_id").itertuples()},
            "training_labels": [{"scenario": e["scenario"], "training_labels": e["training_labels"]} for e in tr],
            "json_objects": {}}
        for name in ("r10_stage2.json", "r21_panel_audit.json"):           # objects that hold a true category
            objs = []

            def collect(o):
                if isinstance(o, dict):
                    if "true_category" in o:
                        objs.append(o)
                    for v in o.values():
                        collect(v)
                elif isinstance(o, list):
                    for v in o:
                        collect(v)
            collect(json.loads((RESULTS / "revision" / name).read_text("utf-8")))
            man["exceptions"]["json_objects"][name] = {"count": len(objs), "keys": sorted({k for o in objs for k in o})}
    for p, b in writes.items():
        p.write_bytes(b)
        if not quiet:
            print("stripped", rel(p))
    nc = strip_categories(L, man, quiet)
    for v in man["exceptions"]["scenarios"].values():               # the manifest keeps the flows, not the categories
        v.pop("category", None)
    for v in man["exceptions"]["training_labels"]:
        v.pop("training_labels", None)
    print(f"strip: {nc} file(s) with scenario categories blanked")
    MANIFEST.write_text(json.dumps(man, indent=1, sort_keys=True) + "\n", "utf-8")
    print(f"strip: {len(writes)} file(s) changed; manifest lists {len(man['files'])} file(s)")


def restore(data_arg=None, quiet=False):
    if not MANIFEST.exists():
        print("restore: no manifest, nothing to do")
        return 0, []
    man = json.loads(MANIFEST.read_text("utf-8"))
    L = load_labels(find_test(data_arg))
    if L["fingerprint"] != man["dataset"]["label_fingerprint"]:
        sys.exit("restore: the labels in your UNSW_NB15_testing-set.csv differ from those the study used; nothing changed.")
    writes, problems, absent = {}, [], []
    for r, ent in man["files"].items():
        if ent["kind"] != "npz":
            continue
        p = ROOT / r
        if not p.exists():                       # e.g. a report folder of reproduce.py that was not committed
            print("restore: skipped, not present:", r)
            absent.append(r)
            continue
        if all(k in member_names(p) for k in ent["removed"]):
            continue                                                   # already restored
        data = p.read_bytes()
        if sha(data) != ent["sha256_after"]:
            problems.append(f"{r}: changed since the removal")
            continue
        arr = load_npz(p)                                              # hash-checked above
        if {k: sha(array_bytes(v)) for k, v in arr.items()} != ent["kept_sha256"]:
            problems.append(f"{r}: kept arrays differ")
            continue
        full = {}
        for k in ent["order"]:
            if k in ent["removed"]:
                d = ent["removed"][k]
                v = truth(L, d["holds"], np.dtype(d["dtype"]))
                if list(v.shape) != d["shape"] or keyed(L, v) != d["keyed_sha256"]:
                    problems.append(f"{r}: rebuilt {k} differs from the removed one")
                    break
                full[k] = v
            else:
                full[k] = arr[k]
        else:
            writes[p] = npz_bytes(full)
    cw, cp, cskip = restore_categories(L, man, quiet)
    writes.update(cw)
    problems += cp
    if cskip and not quiet:
        print("restore: training label left blank (rebuilt by recompute_decision_layer.py):", ", ".join(cskip))
    if problems:
        for x in problems:
            print("restore: not possible:", x)
        sys.exit(f"restore: {len(problems)} problem(s); nothing written. Re-run the scripts that wrote these files and "
                 "then strip, or take the files from the repository again.")
    for p, b in writes.items():
        p.write_bytes(b)
        if not quiet:
            print("restored", rel(p))
    print(f"restore: {len(writes)} file(s) rebuilt and checked (removed arrays identical to those of release v2.1.2)"
          + (f"; {len(absent)} listed file(s) not present" if absent else ""))
    return len(writes), absent


# your own copies of the datasets (README, section Data); .gitignore keeps them out of the repository
DATASET_FILES = {"UNSW_NB15_training-set.csv", "UNSW_NB15_testing-set.csv", "KDDTrain+.txt", "KDDTest+.txt",
                 "cicids2017_cleaned.csv", "balanced_7classes_500000_each.csv"}


def scan_files():
    """The files a release would hold: tracked or new files that .gitignore does not exclude (without git: every file
    under results/, data/, docs/ and the top-level text files except the dataset copies). The manifest is checked
    separately."""
    try:
        import subprocess
        out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, capture_output=True,
                             text=True, check=True).stdout.splitlines()
        files = [ROOT / x for x in out]
    except Exception:
        files = [p for top in SCAN for p in (ROOT / top).rglob("*")] + list(ROOT.glob("*"))
    for p in sorted(set(files)):
        if not p.is_file() or p == MANIFEST or p.name in DATASET_FILES:
            continue
        top = p.relative_to(ROOT).parts[0]
        if top in SCAN or (len(p.relative_to(ROOT).parts) == 1 and p.suffix in TOP_SUFFIXES):
            yield p


def _same(v: np.ndarray, truths: list) -> bool:
    v = np.asarray(v)
    for t in truths:
        if v.shape == t.shape and (np.array_equal(v, t) if v.dtype.kind in "OUS" or t.dtype.kind in "OUS"
                                   else np.allclose(v.astype(float), t.astype(float), atol=5e-4)):
            return True
    return False


def check(data_arg=None) -> int:
    problems = []
    man = json.loads(MANIFEST.read_text("utf-8")) if MANIFEST.exists() else {}
    pin = man.get("exceptions", {})
    scen = pin.get("scenarios", {})
    cat_of = {k: v["category"] for k, v in scen.items() if "category" in v}   # empty from v2.2.0 (values not kept)
    train = pin.get("training_labels", [])
    # the manifest itself: the pinned 30 + 1 and no other category name
    jobj = pin.get("json_objects", {})
    shape_ok = (set(pin) == {"scenarios", "training_labels", "json_objects"} and len(scen) == 30
                and all(set(v) == {"test_row_index", "test_id"} for v in scen.values())
                and len(train) == 1 and set(train[0]) == {"scenario"}
                and set(jobj) == {"r10_stage2.json", "r21_panel_audit.json"}
                and all(set(v) == {"count", "keys"} for v in jobj.values()))
    if not shape_ok:
        problems.append(f"{rel(MANIFEST)}: the pinned exceptions are not exactly 30 scenarios, 1 training label and the "
                        "two JSON files")
    cat_rx = re.compile(r"\b(" + "|".join(sorted(CATS)) + r")\b")
    rest = json.dumps({k: v for k, v in man.items() if k != "exceptions"}) + json.dumps(jobj)
    if cat_rx.search(rest):
        problems.append(f"{rel(MANIFEST)}: holds a category name outside the pinned scenario categories")
    truths = {}
    if data_arg is not None:
        L = load_labels(find_test(data_arg))
        if man and L["fingerprint"] != man["dataset"]["label_fingerprint"]:
            sys.exit("check: the labels in this UNSW_NB15_testing-set.csv differ from those the study used.")
        num = [L["label"], 1 - L["label"], L["severity"]]
        truths[N_TEST] = (num, [L["attack_cat"]])
        cat_of = {sid: str(L["attack_cat"][v["test_row_index"]]) for sid, v in scen.items()}
        tr_file = find_test(data_arg).with_name("UNSW_NB15_training-set.csv")
        if tr_file.exists():
            t = pd.read_csv(tr_file)
            c = t["attack_cat"].astype(str).str.strip().values
            truths[len(t)] = ([t["label"].values, 1 - t["label"].values, np.array([SEVERITY[x] for x in c])], [c])
        np.random.seed(42)
        sample = np.random.choice(N_TEST, size=200, replace=False)
        truths[200] = ([x[sample] for x in num], [L["attack_cat"][sample]])

    def compare(name, values) -> list:
        """With --data: a sequence of 82,332 or 175,341 values (or the 200-flow sample) equal to the labels."""
        v = np.asarray(values)
        if v.ndim != 1 or len(v) not in truths:
            return []
        nums, cats = truths[len(v)]
        if v.dtype.kind in "OUS":
            vv = v.astype(str)
            if _same(vv, [x.astype(str) for x in cats]):
                return [f"{name} equals the dataset's categories"]
            try:
                v = vv.astype(float)
            except ValueError:
                return []
        return [f"{name} equals the dataset's labels or severities"] if _same(v, nums) else []

    def check_flow_ids(o: dict, sid, where: str) -> list:
        out = []
        for k in ID_KEYS & set(o):
            if k in ("test_row_index", "test_id") and sid in scen and o[k] == scen[sid][k]:
                continue
            out.append(f"{where}: {k} beside true_category of {sid}")
        return out

    for p in scan_files():
        r, bad = rel(p), []
        under_results = RESULTS in p.parents
        try:
            if p.suffix == ".npz":
                for k, a in load_npz(p).items():
                    if k in LABEL_ARRAYS:
                        bad.append(f"array {k}")
                    elif a.dtype.kind in "OU" and a.size and np.isin(a.ravel(), list(CATS)).mean() >= 0.5 \
                            and k not in PREDICTED_FIELDS:
                        bad.append(f"array {k} of categories")
                    bad += compare(f"array {k}", a)
            elif p.suffix == ".csv":
                df = pd.read_csv(p, encoding="utf-8-sig", dtype=str, keep_default_na=False)
                for c in df.columns:
                    vals = df[c]
                    if excepted(r, c):
                        rows = df.to_dict("records")
                        if len(df) != 30 or (any(x[c] for x in rows) and {x.get("scenario_id"): x[c] for x in rows} != cat_of):
                            bad.append(f"column {c} is not blank and differs from the 30 scenario categories")
                        for x in rows:
                            sid = x.get("scenario_id")
                            for k in ("test_row_index", "test_id"):
                                if k in x and sid in scen and str(scen[sid][k]) != x[k]:
                                    bad.append(f"{k} of {sid} differs from the pinned flow")
                        continue
                    named = (c in LABEL_KEYS and under_results) or (p.name == ABLATION and c in ABLATION_EMPTY)
                    if named and (vals != "").any():
                        bad.append(f"column {c}")
                    elif c not in PREDICTED_FIELDS and vals.isin(CATS).any():
                        bad.append(f"column {c} holds category names")
                    bad += compare(f"column {c}", vals.values)
            elif p.suffix == ".json":
                obj = json.loads(p.read_text("utf-8"))
                found = []

                def walk(o, parent=None):
                    if isinstance(o, dict):
                        for k, v in o.items():
                            if excepted(r, k):
                                if k == "true_category":
                                    sid = o.get("scenario_id", parent)
                                    if v != "" and cat_of.get(sid) != v:
                                        found.append(f"{k} of {sid} not blank and not the scenario category")
                                    found.extend(check_flow_ids(o, sid, k))
                                elif {"scenario": o.get("scenario")} not in train or any(x != "" for x in v):
                                    found.append(f"{k} not blank")
                            elif k in LABEL_KEYS and v not in (None, [], "") and under_results:
                                found.append(k)
                            elif isinstance(v, str) and v in CATS and k not in PREDICTED_FIELDS:
                                found.append(f"{k} holds a category name")
                            elif isinstance(v, list) and any(isinstance(x, str) and x in CATS for x in v) and not (
                                    k in CLASS_LISTS and len(set(map(str, v))) == len(v)):
                                found.append(f"{k} lists category names")
                            if isinstance(v, list) and v and all(isinstance(x, (int, float, str)) and not isinstance(x, bool)
                                                                 for x in v):
                                found.extend(compare(f"list {k}", v))
                            walk(v, k)
                    elif isinstance(o, list):
                        for x in o:
                            if isinstance(x, (dict, list)):
                                walk(x, parent)
                walk(obj)
                if excepted(r, "true_category"):
                    objs = []

                    def collect(o):
                        if isinstance(o, dict):
                            if "true_category" in o:
                                objs.append(o)
                            for v in o.values():
                                collect(v)
                        elif isinstance(o, list):
                            for v in o:
                                collect(v)
                    collect(obj)
                    pj = jobj.get(p.name, {"count": -1, "keys": []})
                    if len(objs) != pj["count"]:
                        found.append(f"{len(objs)} objects with true_category, pinned {pj['count']}")
                    extra = {k for o in objs for k in o} - set(pj["keys"])
                    if extra:
                        found.append(f"keys {sorted(extra)} beside true_category")
                if excepted(r, "training_labels"):
                    if len(re.findall(r'"training_labels"', p.read_text("utf-8"))) != len(train):
                        found.append("training_labels occurs more often than pinned")
                if p.name == CROSS and isinstance(obj, dict) and obj.get("illustrative_examples"):
                    found.append("illustrative_examples")
                bad += sorted(set(found))
            elif p.suffix in TEXT_SUFFIXES or p.suffix == ".cff":
                for n, line in enumerate(p.read_text("utf-8", errors="replace").splitlines(), 1):
                    toks = line.split()
                    if not any(t.strip("(),.;:|*`'\"") in CATS for t in toks):
                        continue
                    ids = [t for t in toks if SCENARIO_ID.match(t) or re.fullmatch(r"\d+", t.strip("(),.;:|"))]
                    if not ids:
                        continue
                    if LOG_EXCEPTION.fullmatch(r) and len(toks) > 3 and SCENARIO_ID.match(toks[1]) \
                            and toks[2] in ("-", cat_of.get(toks[1])) and re.fullmatch(r"\d+", toks[0]):
                        continue
                    bad.append(f"line {n}: a category name beside an identifier")
        except Exception as e:                                         # unreadable or refused file
            bad.append(f"not checked ({type(e).__name__}: {e})")
        if bad:
            problems.append(f"{r}: {'; '.join(bad[:6])}{' ...' if len(bad) > 6 else ''}")
    for x in problems:
        print("LABEL PRESENT:", x)
    print("check:", "no UNSW-NB15 label found outside the 30 scenario categories and the one training label pinned in "
          "the manifest" + (" (also compared with the dataset)" if truths else "") if not problems
          else f"{len(problems)} file(s) hold labels or could not be checked")
    return 1 if problems else 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if "--data" in sys.argv and (sys.argv.index("--data") + 1 >= len(sys.argv)
                                 or sys.argv[sys.argv.index("--data") + 1].startswith("-")):
        sys.exit("--data needs the path of UNSW_NB15_testing-set.csv")
    data_arg = next((sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == "--data" and i + 1 < len(sys.argv)), None)
    if cmd == "restore":
        restore(data_arg)
    elif cmd == "strip":
        strip(data_arg)
    elif cmd == "check":
        sys.exit(check(data_arg))
    else:
        print(__doc__)
        sys.exit(2)
