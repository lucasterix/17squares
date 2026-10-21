"""Positive controls for the auditor's kernel xk.py (and hence for the kill tests it re-implements).

Witnesses W = exact points of the p-free relaxation R_cert WITHOUT the JB row budgets (checked exactly by
xpoint.point_rcert): PAIR-WITNESS (r = 3), its reflection y -> V - y (r = 0), the producer's two r = 0 controls,
and random exact perturbations of these that remain R_cert(noJB)-feasible.  For every witness and every depth
k = 0..22, the dyadic boxes containing it (Q1 in root 1 after the mirror x -> V - x if needed) must
  (a) never be killed with JB off, and
  (b) with JB on, be killed only by the row-budget test P4 (every other atom holds at the witness).
Usage: /opt/homebrew/bin/python3 xcontrols.py out/xcontrols.json   Expected last line: XCONTROLS PASSED
"""
import json
import math
import os
import random
import sys
from fractions import Fraction as Fr

import xk
import xpoint as xp
from xk import V

HERE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.join(HERE, "..", "core-plus-x")


def tpar(K):
    c, g = K[2], K[3]
    return g / (1 + c)          # tan(a/2) with (c, g) = (cos a, sin a)


def boxes_containing(root, K, kmax):
    t, x, y = tpar(K), K[0], K[1]
    out = []
    for k in range(kmax + 1):
        bx = [root]
        for (lo, hi), v in zip(xk.RT[root], (t, x, y)):
            w = (hi - lo) / 2 ** k
            i = int((v - lo) // w)
            i = min(max(i, 0), 2 ** k - 1)
            assert lo + i * w <= v <= lo + (i + 1) * w
            bx += [k, i]
        out.append(tuple(bx))
    return out


def mirror_x(K):
    return xp.sq((V - K[0], K[1]), (-K[2], K[3]))


def mirror_y(K):
    return xp.sq((K[0], V - K[1]), (K[2], -K[3]))


def perturb(K, rng, eps):
    a = math.atan2(float(K[3]), float(K[2])) + rng.uniform(-eps, eps)
    t = Fr(math.tan(a / 2)).limit_denominator(10 ** 5)
    n = xk.normal(t)
    return (K[0] + Fr(rng.randrange(-1000, 1001), 10 ** 6) * int(eps * 1000),
            K[1] + Fr(rng.randrange(-1000, 1001), 10 ** 6) * int(eps * 1000), n[0], n[1], xk.HALF)


def main():
    rng = random.Random(7)
    xk.roots()
    base = []
    pw = json.load(open(os.path.join(PROD, "run01_copy", "cands", "PAIRW_p.json")))
    P1, P2 = xp.sq(pw["Q1"]["z"], pw["Q1"]["u"]), xp.sq(pw["Q2"]["z"], pw["Q2"]["u"])
    base.append(("PAIR-WITNESS r=3", 3, P1, P2))
    base.append(("PAIR-WITNESS reflected r=0", 0, mirror_y(P1), mirror_y(P2)))
    for fn in ("ctl_r0_01_plus.json", "ctl_r0_02_plus.json"):
        c = json.load(open(os.path.join(PROD, "controls", fn)))
        base.append((fn + " r=0", 0, xp.sq(c["Q1"]["z"], c["Q1"]["u"]), xp.sq(c["Q2"]["z"], c["Q2"]["u"])))
    wit = []
    for name, r, A, Bq in base:
        feas, why = xp.point_rcert(r, A, Bq, jb=False)
        assert feas, (name, why)
        wit.append((name, r, A, Bq))
    # random exact perturbations that stay feasible
    tries = 0
    extra = 0
    while extra < 24 and tries < 400:
        tries += 1
        name, r, A, Bq = base[tries % len(base)]
        eps = rng.choice((0.002, 0.01, 0.03))
        A2, B2 = perturb(A, rng, eps), perturb(Bq, rng, eps)
        feas, _ = xp.point_rcert(r, A2, B2, jb=False)
        if feas:
            wit.append(("perturbed %s #%d" % (name, extra), r, A2, B2))
            extra += 1
    ok = True
    rep = []
    for name, r, A, Bq in wit:
        if A[0] > V / 2:
            A, Bq = Bq, A
        if A[0] > V / 2:
            A, Bq = mirror_x(A), mirror_x(Bq)
        b1 = boxes_containing(1, A, 22)
        b2 = boxes_containing(2, Bq, 22)
        kills_nojb = [(k, xk.kill(x1, x2, r, False)) for k, (x1, x2) in enumerate(zip(b1, b2))]
        bad_nojb = [(k, why) for k, why in kills_nojb if why]
        kills_jb = [(k, xk.kill(x1, x2, r, True)) for k, (x1, x2) in enumerate(zip(b1, b2))]
        bad_jb = [(k, why) for k, why in kills_jb if why and why != "P4"]
        first_jb = next(((k, why) for k, why in kills_jb if why), None)
        good = not bad_nojb and not bad_jb
        ok &= good
        rep.append({"witness": name, "r": r, "ok": good, "kills_noJB": bad_nojb, "first_kill_JB": first_jb,
                    "non_P4_kills_JB": bad_jb})
    for z in rep:
        print(("OK   " if z["ok"] else "FAIL ") + "%s: noJB kills %s, first JB kill %s" % (
            z["witness"], z["kills_noJB"], z["first_kill_JB"]))
    if len(sys.argv) > 1:
        json.dump({"witnesses": rep, "n": len(rep), "PASSED": ok}, open(sys.argv[1], "w"), indent=1, default=str)
    print("XCONTROLS PASSED (%d witnesses)" % len(rep) if ok else "XCONTROLS FAILED")


if __name__ == "__main__":
    main()
