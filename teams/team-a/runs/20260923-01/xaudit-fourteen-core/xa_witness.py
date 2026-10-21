"""xaudit-fourteen-core: independent exact replay of the fourteen-core token
witness (C14-TOK (f), Prop. prop:witness).  Producer code not imported.

For each of the 14 axis-parallel unit squares [X,X+1]x[Y,Y+1] (tilt 0), the
core is the centred open square of side s (ell(0) = 1 >= s; the closed core
lies in the square).  For every open interval of I=(d,s) between consecutive
breakpoints (a = e - k s for every core endpoint e and k in Z, clipped to I),
the probe index of each core is computed by testing ALL integers k with
a+ks in (0,V) (not only k=0..3), at an exact rational representative, and
also at a second representative (1/3 and 2/3 of the interval) to guard
against an index change inside the interval.

Checks: containment in [0,V]^2 (in fact [0,4]^2); pairwise disjoint interiors;
every core contains exactly one probe of the line at each representative;
column counts <= 4; distinct cells at every pair of representatives (a,b);
K(a) = {0,3} before 6463/8000 and {1,3} after; Lambda(b) = {0,2} before
1343/1600 and {0,3} after.

Replay: /opt/homebrew/bin/python3 xa_witness.py
Expected last line: XA_WITNESS PASS
"""
import math
import sys
import os
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xa_kernel import V, S, d  # noqa: E402

SQ = [(F(4, 5), F(0)), (F(2), F(0)), (F(3), F(0)),
      (F(0), F(1)), (F(1), F(1)), (F(2), F(1)), (F(3), F(1)),
      (F(0), F(2)), (F(1), F(2)), (F(2), F(2)),
      (F(0), F(3)), (F(1), F(3)), (F(2), F(3)),
      (F(3), F(14, 5))]


def breakpoints(ends):
    bps = {d, S}
    for e in ends:
        # a = e - k s in (d, s)
        kmin = math.floor((e - S) / S) - 1
        for k in range(kmin, kmin + 4):
            a = e - k * S
            if d < a < S:
                bps.add(a)
    return sorted(bps)


def idx(lo, phase):
    ks = [k for k in range(-2, 7) if lo < phase + k * S < lo + S and 0 < phase + k * S < V]
    assert len(ks) == 1, (lo, phase, ks)
    return ks[0]


def multiset_missing(indices):
    out = []
    for k in range(4):
        c = indices.count(k)
        assert c <= 4
        out += [k] * (4 - c)
    return tuple(out)


def main():
    assert len(SQ) == 14
    for X, Y in SQ:
        assert 0 <= X and X + 1 <= 4 <= V and 0 <= Y and Y + 1 <= 4
    for i in range(14):
        for j in range(i + 1, 14):
            (X1, Y1), (X2, Y2) = SQ[i], SQ[j]
            ox = max(X1, X2) < min(X1, X2) + 1
            oy = max(Y1, Y2) < min(Y1, Y2) + 1
            assert not (ox and oy), (i, j)
    io = (1 - S) / 2
    P = [X + io for X, _ in SQ]
    Q = [Y + io for _, Y in SQ]
    bx = breakpoints([p for p in P] + [p + S for p in P])
    by = breakpoints([q for q in Q] + [q + S for q in Q])
    reps_x, reps_y = [], []
    for lo, hi in zip(bx, bx[1:]):
        reps_x.append((lo, hi, [lo + (hi - lo) / 3, lo + 2 * (hi - lo) / 3]))
    for lo, hi in zip(by, by[1:]):
        reps_y.append((lo, hi, [lo + (hi - lo) / 3, lo + 2 * (hi - lo) / 3]))
    Kseq, Lseq = [], []
    colidx = []
    for lo, hi, rs in reps_x:
        vals = [tuple(idx(p, a) for p in P) for a in rs]
        assert vals[0] == vals[1]
        colidx.append(vals[0])
        Kseq.append(((lo, hi), multiset_missing(list(vals[0]))))
    rowidx = []
    for lo, hi, rs in reps_y:
        vals = [tuple(idx(q, b) for q in Q) for b in rs]
        assert vals[0] == vals[1]
        rowidx.append(vals[0])
        Lseq.append(((lo, hi), multiset_missing(list(vals[0]))))
    for ci in colidx:
        for ri in rowidx:
            cells = list(zip(ci, ri))
            assert len(set(cells)) == 14
    a0 = F(6463, 8000)
    b0 = F(1343, 1600)
    for (lo, hi), K in Kseq:
        assert K == ((0, 3) if hi <= a0 else (1, 3)), (lo, hi, K)
    for (lo, hi), L in Lseq:
        assert L == ((0, 2) if hi <= b0 else (0, 3)), (lo, hi, L)
    assert any(hi <= a0 for (lo, hi), _ in Kseq) and any(lo >= a0 for (lo, hi), _ in Kseq)
    assert any(hi <= b0 for (lo, hi), _ in Lseq) and any(lo >= b0 for (lo, hi), _ in Lseq)
    print("column breakpoints in I:", [str(x) for x in bx])
    print("row breakpoints in I:", [str(y) for y in by])
    print("K sequence:", [(float(lo), float(hi), K) for (lo, hi), K in Kseq])
    print("Lambda sequence:", [(float(lo), float(hi), L) for (lo, hi), L in Lseq])
    print("XA_WITNESS PASS")


if __name__ == "__main__":
    main()
