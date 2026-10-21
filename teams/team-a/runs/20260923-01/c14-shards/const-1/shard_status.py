"""shard_status.py (shard const-1, NEW; producer-side progress, information only)."""
import json
import os
jobs = {}
for lv in ("pairs", "cpairs", "triples", "ctriples"):
    p = os.path.join("certs", lv + "_summary.json")
    if os.path.exists(p):
        for r in json.load(open(p)):
            jobs[r["job"]] = r
want = json.load(open("jobs_pairs_A.json"))
import c14x_run as R
by = {}
for lv, si, rs, sg, d in want:
    n = R.job_name(lv, si, [tuple(r) for r in rs], sg)
    st = "todo" if n not in jobs else ("C" if not jobs[n]["open"] else "INC")
    by.setdefault(si, {}).setdefault(st, []).append(n)
for si in sorted(by):
    print(si, {k: len(v) for k, v in by[si].items()}, [n for n in by[si].get("INC", [])])
print("other levels:", [(n, "C" if not r["open"] else "INC") for n, r in jobs.items() if not n.startswith("pairs")])
