#!/usr/bin/env python3
"""O2 package check (not part of the original checker code): the per-interval minima of path B (src/pathb.py,
independent code) must equal those of path A on every interval path B computed (160 intervals: 64 + 96).
Usage (cwd = phase2/S8/s8-kleddamag): pathb_vs_patha.py out/pathA_full_T464002.jsonl out/pathB_64.jsonl out/pathB_extra96.jsonl"""
import json, sys

A = {}
for line in open(sys.argv[1]):
    d = json.loads(line)
    if d.get("kind") == "interval":
        A[d["idx"]] = d["min"]
B = {}
for f in sys.argv[2:]:
    for line in open(f):
        d = json.loads(line)
        if d.get("kind") == "interval":
            B[d["idx"]] = d["min"]
agree = sum(1 for i, m in B.items() if A.get(i) == m)
bad = sorted(i for i, m in B.items() if A.get(i) != m)
print("path B intervals %d, agree with path A %d" % (len(B), agree))
if bad:
    print("DISAGREE at", bad[:20])
ok = len(B) == 160 and agree == 160 and len(A) == 2048
print("AGREE OK" if ok else "AGREE FAILED")
sys.exit(0 if ok else 1)
