"""adv_pack16_exact.py -- adversary-rks1: EXACT check that a configuration is an ACTUAL packing of
16 closed unit squares in [0,V]^2 (pairwise disjoint interiors, boundary contact allowed) of the
pair-job type (0101, 0202) of constant orbit 20, and that it is a point of R14X+ (own evaluator).

Input JSON (either format):
  (a) the producer's obstruction points: {"cells","signs","m","T":[[x,y],[x,y]],"cores":{key:[X,Y]}} --
      the 14 A squares are taken AXIS-PARALLEL, centred at the core centres;
  (b) my rationalised points: same plus "A": {key: [X, Y, mA]} (A square with rotation parameter mA,
      |mA| <= 1/128); "cores" is then derived from "A" (core centre = square centre).
Every square is  centre + a*e1 + b*e2, |a|,|b| <= 1/2, e1 = (c, s), e2 = (-s, c) with the RATIONAL
rotation c = (1-m^2)/(1+m^2), s = 2m/(1+m^2) (m = sign * tan(t/2)).  Exact Fractions throughout.

Checks:
  P1 containment: all vertices in [0,V]^2 (convexity);
  P2 disjoint interiors for all 120 pairs: an edge normal of one of the two squares gives projection
     intervals meeting in at most one point (sufficient; exact rational arithmetic); the minimal
     separation gap is reported;
  P3 tilt classes: every A square has |mA| <= 1/128, so tilt = 2 atan|mA| <= 2|mA| <= 1/64; a T square
     is EXCEPTIONAL (tilt > 1/64) if m > 256/32767 >= tan(1/128)  [tan x <= x/(1-x^2/2) for 0<x<1],
     and NEAR-AXIS if m <= 1/128 (atan y <= y); the wide-wide box needs m > r = 54310919/2^30;
  P4 the configuration is a point of R14X+ (adv_row_eval.evaluate: Z box incl. B1-B3 typing of the two
     cells, W+ core boxes (hence Fix and the constant hole set {(1,1),(2,2)}), all ch rows, and every
     pk/tt/tc/aa(91 pairs)/ta disjunction).
Prints one line per file and 'ADV PACK16 EXACT PASS'.  A packing of 16 squares is NOT a packing of 17;
nothing here is a C14 packing.
"""
import itertools
import json
import os
import sys
from fractions import Fraction as F

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import adv_row_eval as E   # noqa: E402

V = E.V
R = F(54310919, 2 ** 30)
W0 = F(5479, 5000)
TAN_BOUND = F(256, 32767)            # >= tan(1/128)


def fail(msg):
    raise SystemExit("ADV PACK16 EXACT FAIL: " + msg)


def rot(m):
    m = F(m)
    return (1 - m * m) / (1 + m * m), 2 * m / (1 + m * m)


def square(cx, cy, m):
    c, s = rot(m)
    e1, e2 = (c, s), (-s, c)
    vs = [(cx + a * e1[0] + b * e2[0], cy + a * e1[1] + b * e2[1]) for a in (F(1, 2), F(-1, 2)) for b in (F(1, 2), F(-1, 2))]
    return {"v": vs, "ax": [e1, e2], "m": F(m)}


def proj(n, vs):
    ps = [n[0] * x + n[1] * y for x, y in vs]
    return min(ps), max(ps)


def gap(P, Q):
    """max over the 4 edge normals of the separation gap (>= 0 means disjoint interiors)."""
    best = None
    for n in P["ax"] + Q["ax"]:
        a0, a1 = proj(n, P["v"])
        b0, b1 = proj(n, Q["v"])
        # scale-free sign is enough; report the gap in units of |n| (|n| = 1 exactly: c^2 + s^2 = 1)
        g = max(b0 - a1, a0 - b1)
        best = g if best is None else max(best, g)
    return best


def width(m):
    m = abs(F(m))
    return (1 - m * m + 2 * m) / (1 + m * m)


def check(path):
    pt = json.load(open(path))
    keys = sorted(pt["A"]) if "A" in pt else sorted(pt["cores"])
    if len(keys) != 14:
        fail("14 A squares expected")
    sq, names = [], []
    cores = {}
    for k in keys:
        if "A" in pt:
            X, Y, mA = (F(v) for v in pt["A"][k])
        else:
            X, Y = (F(v) for v in pt["cores"][k])
            mA = F(0)
        if abs(mA) > F(1, 128):
            fail("A square tilt parameter above 1/128: " + k)
        cores[k] = [X, Y]
        sq.append(square(X, Y, mA))
        names.append("A" + k)
    mT = [F(x) for x in pt["m"]]
    for i in range(2):
        X, Y = (F(v) for v in pt["T"][i])
        sq.append(square(X, Y, pt["signs"][i] * mT[i]))
        names.append("T%d" % i)
    for i, P in enumerate(sq):
        for x, y in P["v"]:
            if not (0 <= x <= V and 0 <= y <= V):
                fail("containment: " + names[i])
    gmin = None
    for i, j in itertools.combinations(range(16), 2):
        g = gap(sq[i], sq[j])
        if g < 0:
            fail("interiors overlap: %s %s" % (names[i], names[j]))
        gmin = g if gmin is None else min(gmin, g)
    cls = []
    for m in mT:
        if m > TAN_BOUND:
            cls.append("exceptional")
        elif m <= F(1, 128):
            cls.append("near-axis")
        else:
            cls.append("undecided")
    wide = [m > R for m in mT]
    pt_eval = {"cells": pt["cells"], "signs": pt["signs"], "m": pt["m"], "T": pt["T"],
               "cores": {k: [str(v[0]), str(v[1])] for k, v in cores.items()}}
    res, _ = E.evaluate(pt_eval)
    if res["violated"]:
        fail("not a point of R14X+: " + str(res["violated"][:5]))
    return {"file": os.path.basename(path), "cells": pt["cells"], "signs": pt["signs"],
            "m": [str(m) for m in mT], "m_float": [round(float(m), 6) for m in mT],
            "T_class": cls, "both_in_wide_wide_box": all(wide), "T_width_gt_W0": [width(m) > W0 for m in mT],
            "min_separation_gap": float(gmin), "A_axis_parallel": "A" not in pt,
            "R14Xplus_worst": [res["worst"][0], round(float(res["worst"][2]), 6)]}


def main():
    for p in sys.argv[1:]:
        print(json.dumps(check(p)))
    print("ADV PACK16 EXACT PASS")


if __name__ == "__main__":
    main()
