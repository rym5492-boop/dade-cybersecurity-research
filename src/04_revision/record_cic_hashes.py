"""Record the full SHA-256 and size of the two third-party CIC files (added 6 December 2026).

r23 could not read these files in the cloud workspace, so results/revision/r23_provenance_manifest.json holds no hash
for them and reproduce.py printed only the first 16 characters of the values it found. Run this once on the computer
that holds the files used for the thesis (data/ or the repository root):

    python src/04_revision/record_cic_hashes.py

It writes results/revision/r23_cic_hashes.json; reproduce.py then checks both files against it. Nothing else changes.
"""
import datetime
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NAMES = ["cicids2017_cleaned.csv", "balanced_7classes_500000_each.csv"]
out = {"about": "SHA-256 of the two third-party CIC files as used for the thesis, recorded on the first author's computer",
       "recorded": datetime.date.today().isoformat(), "files": {}}
for name in NAMES:
    p = next((c for c in (ROOT / "data" / name, ROOT / name) if c.exists()), None)
    if p is None:
        raise SystemExit(f"{name} not found in data/ or the repository root; nothing written.")
    h, lines = hashlib.sha256(), 0
    with open(p, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
            lines += block.count(b"\n")
    out["files"][name] = {"bytes": p.stat().st_size, "lines": lines, "sha256": h.hexdigest()}
    print(name, p.stat().st_size, "bytes", lines, "lines", h.hexdigest())
dst = ROOT / "results" / "revision" / "r23_cic_hashes.json"
dst.write_text(json.dumps(out, indent=1) + "\n", "utf-8")
print("written", dst.relative_to(ROOT))
