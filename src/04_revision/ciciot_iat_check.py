"""CICIoT2023 subsample: are the window timestamps behind IAT Unix times in seconds? (5 Dec 2026)
In the authors' extraction code IAT and flow duration are both differences of DPKT packet timestamps, which DPKT gives
in seconds since 1970. In the published files IAT is about 8.3e7, which looks like a timestamp divided by 20 or by 10
(a known side effect of how the code resets its counters). If IAT x 20 (or x 10) falls on dates in 2022/2023 for every
class, the version that wrote the files used timestamps in seconds; read as milliseconds the same numbers would fall in
January 1970, weeks after the Unix epoch.
This supports, but does not prove, that flow_duration (a difference of the same timestamps) is in seconds.
Usage: python ciciot_iat_check.py PATH_TO\\balanced_7classes_500000_each.csv"""
import datetime as dt
import sys

import numpy as np
import pandas as pd

p = sys.argv[1]
d = pd.read_csv(p, usecols=["IAT", "flow_duration", "MappedLabel"])
print("rows", len(d))


def date(x):
    try:
        return dt.datetime.fromtimestamp(float(x), dt.timezone.utc).strftime("%Y-%m-%d")
    except (OverflowError, OSError, ValueError):
        return "out of range"


rows = []
for cls, g in [("ALL", d)] + sorted(d.groupby("MappedLabel"), key=lambda t: t[0]):
    v = g["IAT"].to_numpy(float)
    nz = v[v > 0]
    q = np.percentile(nz, [1, 25, 50, 75, 99]) if len(nz) else [np.nan] * 5
    rows.append((cls, len(g), round(float((v == 0).mean()), 4), [f"{x:.6g}" for x in q],
                 [date(x * 20) for x in q], [date(x * 10) for x in q], f"{np.nanmax(v):.6g}"))
for r in rows:
    print(f"{r[0]:12s} n={r[1]:>9,} share IAT=0: {r[2]}")
    print(f"   IAT>0 percentiles 1/25/50/75/99: {r[3]}   max {r[6]}")
    print(f"   x20 as Unix seconds: {r[4]}")
    print(f"   x10 as Unix seconds: {r[5]}")
