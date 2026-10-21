#!/usr/bin/env python3
"""bigdigits_check.py -- adversary-admit, finding R-A (exit-code completeness).

Builds mut/bigdigits/B<E>.json: 17 squares on a 1.2-spaced grid in [0,6]^2, square k rotated by
tan(theta_k/2) = (k+1)/10^E, so cos/sin have ~2E-digit denominators (within admit_indep's
documented 4000-digit bound for E <= 1999).  PROOF OF FEASIBILITY (all E >= 1): |c|+|s| <= 1+2t_k
< 6/5, so square k lies in the closed axis box of half-width (|c|+|s|)/2 < 3/5 about its centre
(3/5+6i/5, 3/5+6j/5); these boxes lie in [0,6]^2 and have pairwise disjoint interiors.
Runs the verbatim object copy and the auditor's one-line repair (admit_indep_repairA.py) as
subprocesses; optionally (--bf) the brute force.  Expected: object INTERNAL_ERROR exit 2 for
E=1100, repair exit 0.
Replay (from this directory):  /opt/homebrew/bin/python3 bigdigits_check.py [E] [--bf]
"""
import json
import os
import subprocess
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
PY = "/opt/homebrew/bin/python3"


def build(E):
    rows = []
    for k in range(17):
        t = F(k + 1, 10 ** E)
        c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
        rows.append({"x": str(F(3, 5) + F(6, 5) * (k % 5)), "y": str(F(3, 5) + F(6, 5) * (k // 5)),
                     "cos": str(c), "sin": str(s)})
    path = os.path.join(HERE, "mut", "bigdigits", "B%d.json" % E)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        json.dump({"L": "6", "squares": rows}, fh)
    return path, max(len(str(F(r["cos"]).denominator)) for r in rows)


def main():
    E = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 1100
    path, nd = build(E)
    print("B%d: max denominator digits %d" % (E, nd))
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    for prog in ("admit_indep.py", "admit_indep_repairA.py"):
        r = subprocess.run([PY, os.path.join(HERE, "object_copy", prog), path], capture_output=True, env=env)
        out = json.loads(r.stdout.decode())
        print("%-24s exit=%d status=%s %s" % (prog, r.returncode, out.get("status"), out.get("error", "")[:90]))
    if "--bf" in sys.argv:
        import bf_indep as BF
        L, sq = BF.load(path)
        w, p = BF.geometry(L, sq)
        print("bf: walls=%d pairs=%d feasible=%s" % (len(w), len(p), not w and not p))


if __name__ == "__main__":
    main()
