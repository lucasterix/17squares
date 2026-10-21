"""xv_lost.py -- auditor's OWN exact replay of the lost-information table (claim TEAM-A-R04-C14O20-LOST)
at the 8 coupled const-0 witnesses of orbit 20.  Standard library + Fractions only; imports only
xv_geom (constants).  Independent formulations:

L1  open cores (side s, centred at the witness core centres) of two A squares overlap iff
    |dX| < s and |dY| < s; depth = s - max(|dX|,|dY|).
L2  Lemma S1 necessary condition  max(|dX|+|dY|/64, |dY|+|dX|/64) >= 1  (all 91 A pairs).
L3  Lemma S2 necessary condition  max(|u.D|,|v.D|,|Dx|+|Dy|/64,|Dy|+|Dx|/64) >= (1+W)/2,
    W = w(1-eps^2/2) - |c-a| eps, D = C - z (T square vs full A square).
L4  1-D line test on x0 = V j/1000 (j = 1..999), both axes: the A squares whose OPEN core the
    line crosses need pairwise disjoint open chords of length >= 1 inside (0,V) that contain their
    core chords and avoid the open T chords (FOURTEEN Lemma core).  Own greedy: cores sorted by
    their chord; each A chord [a, a+1] is placed as far left as allowed.
L5  third square: Lipschitz box cover of [1/2, V-1/2]^2: a box of half-width h with centre p is
    discarded if dist(p, O) < 1/2 - h*sqrt2 for one obstacle O (a T square or a closed core);
    then every point of the box is at distance < 1/2 from O.  (Different criterion from the
    producer's corner test.)
Usage: python3 xv_lost.py WITNESS_DIR [maxdepth]"""
import glob
import json
import os
import sys
from fractions import Fraction as F

import xv_geom as G

KEYS = ["00", "01", "02", "03", "10", "12", "13", "20", "21", "23", "30", "31", "32", "33"]
E64 = F(1, 64)


def tsq(x, y, m, sg):
    m = F(m)
    c = (1 - m * m) / (1 + m * m)
    a = 2 * m / (1 + m * m)
    return {"z": (F(x), F(y)), "c": c, "a": a, "u": (c, sg * a), "v": (-sg * a, c)}


def dot(p, q):
    return p[0] * q[0] + p[1] * q[1]


def chord_T(T, axis, x0):
    """open chord of T on the line {coordinate axis = x0}; None if empty.  In the frame (al, be)
    = (u.(p-z), v.(p-z)) the square is |al| <= 1/2, |be| <= 1/2; along the line p = base + t e."""
    o = 1 - axis
    base = [F(0), F(0)]
    base[axis] = F(x0)
    e = [F(0), F(0)]
    e[o] = F(1)
    lo, hi = None, None
    for n in (T["u"], T["v"]):
        k0 = n[axis] * (base[axis] - T["z"][axis]) + n[o] * (0 - T["z"][o])
        k1 = n[o]                                   # d/dt of n.(p - z)
        if k1 == 0:
            if abs(k0) >= G.HALF:
                return None
            continue
        t1, t2 = (-G.HALF - k0) / k1, (G.HALF - k0) / k1
        a, b = min(t1, t2), max(t1, t2)
        lo = a if lo is None else max(lo, a)
        hi = b if hi is None else min(hi, b)
    if lo is None or lo >= hi:
        return None
    return lo, hi


def line_ok(Ts, cores, axis, x0):
    o = 1 - axis
    need = sorted((C[o] - G.S / 2, C[o] + G.S / 2) for C in cores.values() if abs(C[axis] - x0) < G.S / 2)
    tch = [ch for ch in (chord_T(T, axis, x0) for T in Ts) if ch is not None]
    for (a, b) in tch:
        for (lo, hi) in need:
            if a < hi and lo < b:
                return False                       # T chord meets an open core chord
    prev = F(0)
    for (lo, hi) in need:
        a = max(prev, hi - 1)
        for (ta, tb) in tch:                       # T chords left of the core chord push a right
            if tb <= lo:
                a = max(a, tb)
        if a > lo:
            return False
        right = min([G.V] + [ta for (ta, tb) in tch if ta >= hi])
        if a + 1 > right:
            return False
        prev = a + 1
    return True


def dist2_T(p, T):
    D = (p[0] - T["z"][0], p[1] - T["z"][1])
    out = F(0)
    for n in (T["u"], T["v"]):
        q = abs(dot(n, D))
        if q > G.HALF:
            out += (q - G.HALF) ** 2
    return out


def dist2_box(p, C):
    out = F(0)
    for k in range(2):
        q = abs(p[k] - C[k])
        if q > G.S / 2:
            out += (q - G.S / 2) ** 2
    return out


def cover(Ts, cores, maxdepth):
    obs = [("T", T) for T in Ts] + [("C", C) for C in cores.values()]
    stack = [((G.HALF, G.HALF), G.V - 1, 0)]      # (lower-left corner, width, depth)
    left, visited = 0, 0
    while stack:
        (x, y), wdt, dep = stack.pop()
        visited += 1
        h = wdt / 2
        p = (x + h, y + h)
        r = h * G.R2HI
        killed = False
        if r < G.HALF:
            bound = (G.HALF - r) ** 2
            for kind, O in obs:
                d2 = dist2_T(p, O) if kind == "T" else dist2_box(p, O)
                if d2 < bound:
                    killed = True
                    break
        if killed:
            continue
        if dep >= maxdepth:
            left += 1
            continue
        for dx in (0, h):
            for dy in (0, h):
                stack.append(((x + dx, y + dy), h, dep + 1))
    return left, visited


def main(wdir, maxdepth):
    for wf in sorted(glob.glob(os.path.join(wdir, "w20_*_coupled*.json"))):
        w = json.load(open(wf))
        Z = [F(v) for v in w["centres_abs"]]
        Ts = [tsq(Z[2 * i], Z[2 * i + 1], w["m"][i], w["signs"][i]) for i in range(2)]
        cores = {k: (Z[4 + 2 * q], Z[5 + 2 * q]) for q, k in enumerate(KEYS)}
        pairs = [(a, b) for i, a in enumerate(KEYS) for b in KEYS[i + 1:]]
        L1 = []
        L2 = []
        for a, b in pairs:
            dX, dY = abs(cores[a][0] - cores[b][0]), abs(cores[a][1] - cores[b][1])
            if dX < G.S and dY < G.S:
                L1.append((a + "-" + b, round(float(G.S - max(dX, dY)), 5)))
            if max(dX + dY * E64, dY + dX * E64) < 1:
                L2.append(a + "-" + b)
        L3 = []
        for i, T in enumerate(Ts):
            W = (T["c"] + T["a"]) * (1 - E64 * E64 / 2) - abs(T["c"] - T["a"]) * E64
            for k, C in cores.items():
                Dv = (C[0] - T["z"][0], C[1] - T["z"][1])
                val = max(abs(dot(T["u"], Dv)), abs(dot(T["v"], Dv)), abs(Dv[0]) + abs(Dv[1]) * E64,
                          abs(Dv[1]) + abs(Dv[0]) * E64) - (1 + W) / 2
                if val < 0:
                    L3.append((i, k, round(float(val), 5)))
        L4 = [sum(1 for j in range(1, 1000) if not line_ok(Ts, cores, ax, G.V * j / 1000)) for ax in (0, 1)]
        left, visited = cover(Ts, cores, maxdepth)
        print("%-32s L1 %s | L2 %d pairs | L3 %d pairs, min %s max %s | L4 infeasible lines x %d, y %d of 999 | "
              "L5 surviving boxes %d (visited %d)" % (
                  os.path.basename(wf), L1, len(L2), len(L3), min(v for *_, v in L3) if L3 else None,
                  max(v for *_, v in L3) if L3 else None, L4[0], L4[1], left, visited))
    print("XV LOST DONE")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 14)
