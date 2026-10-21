"""witness_control.py -- c14r2-merge consistency control against the EXACT relaxation witnesses (own code).

A witness is an exact point of the R14 ^ X14 relaxation (decoupled or coupled) of one structure si for
T squares in given cells with given signs and tilts m (checked exactly by their producers and by the
non-author coupled kernel's kc_witness.py; they are relaxation points, NOT packings).  If our merged
certificates were unsound they could exclude such a point.  For every witness we check, under BOTH
kernels' verdicts:
 (a) each tilt m_i lies in an OPEN leaf (closed interval) of kernel A's recomputed single job
     (si, cell_i, sign_i), i.e. no certified single leaf contains it and the single is not complete;
 (b) no sub-multiset I (|I| >= 2) of the witness has a COMPLETE job with signs s|I in the witness's mode
     (decoupled witness: decoupled jobs; coupled witness: decoupled and coupled jobs), because the
     restriction of the witness to I is a point of that job's relaxation inside its domain.
Witnesses: c14r2-shards/const12/witness, c14r2-shards/mov-coupled/witness, 20260923-01 c14-shards/const-0/witness.
Usage: /opt/homebrew/bin/python3 witness_control.py  -> WITNESS CONTROL PASS / FAIL
"""
import glob
import itertools
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from r2_closure import merged_jobs, verdicts_A, verdicts_B, norm, jl  # noqa: E402

RUNS = os.path.dirname(os.path.dirname(HERE))
DIRS = [os.path.join(RUNS, "20260923-03", "c14r2-shards", "const12", "witness"),
        os.path.join(RUNS, "20260923-03", "c14r2-shards", "mov-coupled", "witness"),
        os.path.join(RUNS, "20260923-01", "c14-shards", "const-0", "witness")]


def parse_cell(s):
    if "e" in s:
        return (int(s[0]), s[1:4], int(s[4]), s[5:8])
    return (int(s[0]), s[1], int(s[2]), s[3])


def main():
    jobs = merged_jobs()
    A, _, _ = verdicts_A(jobs)
    B, _, _ = verdicts_B(jobs)
    fdom = {}
    for lv in ("singles", "msingles"):
        for r in jl(os.path.join(HERE, "kA_out", lv + ".jsonl")).values():
            if r.get("checked") and "FAIL" not in r:
                fdom[(lv[0] == "m", r["si"], norm(r["region"]), r["sign"])] = [(Fr(a), Fr(b)) for a, b in r["open"]]
    idx = {}
    for j, (lv, rec, ch) in jobs.items():
        mv = lv.startswith("m")
        base = lv[1:] if mv else lv
        coupled = base in ("cpairs", "ctriples")
        key = (mv, rec["si"], tuple(sorted(zip((norm(r) for r in rec["regions"]), rec["signs"]))))
        idx.setdefault(key, []).append((j, coupled))
    bad = []
    n = 0
    for d in DIRS:
        for f in sorted(glob.glob(os.path.join(d, "*.json"))):
            w = json.load(open(f))
            n += 1
            if "cells" in w:
                cells = [parse_cell(c) for c in w["cells"]]
                coupled = bool(w.get("coupled"))
            else:
                cells = [norm(r) for r in w["regions"]]
                coupled = w.get("mode") == "coupled"
            mv = any("e" in str(c[1]) for c in cells)
            si, sg, m = w["si"], w["signs"], [Fr(x) for x in w["m"]]
            for i, c in enumerate(cells):
                F = fdom.get((mv, si, c, sg[i]))
                if F is None or not any(a <= m[i] <= b for a, b in F):
                    bad.append((os.path.basename(f), "tilt not in kernel-A F-domain", i))
            for k in range(2, len(cells) + 1):
                for I in itertools.combinations(range(len(cells)), k):
                    key = (mv, si, tuple(sorted((cells[i], sg[i]) for i in I)))
                    for j, cj in idx.get(key, []):
                        if cj and not coupled:
                            continue
                        if A.get(j) or B.get(j):
                            bad.append((os.path.basename(f), "complete job contains the witness restriction", j))
            print(f"{os.path.basename(f)}: si {si} {'coupled' if coupled else 'decoupled'} "
                  f"{len(cells)} squares -> {'ok' if not any(b[0] == os.path.basename(f) for b in bad) else 'VIOLATION'}")
    print("witnesses", n, "violations", len(bad))
    for b in bad:
        print("  ", b)
    print("WITNESS CONTROL PASS" if not bad and n > 0 else "WITNESS CONTROL FAIL")


if __name__ == "__main__":
    main()
