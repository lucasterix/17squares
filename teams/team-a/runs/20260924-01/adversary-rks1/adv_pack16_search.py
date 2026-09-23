"""adv_pack16_search.py -- adversary-rks1: DISCOVERY ONLY (floats; HEURISTIC).
Search for an ACTUAL 16-square configuration (14 A squares of tilt <= 1/64 whose core centres lie in
the W+ boxes of hole set {(1,1),(2,2)}, plus two T squares typed in cells 0101 and 0202 with given
signs and tilts on the wide-wide box m in [r, M]) with pairwise disjoint interiors inside [0,V]^2 and a
separation margin mu.  Such a configuration, once rationalised and checked EXACTLY
(adv_pack16_exact.py), is automatically a point of every 16-square relaxation of the pair job,
in particular of R14X+.

Penalty: sum (max(0, pen_ij + mu))^2 + containment + box violations (Z boxes of the T squares from
(B1)-(B3), W+ boxes of the A-square centres) + tilt-range violations.  Gradient descent with finite
differences.  Output: JSON of the best configuration (floats) and its worst margin.
Usage: python3 adv_pack16_search.py SIGN0 SIGN1 OUT.json [starts] [iters] [mu] [mmin] [seed]
(every start with energy < 1e-12 is appended to OUT.json + 'l' (jsonl); mmin raises the tilt floor)
"""
import json
import math
import os
import random
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import adv_realise_float as R   # noqa: E402  (own float geometry)
import adv_row_eval as E        # noqa: E402  (own exact structure; used in floats here)

V = R.V
ST = E.structure(((1, 1), (2, 2)))
KEYS = sorted(ST["cores"])
CBOX = {k: [(float(a), float(b)) for a, b in ST["cores"][k]] for k in KEYS}
S, D, GAM = float(E.S), float(E.D), float(E.GAM)
J = [float(x) for x in ST["live0"][0]["J"]]
RR = 54310919 / 2 ** 30
TLO = 2 * math.atan(RR) + 1e-4           # wide-wide: m > r
THI = math.pi / 4


def zbox(t, cell):
    w = math.cos(t) + math.sin(t)
    f = w - GAM * (w * w - 1)
    lo = max(w / 2, J[0] + f / 2)
    hi = min(V - w / 2, J[1] - f / 2)
    if cell == "0101":
        hi = min(hi, 2 * S + D - f / 2)
    else:
        lo = max(lo, 2 * S + f / 2)
    return lo, hi


def energy(x, signs, mu):
    """x: 14 A (cx, cy, phi) + 2 T (cx, cy, t>0)."""
    sq = []
    e = 0.0
    for q in range(14):
        cx, cy, ph = x[3 * q:3 * q + 3]
        sq.append((cx, cy, math.sin(ph) / 64))
        for ax, v in ((0, cx), (1, cy)):
            a, b = CBOX[KEYS[q]][ax]
            if v < a:
                e += (a - v) ** 2
            elif v > b:
                e += (v - b) ** 2
    for i, cell in enumerate(("0101", "0202")):
        cx, cy, t = x[42 + 3 * i:45 + 3 * i]
        if t < TLO:
            e += (TLO - t) ** 2
        elif t > THI:
            e += (t - THI) ** 2
        tt = min(max(t, TLO), THI)
        lo, hi = zbox(tt, cell)
        for v in (cx, cy):
            if v < lo:
                e += (lo - v) ** 2
            elif v > hi:
                e += (v - hi) ** 2
        sq.append((cx, cy, signs[i] * t))
    worst = -1e9
    for i in range(16):
        e += R.cont(sq[i])
        for j in range(i + 1, 16):
            p = R.pen(sq[i], sq[j])
            worst = max(worst, p)
            if p + mu > 0:
                e += (p + mu) ** 2
    return e, worst


def descend(x, signs, mu, iters, rng):
    h = 1e-7
    step = 0.01
    e0, wo = energy(x, signs, mu)
    for it in range(iters):
        g = []
        for k in range(len(x)):
            x[k] += h
            e1, _ = energy(x, signs, mu)
            x[k] -= h
            g.append((e1 - e0) / h)
        gn = math.sqrt(sum(v * v for v in g)) or 1.0
        st = step
        while st > 1e-13:
            y = [x[k] - st * g[k] / gn for k in range(len(x))]
            e1, w1 = energy(y, signs, mu)
            if e1 < e0:
                x, e0, wo = y, e1, w1
                break
            st /= 2
        step = min(0.03, st * 1.6)
        if e0 < 1e-22:
            break
    return x, e0, wo


def main():
    s0, s1, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    starts = int(sys.argv[4]) if len(sys.argv) > 4 else 6
    iters = int(sys.argv[5]) if len(sys.argv) > 5 else 400
    mu = float(sys.argv[6]) if len(sys.argv) > 6 else 0.002
    global TLO
    if len(sys.argv) > 7:
        TLO = max(TLO, 2 * math.atan(float(sys.argv[7])))
    seed = int(sys.argv[8]) if len(sys.argv) > 8 else 0
    rng = random.Random(1000 * (s0 + 2) + (s1 + 2) + 7919 * seed)
    best = None
    for st in range(starts):
        x = []
        for k in KEYS:
            (a, b), (c, d_) = CBOX[k]
            x += [rng.uniform(a, b), rng.uniform(c, d_), rng.uniform(-0.3, 0.3)]
        for i, cell in enumerate(("0101", "0202")):
            t = rng.uniform(TLO, 0.45)
            lo, hi = zbox(t, cell)
            x += [rng.uniform(lo, hi), rng.uniform(lo, hi), t]
        x, e, wo = descend(x, (s0, s1), mu, iters, rng)
        ms = [math.tan(x[44] / 2), math.tan(x[47] / 2)]
        rec = {"start": st, "energy": e, "worst_pen": wo, "m": ms}
        print(json.dumps(rec), flush=True)
        if e < 1e-12:
            with open(out + "l", "a") as fh:
                fh.write(json.dumps({"signs": [s0, s1], "cells": ["0101", "0202"], "energy": e, "worst_pen": wo,
                                     "mu": mu, "keys": KEYS, "x": x, "label": "FLOAT DISCOVERY ONLY"}) + "\n")
        if best is None or e < best[0]:
            best = (e, wo, list(x))
    e, wo, x = best
    json.dump({"signs": [s0, s1], "cells": ["0101", "0202"], "energy": e, "worst_pen": wo, "mu": mu,
               "keys": KEYS, "x": x, "label": "FLOAT DISCOVERY ONLY"}, open(out, "w"))
    print("BEST energy", e, "worst pen", wo)


if __name__ == "__main__":
    main()
