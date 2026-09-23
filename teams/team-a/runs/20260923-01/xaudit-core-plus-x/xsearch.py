"""Counterexample ATTEMPT against Theorems B0/B1 (discovery; HEURISTIC; exact evaluation of every visited point).

Local random search in the exact point relaxation R_cert (xpoint.point_rcert): starting from the known R_cert(noJB)
witnesses (r = 0 and r = 3; the r = 3 one is mapped to r = 0 by y -> V - y), perturb the two squares and accept
a move iff the point stays R_cert(noJB)-feasible and the largest JB row excess decreases.  For r = 1 random exact
points with both squares meeting the band C_1 are sampled and their violated atoms tallied.
A point with zero JB excess that is R_cert(noJB)-feasible would be an exact R_cert witness, i.e. a counterexample
to B0/B1.  Failure to find one proves nothing.
Usage: /opt/homebrew/bin/python3 xsearch.py out/xsearch.json [STEPS]
"""
import json
import math
import os
import random
import sys
from fractions import Fraction as Fr

import xk
import xpoint as xp
from xk import V, G, C

HERE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.join(HERE, "..", "core-plus-x")


def jb_excess(r, A, B):
    return max(xk.sup_sum_hchords([A, B], C[l][0], C[l][1]) - G - (1 if l == r else 0) for l in range(4))


def move(K, rng, sc):
    a = math.atan2(float(K[3]), float(K[2])) + rng.gauss(0, 0.05 * sc)
    a = min(max(a, 0.0), math.pi / 2 - 1e-9)
    t = Fr(math.tan(a / 2)).limit_denominator(10 ** 5)
    n = xk.normal(t)
    dx = Fr(rng.gauss(0, 0.05 * sc)).limit_denominator(10 ** 5)
    dy = Fr(rng.gauss(0, 0.05 * sc)).limit_denominator(10 ** 5)
    return (K[0] + dx, K[1] + dy, n[0], n[1], xk.HALF)


def main():
    steps = int(sys.argv[2]) if len(sys.argv) > 2 else 300
    rng = random.Random(11)
    starts = []
    pw = json.load(open(os.path.join(PROD, "run01_copy", "cands", "PAIRW_p.json")))
    P1, P2 = xp.sq(pw["Q1"]["z"], pw["Q1"]["u"]), xp.sq(pw["Q2"]["z"], pw["Q2"]["u"])
    my = lambda K: xp.sq((K[0], V - K[1]), (K[2], -K[3]))
    starts.append(("PAIR-WITNESS->r0", my(P1), my(P2)))
    for fn in ("ctl_r0_01_plus.json", "ctl_r0_02_plus.json"):
        c = json.load(open(os.path.join(PROD, "controls", fn)))
        starts.append((fn, xp.sq(c["Q1"]["z"], c["Q1"]["u"]), xp.sq(c["Q2"]["z"], c["Q2"]["u"])))
    out = {"r0_local_search": [], "r1_sampling": {}}
    found = []
    for name, A, B in starts:
        assert xp.point_rcert(0, A, B, jb=False)[0]
        best = jb_excess(0, A, B)
        first = best
        acc = 0
        for it in range(steps):
            sc = rng.choice((0.1, 0.3, 1.0))
            A2 = move(A, rng, sc) if rng.random() < 0.7 else A
            B2 = move(B, rng, sc) if rng.random() < 0.7 else B
            e = jb_excess(0, A2, B2)
            if e >= best:
                continue
            if not xp.point_rcert(0, A2, B2, jb=False)[0]:
                continue
            A, B, best = A2, B2, e
            acc += 1
            if best <= 0:
                found.append((name, [str(v) for v in A[:4]], [str(v) for v in B[:4]]))
                break
        out["r0_local_search"].append({"start": name, "JB excess start": float(first), "best": float(best),
                                       "accepted": acc, "steps": steps})
        print(name, "JB excess %.4f -> %.4f (%d accepted)" % (float(first), float(best), acc), flush=True)
    # r = 1 sampling: both squares meeting B x C_1 (anisotropic hitting), random orientation
    tally, feas_nojb = {}, 0
    n1 = 0
    for _ in range(steps * 2):
        Ks = []
        for j in range(2):
            a = rng.uniform(0, math.pi / 2)
            n = xk.normal(Fr(math.tan(a / 2)).limit_denominator(10 ** 4))
            x = Fr(rng.uniform(0.5, float(V) - 0.5)).limit_denominator(10 ** 4)
            y = Fr(rng.uniform(float(C[1][0]) - 0.5, float(C[1][1]) + 0.5)).limit_denominator(10 ** 4)
            Ks.append((x, y, n[0], n[1], xk.HALF))
        n1 += 1
        ok, bad = xp.point_rcert(1, Ks[0], Ks[1], jb=False)
        if ok:
            feas_nojb += 1
            if not [b for b in xp.point_rcert(1, Ks[0], Ks[1], jb=True)[1]]:
                found.append(("r1 sample", [str(v) for v in Ks[0][:4]], [str(v) for v in Ks[1][:4]]))
        for b in bad:
            key = b.split()[0]
            tally[key] = tally.get(key, 0) + 1
    out["r1_sampling"] = {"samples": n1, "R_cert(noJB) feasible": feas_nojb, "violation tally": tally}
    print("r1 sampling:", out["r1_sampling"])
    out["exact R_cert witnesses found (would refute B0/B1)"] = found
    if len(sys.argv) > 1:
        json.dump(out, open(sys.argv[1], "w"), indent=1)
    print("XSEARCH: no R_cert witness found (heuristic, proves nothing)" if not found else "XSEARCH: WITNESS FOUND")


if __name__ == "__main__":
    main()
