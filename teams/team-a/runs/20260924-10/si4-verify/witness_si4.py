"""witness_si4.py -- si4-verify: the merge's witness control extended to the round-3 jobs (own code).
witness_control.py (c14r2-merge) flags a complete job only if its key (moving?, si, {(cell, sign)}) equals the
restriction of a witness, so a job of structure si can only conflict with a witness of the same si.  This lists
every witness's si and checks that none is si 4: then the 10 round-3 si-4 jobs cannot contain any witness
restriction, and the merge's WITNESS CONTROL PASS (replayed unchanged, its inputs pinned by HASHES.txt) carries over.
Usage: /opt/homebrew/bin/python3 witness_si4.py -> WITNESS SI4 PASS / FAIL
"""
import glob
import json
import os
HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.normpath(os.path.join(HERE, "..", ".."))
DIRS = [os.path.join(RUNS, "20260923-03", "c14r2-shards", "const12", "witness"),
        os.path.join(RUNS, "20260923-03", "c14r2-shards", "mov-coupled", "witness"),
        os.path.join(RUNS, "20260923-01", "c14-shards", "const-0", "witness")]
sis = {}
for d in DIRS:
    for f in sorted(glob.glob(os.path.join(d, "*.json"))):
        w = json.load(open(f))
        mv = "regions" in w and any("e" in str(r[1]) for r in w["regions"]) or \
            "cells" in w and any("e" in c for c in w["cells"])
        sis.setdefault((("moving" if mv else "constant"), w["si"]), []).append(os.path.basename(f))
n = sum(len(v) for v in sis.values())
print("witnesses", n, {f"{k[0]} si {k[1]}": len(v) for k, v in sorted(sis.items())})
ok = n == 23 and not any(k == ("moving", 4) for k in sis)
print("WITNESS SI4 PASS (no moving si-4 witness; round-3 si-4 jobs cannot contain a witness restriction)" if ok
      else "WITNESS SI4 FAIL")
