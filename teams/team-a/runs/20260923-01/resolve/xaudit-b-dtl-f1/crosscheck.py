"""Independent second algorithms for the robust witness W' (resolver xaudit-b-dtl-f1).

Replay: /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/resolve/xaudit-b-dtl-f1/crosscheck.py

1. R3 by exact intersection AREA: for convex polygons, interiors are disjoint iff the area of
   the intersection is 0.  The octagon of side sigma is written as the intersection of the eight
   half-planes |<p - c, n_k>| <= sigma/2 (n_k the four unit edge normals of the squares of angle
   +theta and -theta); O_i cap O_j is obtained by clipping a large box by all sixteen half-planes
   and its area is computed by the shoelace formula (exact).  Complete (every pair), so this is
   a second exact decision of R3, independent of the separating-axis routine.
2. R1 by projection widths: |x - 0|, |L - x| >= sigma*(|c|+|s|)/2 (exact), a second decision.
3. R2 SANITY SAMPLE (not a proof): interior chords computed by a different algorithm
   (parametric clipping of the line against the four half-planes of each square, open interval)
   at 400 seeded random rational offsets per direction plus 208 offsets inside the breakpoint
   interval that carries the tightest one-sided limit; checks sum <= section at each sample and
   reports the largest sampled G on lines meeting some square (it must not exceed the continuum
   maximum reported by check_p4.py, and it approaches it near the tight endpoint).
"""
import os
import random
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_p4 as C  # noqa: E402  (only for robust_witness() data and KAPPA)

L, SQ = C.robust_witness()
KAP = C.KAPPA
# Tightest one-sided limit of the exact continuum check for W' (located once with the kernel of
# check_p4.py; used here only to place extra samples, not as evidence).
TIGHT = None


def halfplanes(x, y, c, s, side):
    """List of (n, lo, hi) with lo <= <p, n> <= hi, n rational (not normalised: |n| = 1 here)."""
    h = F(side) / 2
    out = []
    for n in [(c, s), (-s, c), (c, -s), (s, c)]:  # square +theta normals, square -theta normals
        m = n[0] * x + n[1] * y
        out.append((n, m - h, m + h))
    return out


def clip_poly(poly, n, bound):
    """Keep <p,n> <= bound."""
    res = []
    k = len(poly)
    for j in range(k):
        p, q = poly[j], poly[(j + 1) % k]
        fp = p[0] * n[0] + p[1] * n[1] - bound
        fq = q[0] * n[0] + q[1] * n[1] - bound
        if fp <= 0:
            res.append(p)
        if (fp < 0 < fq) or (fq < 0 < fp):
            lam = fp / (fp - fq)
            res.append((p[0] + lam * (q[0] - p[0]), p[1] + lam * (q[1] - p[1])))
    return res


def area(poly):
    if len(poly) < 3:
        return F(0)
    a = F(0)
    for j in range(len(poly)):
        p, q = poly[j], poly[(j + 1) % len(poly)]
        a += p[0] * q[1] - p[1] * q[0]
    return abs(a) / 2


def inter_area(hp1, hp2):
    big = [(F(-10), F(-10)), (F(20), F(-10)), (F(20), F(20)), (F(-10), F(20))]
    P = big
    for (n, lo, hi) in hp1 + hp2:
        P = clip_poly(P, n, hi)
        P = clip_poly(P, (-n[0], -n[1]), -lo)
        if not P:
            return F(0)
    return area(P)


def interior_chord_len2(x, y, c, s, side, n, t):
    """Squared-length-free version: returns the parameter length (in units of d = (-n2, n1))
    of the OPEN chord of the square on <p,n> = t, via parametric clipping."""
    d = (-n[1], n[0])
    nn = n[0] * n[0] + n[1] * n[1]
    p0 = (t * n[0] / nn, t * n[1] / nn)
    lo, hi = None, None
    h = F(side) / 2
    for m in [(c, s), (-s, c)]:
        a = m[0] * d[0] + m[1] * d[1]
        b = m[0] * (p0[0] - x) + m[1] * (p0[1] - y)
        # need |b + a*lam| < h
        if a == 0:
            if not (abs(b) < h):
                return F(0)
            continue
        l1, l2 = (-h - b) / a, (h - b) / a
        if l1 > l2:
            l1, l2 = l2, l1
        lo = l1 if lo is None or l1 > lo else lo
        hi = l2 if hi is None or l2 < hi else hi
    if lo is None:
        return F(0)
    return max(F(0), hi - lo) * nn  # extent along d = lambda-length * |d|^2


def section(n, t):
    # container [0,L]^2, closed section extent along d
    hp = [((F(1), F(0)), F(0), L), ((F(0), F(1)), F(0), L)]
    d = (-n[1], n[0])
    nn = n[0] * n[0] + n[1] * n[1]
    p0 = (t * n[0] / nn, t * n[1] / nn)
    lo, hi = None, None
    for (m, a0, a1) in hp:
        a = m[0] * d[0] + m[1] * d[1]
        b = m[0] * p0[0] + m[1] * p0[1]
        if a == 0:
            if not (a0 <= b <= a1):
                return F(0)
            continue
        l1, l2 = (a0 - b) / a, (a1 - b) / a
        if l1 > l2:
            l1, l2 = l2, l1
        lo = l1 if lo is None or l1 > lo else lo
        hi = l2 if hi is None or l2 < hi else hi
    return max(F(0), hi - lo) * nn


def locate_tight():
    """Largest one-sided limit G(t_k+) or G(t_{k+1}-) (the quantity bounded in check_p4.py);
    returns (n, t_k, t_{k+1}) of the open breakpoint interval where it occurs."""
    import rperp_exact as K
    best = None
    B = [(F(0), F(0)), (L, F(0)), (L, L), (F(0), L)]
    polys = [K.square_poly(*q) for q in SQ]
    for n in K.DIRS:
        aB, bB = K.support(B, n)
        sup = [K.support(P, n) for P in polys]
        T = sorted(set([aB, bB] + [K.dot(p, n) for P in polys for p in P if aB <= K.dot(p, n) <= bB]))
        for k in range(len(T) - 1):
            t0, t1 = T[k], T[k + 1]
            act = [i for i in range(17) if sup[i][0] <= t0 and t1 <= sup[i][1]]
            for t in (t0, t1):
                Sv = K.chord_extent(B, n, t)
                if Sv == 0:
                    continue
                G = sum((K.chord_extent(polys[i], n, t) for i in act), F(0)) - Sv
                if best is None or G > best[0]:
                    best = (G, n, t0, t1)
    return best[1], best[2], best[3]


def main():
    global TIGHT
    TIGHT = locate_tight()
    print('tightest one-sided limit lies on the interval n = %s, t in (%.6f, %.6f) (sampling aid only)'
          % (TIGHT[0], float(TIGHT[1]), float(TIGHT[2])))
    ok = True
    for side, tag in [(F(1), "W'"), (1 + KAP, "W' inflated 1+kappa")]:
        # R1 by widths
        r1 = all(min(x, y, L - x, L - y) >= side * (abs(c) + abs(s)) / 2 for (x, y, c, s) in SQ)
        # R3 by areas
        hps = [halfplanes(x, y, c, s, side) for (x, y, c, s) in SQ]
        worst_area = max(inter_area(hps[i], hps[j]) for i in range(17) for j in range(i + 1, 17))
        r3 = worst_area == 0
        # R2 sample
        rng = random.Random(20260923)
        worstG = None
        where = None
        r2 = True
        for n in [(1, 0), (0, 1), (1, 1), (1, -1)]:
            aB = min(0, n[0] * L, n[1] * L, (n[0] + n[1]) * L)
            bB = max(0, n[0] * L, n[1] * L, (n[0] + n[1]) * L)
            nd = (n[0] * n[0] + n[1] * n[1]) ** 0.5
            ts = [aB + (bB - aB) * F(rng.randrange(1, 10**6), 10**6) for _ in range(400)]
            if n == TIGHT[0]:
                a0, a1 = TIGHT[1], TIGHT[2]
                ts += [a0 + (a1 - a0) * F(k, 10**4) for k in range(1, 10**4, 50)]
                ts += [a0 + (a1 - a0) * F(k, 10**6) for k in (1, 2, 5, 10, 999990, 999995, 999998, 999999)]
            for t in ts:
                chords = [interior_chord_len2(x, y, c, s, side, n, t) for (x, y, c, s) in SQ]
                G = sum(chords, F(0)) - section(n, t)
                if G > 0:
                    r2 = False
                if sum(chords) == 0:
                    continue  # empty lines: G = -S, uninformative
                lab = float(G) / nd
                if worstG is None or lab > worstG:
                    worstG, where = lab, (n, float(t))
        print('%-22s R1(widths) %s  R3(areas) %s (max pair area %s)  R2 sample %s (max G on non-empty '
              'sampled lines %.3e at %s)' % (tag, r1, r3, worst_area, r2, worstG, where))
        ok = ok and r1 and r3 and r2
    print('CROSSCHECK: ' + ('ALL EXPECTATIONS MET' if ok else 'FAILURE'))


if __name__ == '__main__':
    main()
