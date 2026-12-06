"""Run the analyses added after the academic review (r28 to r36) and compare each output with the stored one.

Added on 6 December 2026 so that the first author can run r28 to r36 on his own computer, as he did for r01 to r27.
reproduce.py does not run these scripts. This runner does not change the stored results: it copies them aside first,
runs each script, keeps the new output in the report folder, compares it with the stored one, and puts the stored
file back.

    python src/04_revision/run_review_analyses.py            # every script twice (checks that each run repeats)
    python src/04_revision/run_review_analyses.py --once     # every script once
    python src/04_revision/run_review_analyses.py --only=r29_h1_inference,r30_alert_load_and_detector_part

Needs the UNSW-NB15 files UNSW_NB15_training-set.csv and UNSW_NB15_testing-set.csv in data/ (or the repository root)
and the libraries of requirements-lock.txt. The CIC files are not needed; if they are in data/, their full SHA-256 is
recorded as well, because the repository holds only part of it (thesis Table 3.4).

Writes results/reproduction/<date>_<time>_author_r28_r36/ with REPORT.md, summary.json, the console log of each run,
and the new outputs. Zip that folder and send it back.
"""
import datetime
import getpass
import hashlib
import json
import platform
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REV = ROOT / "results" / "revision"
SCRIPTS = ["r28_external_panel_intervals", "r29_h1_inference", "r30_alert_load_and_detector_part",
           "r31_scenario_mls_calibration", "r32_criteria_and_weights_sensitivity", "r33_label_quality",
           "r34_alert_level_checks", "r35_ciciot2023_family_holdout_report", "r36_feedback_round_check"]
UNSW = ["UNSW_NB15_training-set.csv", "UNSW_NB15_testing-set.csv"]
CIC = ["cicids2017_cleaned.csv", "balanced_7classes_500000_each.csv"]
NEEDS_UNSW = {"r30_alert_load_and_detector_part", "r31_scenario_mls_calibration", "r34_alert_level_checks"}
EXPERT = ["ahp_expert_judgments_anonymized.json", "scenario_labels.csv", "external_panel_labels.csv"]  # read by decision_common, which r28 to r36 import


def sha256(path, lf=False):
    h = hashlib.sha256()
    if lf:
        h.update(path.read_bytes().replace(b"\r\n", b"\n"))
    else:
        with open(path, "rb") as f:
            for block in iter(lambda: f.read(1 << 20), b""):
                h.update(block)
    return h.hexdigest()


def find(name):
    for c in (ROOT / "data" / name, ROOT / name):
        if c.exists():
            return c
    return None


def flatten(x, prefix=""):
    if isinstance(x, dict):
        out = {}
        for k, v in x.items():
            out.update(flatten(v, f"{prefix}/{k}"))
        return out
    if isinstance(x, list):
        out = {}
        for i, v in enumerate(x):
            out.update(flatten(v, f"{prefix}[{i}]"))
        return out
    return {prefix: x}


def compare(ref, new):
    """'byte-identical', 'identical values' or the list of differing values (exact comparison)."""
    if ref.read_bytes() == new.read_bytes():
        return "byte-identical", []
    a, b = flatten(json.loads(ref.read_text("utf-8"))), flatten(json.loads(new.read_text("utf-8")))
    diff = []
    for k in sorted(set(a) | set(b)):
        x, y = a.get(k, "MISSING"), b.get(k, "MISSING")
        if x != y:
            diff.append({"key": k, "stored": x, "new": y})
    return ("identical values" if not diff else f"{len(diff)} values differ"), diff


def main():
    once = "--once" in sys.argv
    only = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--only=")), None)
    todo = [s for s in SCRIPTS if only is None or s in only]
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    out = ROOT / "results" / "reproduction" / f"{stamp}_author_r28_r36"
    (out / "stored").mkdir(parents=True)
    (out / "new").mkdir()
    (out / "logs").mkdir()
    package = (ROOT / "PACKAGE_INFO.txt").read_text("utf-8").strip() if (ROOT / "PACKAGE_INFO.txt").exists() else "not recorded"
    lines = [f"# Run of r28 to r36, {stamp}", "",
             f"- Run by: {getpass.getuser()} on {socket.gethostname()} ({platform.platform()})",
             f"- Started: {datetime.datetime.now().isoformat(timespec='seconds')}",
             f"- Python {platform.python_version()}", f"- Package: {package}",
             f"- Runs per script: {1 if once else 2}"]
    env = {"python": platform.python_version(), "platform": platform.platform()}
    for mod in ("numpy", "pandas", "sklearn", "scipy"):
        try:
            v = __import__(mod).__version__
        except ImportError:
            v = "not installed"
        lines.append(f"- {mod} {v}")
        env[mod] = v

    # dataset files
    manifest = json.loads((REV / "r23_provenance_manifest.json").read_text("utf-8"))["datasets"]
    lines += ["", "## Dataset files", "", "| File | Size (bytes) | SHA-256 as found | Matches r23 | SHA-256 with LF endings |",
              "| --- | --- | --- | --- | --- |"]
    data = {}
    for name in UNSW + CIC:
        p = find(name)
        if p is None:
            lines.append(f"| {name} | — | not found | — | — |")
            data[name] = None
            continue
        h = sha256(p)
        rec = manifest.get(name)
        expected = rec.get("sha256") if isinstance(rec, dict) else None
        h_lf = h_crlf = ""
        if name in UNSW:                       # small files: also hash with LF and with CRLF line endings
            raw = p.read_bytes().replace(b"\r\n", b"\n")
            h_lf = hashlib.sha256(raw).hexdigest()
            h_crlf = hashlib.sha256(raw.replace(b"\n", b"\r\n")).hexdigest()
        if expected is None:
            match = "not recorded in r23"
        elif h == expected:
            match = "yes"
        elif expected in (h_lf, h_crlf):
            match = "same content, other line endings"
        else:
            match = "no"
        lines.append(f"| {name} | {p.stat().st_size} | {h} | {match} | {h_lf or '—'} |")
        data[name] = {"size": p.stat().st_size, "sha256": h, "matches_r23": match, "sha256_lf": h_lf}
    missing_unsw = [n for n in UNSW if data[n] is None]

    # runs
    lines += ["", "## Scripts", "",
              "| Script | Run 1 | Seconds | Output compared with the stored one | Run 2 same as run 1 |", "| --- | --- | --- | --- | --- |"]
    results = {}
    for s in todo:
        script = HERE / f"{s}.py"
        stored = REV / f"{s}.json"
        missing_expert = [n for n in EXPERT if find(n) is None]
        if missing_expert:
            lines.append(f"| {s} | not run: coded expert data missing ({', '.join(missing_expert)}) | — | — | — |")
            results[s] = {"status": "not run", "reason": "coded expert data missing"}
            continue
        if s in NEEDS_UNSW and missing_unsw:
            lines.append(f"| {s} | not run: {', '.join(missing_unsw)} missing | — | — | — |")
            results[s] = {"status": "not run", "reason": "UNSW-NB15 files missing"}
            continue
        shutil.copy2(stored, out / "stored" / stored.name)
        runs = []
        for k in (1,) if once else (1, 2):
            t0 = time.time()
            with open(out / "logs" / f"{s}.run{k}.log", "w", encoding="utf-8") as log:
                rc = subprocess.run([sys.executable, str(script)], cwd=str(ROOT), stdout=log, stderr=subprocess.STDOUT).returncode
            secs = round(time.time() - t0, 1)
            new = out / "new" / f"{s}.run{k}.json"
            if rc == 0 and stored.exists():
                shutil.copy2(stored, new)
            runs.append({"exit": rc, "seconds": secs, "sha256": sha256(new) if new.exists() else None})
            shutil.copy2(out / "stored" / stored.name, stored)      # the stored file is put back after every run
        verdict, diff = ("not compared", [])
        first = out / "new" / f"{s}.run1.json"
        if runs[0]["exit"] == 0 and first.exists():
            verdict, diff = compare(out / "stored" / stored.name, first)
            if diff:
                (out / f"{s}.differences.json").write_text(json.dumps(diff, indent=1), "utf-8")
        same = "—" if once else ("yes" if runs[0]["sha256"] and runs[0]["sha256"] == runs[1]["sha256"] else "no")
        lines.append(f"| {s} | exit {runs[0]['exit']} | {runs[0]['seconds']} | {verdict} | {same} |")
        results[s] = {"runs": runs, "comparison": verdict, "n_differences": len(diff), "second_run_identical": same,
                      "stored_sha256": sha256(out / "stored" / stored.name)}
    ok = all(r.get("comparison") in ("byte-identical", "identical values") for r in results.values()) and len(results) == len(todo)
    lines += ["", "## Result", "",
              ("Every script ran, and every output agrees with the stored one." if ok else
               "Not every script ran or agreed with the stored output; see the table and the *.differences.json files."),
              "", f"- Finished: {datetime.datetime.now().isoformat(timespec='seconds')}",
              "- The stored files in results/revision were left as they were; the new outputs are in new/."]
    (out / "REPORT.md").write_text("\n".join(lines) + "\n", "utf-8")
    (out / "summary.json").write_text(json.dumps({"stamp": stamp, "package": package, "environment": env,
                                                  "datasets": data, "scripts": results, "all_agree": ok}, indent=1), "utf-8")
    print("\n".join(lines))
    print(f"\nReport folder: {out}\nZip this folder and send it back.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
