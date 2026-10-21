"""search16t.py -- FLOAT DISCOVERY (HEURISTIC).  Pair-level realisability: 14 A squares (tilt <= 1/64)
plus the TWO T squares of a same-cell pair, no third square, in [0,V]^2 (L = V fixed).  Penalties:
overlap + containment (search.energy) + TYPING of both T squares in the labelled cell (lx,ly)
(fat interval A=(x-f/2,x+f/2) inside the live component [7937/8000, 147339/40000], label 1: A meets
C_1=(s+d,2s) and misses C_2; label 2: meets C_2 misses C_1) + FIX of the 14 cores
(p in [ks,ks+d], q in [ls,ls+d]).  f = w - gamma(w^2-1) depends on the tilt (gradient by finite
differences in the tilt only).  Usage: python3 search16t.py LX LY NRUNS SEED TMIN_DEG OUT.jsonl"""
import glob
import json
import math
import os
import random
import sys
import search as S

S.N = 16
V = S.V
s = 3937 / 4000
d = V - 4 * s
gam = V - 4
EL, ER = 7937 / 8000, 147339 / 40000
WSTART = os.environ.get("WSTART", "") == "1"
KEYS = [(k, l) for k in range(4) for l in range(4) if (k, l) not in ((1, 1), (2, 2))]


def fat(t):
    w = math.cos(t) + math.sin(t)
    return w - gam * (w * w - 1)


def typ_rows(lab):
    # rows as (coef_center, coef_f, rhs): coef_center*c + coef_f*f <= rhs  (c = centre coordinate)
    rows = [(-1.0, 0.5, -EL), (1.0, 0.5, ER)]
    if lab == 1:
        rows += [(1.0, 0.5, 2 * s + d), (-1.0, -0.5, -(s + d)), (1.0, -0.5, 2 * s)]
    else:
        rows += [(-1.0, 0.5, -2 * s), (1.0, -0.5, 3 * s), (-1.0, -0.5, -(2 * s + d))]
    return rows
# label 1: x+f/2 <= 2s+d (misses C_2); x+f/2 >= s+d (meets C_1 from the right end); x-f/2 <= 2s (meets C_1)
# label 2: x-f/2 >= 2s (misses C_1); x-f/2 <= 3s (meets C_2); x+f/2 >= 2s+d (meets C_2)


def energy_all(x, L, labs, wt=10.0):
    E, g, gL = S.energy(x, L)
    th = S.angles(x)
    for i in range(2):
        k = S.NA + i
        t = abs(th[k])
        f = fat(t)
        h = 1e-7
        df = (fat(t + h) - fat(t - h)) / (2 * h)
        lo, hi, sg = S.FORCED[k]
        dt_dp = sg * S.dth(k, x[3 * k + 2]) * (1 if th[k] >= 0 else -1) * sg
        for ax in (0, 1):
            for (cc, cf, r) in typ_rows(labs[ax]):
                v = cc * x[3 * k + ax] + cf * f - r
                if v > 0:
                    E += wt * v * v
                    g[3 * k + ax] += 2 * wt * v * cc
                    g[3 * k + 2] += 2 * wt * v * cf * df * dt_dp
    for q, (kk, ll) in enumerate(KEYS):
        for ax, idx in ((0, kk), (1, ll)):
            p = x[3 * q + ax] - s / 2
            for v, sgn in ((idx * s - p, -1.0), (p - idx * s - d, 1.0)):
                if v > 0:
                    E += wt * v * v
                    g[3 * q + ax] += 2 * wt * v * sgn
    return E, g


def main():
    lx, ly, nruns, seed, tmin, outp = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
    rng = random.Random(seed)
    best = None
    for r in range(nruns):
        x = []
        S.FORCED.clear()
        wfiles = sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "witness_in",
                                               "w20_H%dH%d_*_coupled*.json" % (lx, lx))))
        if WSTART and wfiles:
            from fractions import Fraction as Q
            w = json.load(open(wfiles[r % len(wfiles)]))
            Z = [float(Q(v)) for v in w["centres_abs"]]
            jit = 0.0 if r < len(wfiles) else 0.05
            for q in range(14):
                x += [Z[4 + 2 * q] + rng.uniform(-jit, jit), Z[5 + 2 * q] + rng.uniform(-jit, jit), 0.0]
            for i in range(2):
                t = 2 * math.atan(float(Q(w["m"][i])))
                sg = float(w["signs"][i])
                S.FORCED[S.NA + i] = (math.radians(tmin), math.pi / 4, sg)
                pp = math.asin(max(-1.0, min(1.0, 2 * (t - math.radians(tmin)) / (math.pi / 4 - math.radians(tmin)) - 1)))
                x += [Z[2 * i] + rng.uniform(-jit, jit), Z[2 * i + 1] + rng.uniform(-jit, jit), pp]
        else:
            for (k, l) in KEYS:
                x += [k * s + d / 2 + s / 2 + rng.uniform(-d / 2, d / 2), l * s + d / 2 + s / 2 + rng.uniform(-d / 2, d / 2), 0.0]
            for i in range(2):
                sg = rng.choice((1.0, -1.0))
                S.FORCED[S.NA + i] = (math.radians(tmin), math.pi / 4, sg)
                cx = (1.3 if lx == 1 else 2.3) * s + rng.uniform(-0.4, 0.8)
                cy = (1.3 if ly == 1 else 2.3) * s + rng.uniform(-0.4, 0.8)
                x += [cx, cy, rng.uniform(-1.5, 1.5)]

        def fun(z):
            return energy_all(z, V, (lx, ly))
        for wt in (1.0, 10.0, 100.0):
            x, E = S.lbfgs(lambda z, wt=wt: energy_all(z, V, (lx, ly), wt), x, maxit=6000)
        E, _ = energy_all(x, V, (lx, ly), 100.0)
        th = S.angles(x)
        rec = {"run": r, "seed": seed, "E": E, "maxviol_geom": S.maxviol(x, V),
               "T_tilts_deg": [round(math.degrees(th[S.NA + i]), 4) for i in range(2)], "x": x}
        with open(outp, "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        if best is None or E < best["E"]:
            best = rec
        print(r, "E=%.3e geom maxviol=%.3e T=%s" % (E, rec["maxviol_geom"], rec["T_tilts_deg"]), flush=True)
    print("BEST E %.3e" % best["E"])


if __name__ == "__main__":
    main()
