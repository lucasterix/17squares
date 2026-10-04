#!/usr/bin/env python
"""adv_selftest.py -- negative controls and pointwise cross-checks for adv_roff.py.

(a) Pointwise R2 / R4' at sampled rational offsets, INCLUDING every breakpoint offset,
    evaluated directly from the definitions (interior chords: chi = 0 unless
    a < t < b; item set at t = squares with a piece P, a_P < t < b_P). Must agree with the
    interval/limit checker (no violation where the checker says True; violations found
    near the reported worst line where it says False).
(b) Negative controls: shrinking L breaks R1; a row of six overlapping axis squares breaks
    R2; pushing square 5 of the tight witness 1/100 towards square 16 breaks R5.
Stdlib only, exact Fractions (random offsets are rationals). Never run with -O.
Usage: python adv_selftest.py [N_samples]
"""
from fractions import Fraction as F
import random
import sys
import adv_roff as A

H = F(1, 2)


def chi(poly, n, t):
    a, b = A.support(poly, n)
    if not (a < t < b):
        return F(0)
    lo, hi = A.lohi(poly, n, t)
    return hi - lo


def r2_at(L, polys, n, t):
    B = [(F(0), F(0)), (L, F(0)), (L, L), (F(0), L)]
    return sum(chi(P, n, t) for P in polys) - chi(B, n, t)


def r4_at(L, polys, pcs, n, t):
    """Direct R4' feasibility on the single line <v,n> = t; returns min greedy slack."""
    B = [(F(0), F(0)), (L, F(0)), (L, L), (F(0), L)]
    aB, bB = A.support(B, n)
    if not (aB < t < bB):
        return None
    items = []
    for i in range(len(polys)):
        ch = []
        for P in pcs[i].values():
            a, b = A.support(P, n)
            if a < t < b:
                ch.append(A.lohi(P, n, t))
        if ch:
            lo, hi = min(c[0] for c in ch), max(c[1] for c in ch)
            qlo, qhi = A.lohi(polys[i], n, t)
            items.append((lo, hi, qhi - qlo))
    items.sort()
    s0, s1 = A.lohi(B, n, t)
    x = s0
    worst = None
    for (lo, hi, ln) in items:
        xi = max(x, hi - ln)
        sl = lo - xi
        worst = sl if worst is None else min(worst, sl)
        x = xi + ln
    sl = s1 - x
    worst = sl if worst is None else min(worst, sl)
    return worst


def sample_offsets(L, polys, pcs, n, N, rng):
    pts = set()
    for P in polys:
        pts.update(A.proj(p, n) for p in P)
    for d in pcs:
        for P in d.values():
            pts.update(A.proj(p, n) for p in P)
    lo = 0 if n != (1, -1) else -L
    hi = L if n in ((1, 0), (0, 1)) else (2 * L if n == (1, 1) else L)
    ts = sorted(pts)
    for _ in range(N):
        ts.append(lo + (hi - lo) * F(rng.randrange(1, 10 ** 6), 10 ** 6))
    return ts


def pointwise(path, N, rng):
    L, sq, _ = A.load(path)
    polys = [A.square_poly(q) for q in sq]
    pcs = [A.pieces(q) for q in sq]
    m2 = None
    m4 = None
    cnt = 0
    for n in A.NORMALS:
        for t in sample_offsets(L, polys, pcs, n, N, rng):
            g = r2_at(L, polys, n, t)
            m2 = g if m2 is None else max(m2, g)
            s = r4_at(L, polys, pcs, n, t)
            if s is not None:
                m4 = s if m4 is None else min(m4, s)
            cnt += 1
    return cnt, m2, m4


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    rng = random.Random(20260923)
    base = '../dtl-offset/'
    for f in ['witness_roff_tight_L467085.json', 'witness_roff_L4671.json',
              'witness_roffA_L46731.json']:
        cnt, m2, m4 = pointwise(base + f, N, rng)
        print(f, ': offsets', cnt, ' max(sum chi - S) =', float(m2),
              " min R4' slack =", float(m4))
    cnt, m2, m4 = pointwise('../lp-branch/e1_rational_at_V.json', N, rng)
    print('e1_rational_at_V : offsets', cnt, ' max(sum chi - S) =', float(m2),
          " min R4' slack =", float(m4))
    # (b) negative controls
    L, sq, _ = A.load(base + 'witness_roff_tight_L467085.json')
    polys = [A.square_poly(q) for q in sq]
    r1, m = A.check_R1(L - F(1, 1000), polys)
    print('neg (R1, L - 1/1000):', 'REJECTED' if not r1 else 'ACCEPTED (BAD)')
    row = [dict(cx=H + F(4, 5) * k, cy=H, c=F(1), s=F(0)) for k in range(6)]
    r2, _ = A.check_R2(F(5), [A.square_poly(q) for q in row])
    print('neg (R2, six axis squares in a row in [0,5]^2):', 'REJECTED' if not r2 else 'ACCEPTED (BAD)')
    sq2 = [dict(q) for q in sq]
    dx = sq[16]['cx'] - sq[5]['cx']
    dy = sq[16]['cy'] - sq[5]['cy']
    sq2[5]['cx'] += dx / 100
    sq2[5]['cy'] += dy / 100
    pcs2 = [A.pieces(q) for q in sq2]
    r5, bad, _ = A.check_R5(sq2, pcs2)
    print('neg (R5, square 5 pushed 1/100 towards 16):', 'REJECTED' if not r5 else 'ACCEPTED (BAD)',
          [(b[0], b[1], b[2], b[3]) for b in bad[:3]])


if __name__ == '__main__':
    main()
