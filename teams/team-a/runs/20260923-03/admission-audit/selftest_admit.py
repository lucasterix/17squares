#!/usr/bin/env python3
"""Self-tests of admit_indep.py: Sturm comparator edge cases, the improvement
path (with toy references only, never exposed on the CLI), and a seeded
random stress test of the pair decision against exact contact constructions.

Team A 20260923-03 admission-audit.  Imports only this worker's admit_indep.
Explicit checks (no assert statements), so `python -O` cannot hollow them out.
Run from this directory:  /opt/homebrew/bin/python3 selftest_admit.py
"""
import json
import random
import sys
from fractions import Fraction as F

import admit_indep as A

FAILS = []
COUNT = [0]


def expect(cond, label):
    COUNT[0] += 1
    if not cond:
        FAILS.append(label)
        print("FAIL", label)


def raises(fn, exc):
    try:
        fn()
    except exc:
        return True
    except Exception:
        return False
    return False


def grid(L=5):
    return {"L": str(L), "squares": [{"x": str(F(2 * (k % 5) + 1, 2)), "y": str(F(2 * (k // 5) + 1, 2)),
                                      "cos": "1", "sin": "0"} for k in range(17)]}


def pyth(m, n):
    """Rational unit vector ((m^2-n^2), 2mn)/(m^2+n^2)."""
    h = m * m + n * n
    return F(m * m - n * n, h), F(2 * m * n, h)


def main():
    # --- Sturm comparator: toy references with known roots ---------------------
    r2 = A.Reference((1, 0, -2), 1, 2, "sqrt2")                     # x^2-2
    expect(r2.compare(F(7, 5)) == "less" and r2.compare(F(3, 2)) == "greater", "sqrt2 basic")
    expect(r2.compare(F(141421356, 10 ** 8)) == "less" and r2.compare(F(141421357, 10 ** 8)) == "greater", "sqrt2 tight")
    expect(r2.compare(1) == "less" and r2.compare(2) == "greater" and r2.compare(0) == "less"
           and r2.compare(3) == "greater", "sqrt2 endpoints/outside")
    # zero of an intermediate Sturm polynomial at a query point / at the bracket end
    r3 = A.Reference((1, 0, -3, 0), 1, 2, "sqrt3 (x^3-3x)")         # p'(1)=0 at the lower end
    expect(r3.compare(F(3, 2)) == "less" and r3.compare(F(7, 4)) == "greater", "x^3-3x: sqrt3")
    r3b = A.Reference((1, 0, -3, 0), F(1, 2), 2, "sqrt3 bracket (1/2,2)")
    expect(r3b.compare(1) == "less", "zero of p' at the query point x=1 is dropped")
    r0 = A.Reference((1, 0, -3, 0), F(-1, 2), F(1, 2), "root 0")
    expect(r0.compare(0) == "equal" and r0.compare(F(-1, 4)) == "less" and r0.compare(F(1, 4)) == "greater",
           "rational root inside bracket gives 'equal'")
    expect(r0.compare(F(1, 10 ** 40)) == "greater" and r0.compare(F(-1, 10 ** 40)) == "less", "1e-40 around root 0")
    # rejected references
    expect(raises(lambda: A.Reference((1, 0, -2), -2, 2, "two roots"), A.InternalInconsistency), "two roots rejected")
    expect(raises(lambda: A.Reference((1, 0, -4), 2, 3, "endpoint root"), A.InternalInconsistency), "endpoint root rejected")
    expect(raises(lambda: A.Reference((1, 0, -4, 0, 4), 1, 2, "(x^2-2)^2"), A.InternalInconsistency),
           "non-square-free rejected")
    expect(raises(lambda: A.Reference((1, 0, -2), 2, 1, "empty"), A.InternalInconsistency), "empty bracket rejected")
    # --- U itself: bisection to width 1e-40, both methods agree at every step ---
    U = A.reference_U()
    lo, hi = U.lo, U.hi
    steps = 0
    while hi - lo > F(1, 10 ** 40):
        m = (lo + hi) / 2
        c = U.compare(m)                   # raises if the two exact methods disagree
        if c == "less":
            lo = m
        elif c == "greater":
            hi = m
        else:
            FAILS.append("U rational?")
            break
        steps += 1
    expect(U.compare(lo) == "less" and U.compare(hi) == "greater", "U enclosure consistent")
    print("U in (%s..., %s...) after %d exact bisections" % (str(float(lo))[:16], str(float(hi))[:16], steps))
    for q in (F(9351, 2000), F(11689, 2500), F(46755301, 10 ** 7), F(467553, 10 ** 5), F(73, 16), F(5)):
        print("  compare(%s) = %s" % (q, U.compare(q)))
    expect(U.compare(F(9351, 2000)) == "less" and U.compare(F(11689, 2500)) == "greater", "bracket ends")
    expect(U.compare(F(46755301, 10 ** 7)) == "greater" and U.compare(F(467553, 10 ** 5)) == "less", "P09/V11 sides")
    # --- improvement path via run() with toy references (CLI never exposes this) ---
    raw = json.dumps(grid()).encode()
    t26 = A.Reference((1, 0, -26), 5, F(26, 5), "toy sqrt26")
    t24 = A.Reference((1, 0, -24), F(24, 5), 5, "toy sqrt24")
    t5 = A.Reference((1, -5), 4, 6, "toy 5")
    tin = A.Reference((1, 0, -26), F(49, 10), F(26, 5), "toy sqrt26 wide")
    code, out = A.run(raw, True, reference=t26)
    expect(code == 0 and out["status"] == "FEASIBLE_AND_IMPROVEMENT", "grid at 5 < sqrt26 (L = lo) is an improvement")
    code, out = A.run(raw, True, reference=tin)
    expect(code == 0 and out["L_vs_reference"] == "less", "grid at 5 < sqrt26 decided inside the bracket")
    code, out = A.run(raw, True, reference=t24)
    expect(code == 1 and out["status"] == "FEASIBLE_NOT_IMPROVEMENT", "grid at 5 > sqrt24")
    code, out = A.run(raw, True, reference=t5)
    expect(code == 1 and out["L_vs_reference"] == "equal", "equal is not an improvement")
    code, out = A.run(raw, False, reference=t5)
    expect(code == 0, "feasible without --require-improvement")
    bad = grid(); bad["squares"][1]["x"] = str(F(3, 2) - F(1, 10 ** 30))
    code, out = A.run(json.dumps(bad).encode(), True, reference=t26)
    expect(code == 1 and out["status"] == "VIOLATION", "infeasible below toy reference is exit 1")
    # --- seeded random stress: exact contacts pass, 1e-30 pushes fail --------------
    rng = random.Random(20260923)
    n_ok = n_bad = 0
    for trial in range(400):
        ci, si = pyth(rng.randint(1, 40), rng.randint(0, 40)) if rng.random() < 0.8 else (F(1), F(0))
        cj, sj = pyth(rng.randint(1, 40), rng.randint(0, 40))
        qi = (F(rng.randint(-50, 50), 7), F(rng.randint(-50, 50), 11), ci, si)
        direction = (F(rng.randint(-9, 9)), F(rng.randint(-9, 9)))
        if direction == (0, 0):
            direction = (F(1), F(0))
        # place qj far along direction, then slide it back to the exact first contact
        qj0 = (qi[0] + 5 * direction[0], qi[1] + 5 * direction[1], cj, sj)
        d = (qj0[0] - qi[0], qj0[1] - qi[1])
        ts = []
        for n in (A.frames(qi)[1], A.frames(qi)[2], A.frames(qj0)[1], A.frames(qj0)[2]):
            H = A.half_width(qi, n) + A.half_width(qj0, n)
            dn = abs(A.dot(d, n))
            if dn:
                ts.append(1 - H / dn)
        t = max(ts)
        for extra, want in ((F(0), True), (F(1, 10 ** 30), False), (-F(1, 10 ** 30), True)):
            tt = t + extra
            qj = (qj0[0] - tt * d[0], qj0[1] - tt * d[1], cj, sj)
            gaps = A.pair_gaps(qi, qj)
            sep = max(g[0] for g in gaps) >= 0
            wit = A.overlap_witness(qi, qj)
            expect(sep == want and (wit is None) == sep, "stress trial %d extra %s" % (trial, extra))
            if extra == 0:
                expect(max(g[0] for g in gaps) == 0, "exact contact has max gap 0 (trial %d)" % trial)
            n_ok += sep
            n_bad += not sep
    print("stress: %d separated / %d overlapping pair decisions, each cross-checked by clipping" % (n_ok, n_bad))
    print("selftest: %d checks, %d failures" % (COUNT[0], len(FAILS)))
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
