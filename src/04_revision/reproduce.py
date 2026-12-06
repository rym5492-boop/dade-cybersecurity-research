"""
Independent re-run of the whole revised analysis on the author's own computer
(supervisor review of 30 October 2026, P0-6: "Document what the AI tool executed versus what the student
independently reproduced").

Usage, from the repository root, with the dataset files in data/ (see the main README):
    python src/04_revision/reproduce.py            # every script whose data are present
    python src/04_revision/reproduce.py --cic-only # only r07, r08, r12, r22 (the scripts that need the CIC files)
    python src/04_revision/reproduce.py --only=r25_decision_sensitivity,r26_ttl_and_label_conflicts

What it does:
  1. records who ran it, where and with which software versions;
  2. checks the SHA-256 of the dataset files against the values recorded in r23_provenance_manifest.json;
  3. puts the UNSW-NB15 labels that the stored model-score files no longer hold back into them from your copy of
     UNSW_NB15_testing-set.csv (unsw_labels.py restore, which checks them before writing);
  4. copies results/revision to results/reproduction/<timestamp>/reference (the stored results);
  5. runs every script in order and keeps its console output;
  6. compares every file each script writes (under results/revision, and the two it writes to data/) with the stored
     version (numbers equal within 1e-9; run times ignored; CSV, NPZ and text files by content, see compare_outputs.py),
     and reports any stored result file of the script (rNN_*, the figures of r15) that the run did not rewrite;
  7. removes those labels again from every file under results/ (unsw_labels.py strip), also if a step fails, and
     then writes results/reproduction/<timestamp>/REPRODUCTION_REPORT.md, which ends with two separate sections:
     Completeness (did every script run, and was every expected result file rewritten and compared?) and Agreement
     (which scripts gave a result that differs from the stored one?). The figures of r15 are redrawn and not compared;
     r23, r24 (Figures 6 to 9), r27 and the helper scripts are not run.
Nothing is uploaded anywhere. Commit the report folder only if you want it to be public.
"""
import datetime
import getpass
import hashlib
import json
import os
import platform
import shutil
import socket
import subprocess
import sys
from pathlib import Path

from compare_outputs import compare as content_compare
from unsw_labels import restore as restore_labels, strip as strip_labels

ROOT = Path(__file__).resolve().parents[2]
REV = ROOT / "results" / "revision"
SRC = ROOT / "src" / "04_revision"
ORDER = ["r01_unsw_detection", "r02_calibration", "r03_attack_category_severity", "r04_ablation_leakage_audit",
         "r05_nslkdd_official_split", "r06_ahp_robustness", "r07_cross_dataset_v2", "r08_cicids2017_holdout_v2",
         "r09_build_scenarios", "r10_decision_evaluation", "r11_unsw_duplicates", "r12_dataset_manifest",
         "r13_external_panel", "r14_final_checks", "r15_figures", "r16_level_bounds", "r17_base_rate_thresholds",
         "r18_threshold_study", "r19_ablation_and_paired", "r20_error_propagation", "r21_panel_audit",
         "r22_cross_dataset_audit", "r25_decision_sensitivity", "r26_ttl_and_label_conflicts"]
CIC = {"r07_cross_dataset_v2", "r08_cicids2017_holdout_v2", "r12_dataset_manifest", "r22_cross_dataset_audit"}
IGNORE_KEYS = ("seconds", "platform", "python")
# results of compare() and compare_outputs.compare() that mean "same as the stored file"; anything else is a difference
SAME = ("identical", "byte-identical", "same content", "same text")
FIGURE = "figure file, not compared"
NEW = "new output (no stored version)"
FIGS = {"r15_figures": ["fig4_ahp_weights.png", "fig5_decision_differences.png"]}   # r15 draws Figures 4 and 5 only
DATA_OUT = {"r10_decision_evaluation": ["scenario_labels_TEMPLATE.csv"],         # outputs written to data/
            "r13_external_panel": ["external_reference_labels.csv"]}
DATA = ROOT / "data"
UNSW = ["UNSW_NB15_training-set.csv", "UNSW_NB15_testing-set.csv"]
NEEDS = {"r01_unsw_detection": UNSW, "r02_calibration": UNSW, "r03_attack_category_severity": UNSW,
         "r04_ablation_leakage_audit": UNSW, "r05_nslkdd_official_split": ["KDDTrain+.txt", "KDDTest+.txt"],
         "r07_cross_dataset_v2": UNSW + ["cicids2017_cleaned.csv", "balanced_7classes_500000_each.csv"],
         "r08_cicids2017_holdout_v2": ["cicids2017_cleaned.csv"], "r09_build_scenarios": UNSW, "r11_unsw_duplicates": UNSW,
         "r12_dataset_manifest": UNSW + ["KDDTrain+.txt", "KDDTest+.txt", "cicids2017_cleaned.csv", "balanced_7classes_500000_each.csv"],
         "r17_base_rate_thresholds": UNSW, "r20_error_propagation": [UNSW[1]],   # r20 reads the test labels (restore)
         "r22_cross_dataset_audit": UNSW + ["cicids2017_cleaned.csv", "balanced_7classes_500000_each.csv"],
         "r26_ttl_and_label_conflicts": UNSW}
EXPERT = ["ahp_expert_judgments_anonymized.json", "scenario_labels.csv", "external_panel_labels.csv"]  # coded expert data: not in the public release v2.2.0 (docs/REDACTION.md)
for _s in ("r06_ahp_robustness", "r10_decision_evaluation", "r13_external_panel", "r14_final_checks",
           "r16_level_bounds", "r18_threshold_study", "r19_ablation_and_paired", "r20_error_propagation",
           "r21_panel_audit", "r25_decision_sensitivity"):
    NEEDS[_s] = NEEDS.get(_s, []) + EXPERT     # these read it directly or through decision_common


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def leaves(x, p=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, f"{p}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, f"{p}[{i}]")
    else:
        yield p, x


def compare(ref, new):
    if not ref.exists():
        return "new output (no stored version)"
    if ref.suffix == ".json":
        a, b = dict(leaves(json.loads(ref.read_text("utf-8")))), dict(leaves(json.loads(new.read_text("utf-8"))))
        diff = []
        for k in set(a) | set(b):
            if k.rsplit("/", 1)[-1] in IGNORE_KEYS:   # run times and environment only (the last key)
                continue
            x, y = a.get(k, "MISSING"), b.get(k, "MISSING")
            if isinstance(x, (int, float)) and isinstance(y, (int, float)) and not isinstance(x, bool):
                if abs(x - y) > 1e-9 or (x != x) != (y != y):   # a NaN differs from any number
                    diff.append((k, x, y))
            elif x != y:
                diff.append((k, x, y))
        return "identical" if not diff else f"{len(diff)} values differ, e.g. {diff[:3]}"
    if ref.read_bytes() == new.read_bytes():
        return "byte-identical"
    return content_compare(ref, new)       # CSV, NPZ and text compared by content (compare_outputs.py)


OUT = None
# full SHA-256 of the two CIC files, recorded on the first author's computer by record_cic_hashes.py (6 Dec 2026)
_CIC = REV / "r23_cic_hashes.json"
CIC_HASHES = ({k: v["sha256"] for k, v in json.loads(_CIC.read_text("utf-8"))["files"].items()} if _CIC.exists() else {})


def put_back(out):
    """Keep the stored results unchanged (added 6 December 2026): every result file a script rewrote is kept in the
    report folder (outputs/, data outputs as outputs/data_<name>) and the stored version is put back from the copy
    taken before the run (reference/, reference_data/). Called after all scripts, so later scripts still read the
    fresh outputs of earlier ones, and also if the run stops early."""
    if out is None or not (out / "reference").exists():
        return 0
    keep = out / "outputs"
    keep.mkdir(exist_ok=True)
    n = 0
    ref = out / "reference"
    for p in sorted(REV.rglob("*")):
        if not p.is_file():
            continue
        rp = ref / p.relative_to(REV)
        if rp.exists() and rp.read_bytes() == p.read_bytes():
            continue
        dst = keep / p.relative_to(REV)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dst)
        if rp.exists():
            shutil.copy2(rp, p)
        else:
            p.unlink()
        n += 1
    for name in sum(DATA_OUT.values(), []):
        rp, p = out / "reference_data" / name, DATA / name
        if rp.exists() and p.exists() and rp.read_bytes() != p.read_bytes():
            shutil.copy2(p, keep / f"data_{name}")
            shutil.copy2(rp, p)
            n += 1
    return n


def run(labels_note):
    gaps = {"not run": [], "failed": [], "not compared": [], "ran": [], "same": [], "differ": [], "figures": [],
            "missing": []}
    cic_only = "--cic-only" in sys.argv
    only = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--only=")), None)
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    out = ROOT / "results" / "reproduction" / stamp
    global OUT
    OUT = out
    shutil.copytree(REV, out / "reference")
    (out / "reference_data").mkdir()
    for name in sum(DATA_OUT.values(), []):
        if (DATA / name).exists():
            shutil.copy2(DATA / name, out / "reference_data" / name)
    # the result files each script is expected to rewrite: its stored files rNN_*, the figures of r15, its data/ outputs
    expected = {s: sorted(p.name for p in REV.glob(f"{s[:4]}*") if p.is_file()) + FIGS.get(s, [])
                + [f"data/{n}" for n in DATA_OUT.get(s, [])] for s in ORDER}
    lines = [f"# Reproduction report {stamp}", "",
             f"- Run by: {getpass.getuser()} on {socket.gethostname()} ({platform.platform()})",
             f"- Started: {datetime.datetime.now().isoformat(timespec='seconds')}",
             f"- Python {platform.python_version()}", f"- {labels_note}"]
    for mod in ("numpy", "pandas", "sklearn", "scipy", "matplotlib"):
        try:
            lines.append(f"- {mod} {__import__(mod).__version__}")
        except ImportError:
            lines.append(f"- {mod} not installed")
    manifest = json.loads((REV / "r23_provenance_manifest.json").read_text("utf-8"))["datasets"]
    lines += ["", "## Dataset files", "", "| File | Expected SHA-256 | Found | Match |", "| --- | --- | --- | --- |"]
    present = set()
    for name, rec in manifest.items():
        p = next((c for c in (ROOT / name, ROOT / "data" / name) if c.exists()), None)
        if p is None:
            lines.append(f"| {name} | {rec if isinstance(rec, str) else rec['sha256'][:16] + '...'} | missing | |")
            continue
        present.add(name)
        h = sha256(p)
        exp = rec["sha256"] if isinstance(rec, dict) else CIC_HASHES.get(name, "(not recorded)")
        lines.append(f"| {name} | {exp[:16]}... | {h[:16]}... | {'yes' if h == exp else ('recorded now' if exp.startswith('(') else 'NO')} |")
    present.update(n for n in EXPERT if (DATA / n).exists())          # coded expert data, when the user has it
    lines += ["", "## Scripts", "", "| Script | Exit | Seconds | Output comparison |", "| --- | --- | --- | --- |"]
    for s in ORDER:
        if (cic_only and s not in CIC) or (only and s not in only):
            gaps["not run"].append(f"{s} (not selected)")
            continue
        missing = [f for f in NEEDS.get(s, []) if f not in present]
        if missing:
            gaps["not run"].append(f"{s} (data missing)")
            lines.append(f"| {s} | skipped | | data missing: {', '.join(missing)} (stored results kept) |")
            print(s, "skipped, missing", missing)
            continue
        before = {p.name: p.stat().st_mtime for p in REV.glob("*") if p.is_file()}
        before_data = {n: (DATA / n).stat().st_mtime for n in DATA_OUT.get(s, []) if (DATA / n).exists()}
        t0 = datetime.datetime.now()
        r = subprocess.run([sys.executable, f"{s}.py"], cwd=SRC, capture_output=True, text=True)
        sec = (datetime.datetime.now() - t0).total_seconds()
        (out / f"log_{s}.txt").write_text(r.stdout + "\n" + r.stderr, "utf-8")
        changed = [p for p in REV.glob("*") if p.is_file() and before.get(p.name) != p.stat().st_mtime]
        results = [(p.name, compare(out / "reference" / p.name, p)) for p in changed]
        results += [(f"data/{n}", compare(out / "reference_data" / n, DATA / n)) for n in DATA_OUT.get(s, [])
                    if (DATA / n).exists() and before_data.get(n) != (DATA / n).stat().st_mtime]
        missing = [n for n in expected[s] if n not in {r[0] for r in results}]
        if missing:
            gaps["missing"].append(f"{s} ({', '.join(missing)})")
        comp = "; ".join(f"{n}: {c}" for n, c in results) or "no output written"
        gaps["ran"].append(s)
        if r.returncode != 0:
            gaps["failed"].append(f"{s} (exit {r.returncode})")
        if "no output written" in comp or "new output (no stored version)" in comp or missing:
            gaps["not compared"].append(s)
        if missing:
            comp += f"; expected but not rewritten: {', '.join(missing)}"
        if any(c.startswith(SAME) for _, c in results):
            gaps["same"].append(s)
        if any(c.startswith(FIGURE) for _, c in results):
            gaps["figures"].append(s)
        if any(not c.startswith(SAME + (FIGURE, NEW)) for _, c in results):
            gaps["differ"].append(s)
        lines.append(f"| {s} | {r.returncode} | {sec:.0f} | {comp} |")
        print(s, r.returncode, round(sec), comp[:160])
    lines += ["", f"Finished {datetime.datetime.now().isoformat(timespec='seconds')}."]
    return out, lines, gaps


def main():
    have_unsw = any(c.exists() for c in (ROOT / UNSW[1], ROOT / "data" / UNSW[1]))
    labels_note = "UNSW-NB15 labels not put back (UNSW_NB15_testing-set.csv missing); r20 is skipped"
    absent = []
    if have_unsw:
        n_restored, absent = restore_labels(quiet=True)     # stops before writing anything if a check fails
        labels_note = (f"UNSW-NB15 labels put back into {n_restored} stored file(s) from the local copy of the dataset "
                       "and checked (unsw_labels.py restore)"
                       + (f"; {len(absent)} file(s) listed in the manifest not present" if absent else ""))
    try:
        out, lines, gaps = run(labels_note)
    finally:
        n_kept = put_back(OUT)                       # the stored results stay as they were
        if have_unsw:
            strip_labels(quiet=True)
    lines += ["", f"{n_kept} rewritten result file(s) kept in outputs/ of this folder; the stored files were put back "
                  "unchanged."]
    if have_unsw:
        lines += ["", "The UNSW-NB15 labels were then removed again from every file under results/ (unsw_labels.py "
                      "strip); run unsw_labels.py restore before working on the stored results."]
    stored_absent = [a for a in absent if a.startswith("results/revision/")]
    complete = not (gaps["not run"] or gaps["failed"] or gaps["not compared"] or stored_absent)
    failed = [f.split(" (exit")[0] for f in gaps["failed"]]
    lines += ["", "## Completeness", "",
              f"- Scripts not run: {', '.join(gaps['not run']) or 'none'}",
              f"- Scripts that failed: {', '.join(gaps['failed']) or 'none'}",
              f"- Scripts with an output that could not be compared with a stored one: {', '.join(gaps['not compared']) or 'none'}",
              f"- Expected result files that a script did not rewrite: {', '.join(gaps['missing']) or 'none'}",
              f"- Stored model-score files missing: {', '.join(stored_absent) or 'none'}",
              f"- Copies in other report folders not present: {len(absent) - len(stored_absent)}",
              "- Complete run of all 24 scripts, every expected result file rewritten and compared (the figures of r15 "
              "are redrawn, not compared; r23, r24, r27 and the helper scripts are not run): " + ("yes." if complete else "no."),
              "", "## Agreement with the stored results", "",
              "A complete run means only that every script ran and that each result file was compared with the stored "
              "one; whether the results agree is stated here.", "",
              f"- Scripts run: {len(gaps['ran'])} of {len(ORDER)}",
              f"- Scripts whose result files all agree with the stored ones (numbers within 1e-9, text and CSV by "
              f"content): {len([s for s in gaps['same'] if s not in gaps['differ'] + gaps['not compared'] + failed])}",
              f"- Scripts with at least one result file that differs from the stored one (details in the table "
              f"above): {', '.join(gaps['differ']) or 'none'}",
              f"- Scripts whose figures were redrawn and not compared (drawn from compared result files): "
              f"{', '.join(gaps['figures']) or 'none'}",
              f"- Scripts not assessed here (failed, or an output not compared): "
              f"{', '.join(dict.fromkeys(failed + gaps['not compared'])) or 'none'}"]
    (out / "REPRODUCTION_REPORT.md").write_text("\n".join(lines) + "\n", "utf-8")
    print("Report:", out / "REPRODUCTION_REPORT.md")


if __name__ == "__main__":
    main()
