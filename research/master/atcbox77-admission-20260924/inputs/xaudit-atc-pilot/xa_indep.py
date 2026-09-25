"""xa_indep.py -- auditor's own DIFFERENT algorithm for the T-only ATC model on tilt boxes / tilt points
(xaudit-atc-pilot, Team A run 20260924-13).  Imports only xa_geom.py.  Does not read the producer's tree.

Model (si12 H = {(0,1),(1,2)}, both T squares typed in cell 0102, sign -1):
  inner set K_i = Lemma-OCT octagon of the tilt interval I_i (for a degenerate interval: the actual square);
  typing box Z(I_i) with f_lb = f(w_up(I_i));  single-square ATC(a) on the 328 band lines;  T-T disjointness.
Algorithm (differs from the producer's aggregate conflict refinement):
  1. cover each Z(I_i) by a quadtree to START depth, dropping leaves refuted on some line (candidate line chosen
     by a float prefilter; every drop is decided EXACTLY);
  2. partner-pruning fixpoint (exact): a leaf a of cover A is dropped if for EVERY normal n of K_0 and K_1
     (both signs), max_{z1 in union B} n.z1 - min_{z0 in a} n.z0 < h_K0(n) + h_K1(n).  Then every centre of a
     overlaps every centre of the B cover (for all tilts of the intervals), so no admissible pair uses a.
     Symmetrically for B.  Invariant: every admissible pair lies in (union A) x (union B).
  3. split the surviving leaves (re-refuting children exactly) and repeat until a cover is empty (EXCLUDED)
     or a surviving leaf would exceed MAXDEP or the CPU cap is hit (NOT EXCLUDED at this depth).
Usage:
  /opt/homebrew/bin/python3 xa_indep.py box  mlo0 mhi0 mlo1 mhi1 [MAXDEP] [CPU]
  /opt/homebrew/bin/python3 xa_indep.py grid                      (the producer's 25 points of I_7 x I_8)
"""
import os
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_geom as G  # noqa: E402

H12 = {(0, 1), (1, 2)}
EX, EY = Fr(172481, 64000), Fr(147339, 40000)
LINES = G.band_lines(H12)
LINES_F = [(ax, float(t), [(float(e), float(s_)) for (e, s_) in sl]) for (ax, t, sl) in LINES]
START = 5


class Model:
    def __init__(self, mlo, mhi, sign=-1):
        mlo, mhi = Fr(mlo), Fr(mhi)
        assert mlo <= mhi and (mhi + 1) ** 2 < 2
        self.O = G.octagon(mlo, mhi, sign)
        self.poly = self.O['poly']
        c, a = G.cs(mhi)
        f_lb = G.f_of_w(c + a)
        self.Z = ((G.s + f_lb / 2, EX - f_lb / 2), (2 * G.s + f_lb / 2, EY - f_lb / 2))
        P = self.poly
        self.polyf = [(float(x), float(y)) for (x, y) in P]
        self.xr = (min(p[0] for p in P), max(p[0] for p in P))
        self.yr = (min(p[1] for p in P), max(p[1] for p in P))

    def support(self, n):
        return max(n[0] * x + n[1] * y for (x, y) in self.poly)


def chord_f(polyf, ax, u):
    P = polyf if ax == 'v' else [(y, x) for (x, y) in polyf]
    ys = []
    L = len(P)
    for i in range(L):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % L]
        if x1 != x2 and min(x1, x2) <= u <= max(x1, x2):
            ys.append(y1 + (u - x1) / (x2 - x1) * (y2 - y1))
    if len(ys) < 2:
        return None
    return (min(ys), max(ys))


def refute_exact(M, box, li):
    ax, t, slots = LINES[li]
    (x0, x1), (y0, y1) = box
    if ax == 'v':
        u0, u1, blo, bhi = t - x1, t - x0, y0, y1
    else:
        u0, u1, blo, bhi = t - y1, t - y0, x0, x1
    c0, c1 = G.chord_poly(M.poly, ax, u0), G.chord_poly(M.poly, ax, u1)
    if c0 is None or c1 is None:
        return False
    return not G.atc_line_ok(slots, bhi + max(c0[0], c1[0]), blo + min(c0[1], c1[1]))


def refute(M, box):
    (x0, x1), (y0, y1) = box
    bf = ((float(x0), float(x1)), (float(y0), float(y1)))
    for li, (ax, t, sl) in enumerate(LINES_F):
        if ax == 'v':
            u0, u1, blo, bhi = t - bf[0][1], t - bf[0][0], bf[1][0], bf[1][1]
        else:
            u0, u1, blo, bhi = t - bf[1][1], t - bf[1][0], bf[0][0], bf[0][1]
        c0, c1 = chord_f(M.polyf, ax, u0), chord_f(M.polyf, ax, u1)
        if c0 is None or c1 is None or c0[1] - c0[0] < 1e-9 or c1[1] - c1[0] < 1e-9:
            continue
        a, b = bhi + max(c0[0], c1[0]), blo + min(c0[1], c1[1])
        if any(E <= a + 1e-9 and S_ >= b - 1e-9 for (E, S_) in sl):
            continue
        if refute_exact(M, box, li):
            return True
    return False


def split(box):
    (x0, x1), (y0, y1) = box
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    return [((x0, xm), (y0, ym)), ((x0, xm), (ym, y1)), ((xm, x1), (y0, ym)), ((xm, x1), (ym, y1))]


def cover(M, depth):
    out = []
    stack = [(M.Z, 0)]
    while stack:
        b, dp = stack.pop()
        if refute(M, b):
            continue
        if dp >= depth:
            out.append((b, dp))
        else:
            stack += [(c, dp + 1) for c in split(b)]
    return out


def lin(n, b, want_max):
    (x0, x1), (y0, y1) = b
    if want_max:
        return max(n[0] * x0, n[0] * x1) + max(n[1] * y0, n[1] * y1)
    return min(n[0] * x0, n[0] * x1) + min(n[1] * y0, n[1] * y1)


def run(m0, m1, maxdep=18, cpu=600, log=print):
    t0 = time.process_time()
    MA, MB = Model(*m0), Model(*m1)
    NS = []
    for Mx in (MA, MB):
        for (n, _) in Mx.O['edges']:
            if n not in [q for (q, _) in NS]:
                NS.append((n, MA.support(n) + MB.support(n)))
    A, B = cover(MA, START), cover(MB, START)
    rnd = 0
    while True:
        rnd += 1
        # partner pruning fixpoint
        while True:
            if not A or not B:
                log("  round %d: cover empty -> EXCLUDED (cpu %.1f)" % (rnd, time.process_time() - t0))
                return True
            mxB = {i: max(lin(n, b, True) for (b, _) in B) for i, (n, c) in enumerate(NS)}
            mxA = {i: max(lin(n, b, True) for (b, _) in A) for i, (n, c) in enumerate(NS)}
            A2 = [(b, dp) for (b, dp) in A
                  if any(mxB[i] - lin(n, b, False) >= c for i, (n, c) in enumerate(NS))]
            B2 = [(b, dp) for (b, dp) in B
                  if any(mxA[i] - lin(n, b, False) >= c for i, (n, c) in enumerate(NS))]
            if len(A2) == len(A) and len(B2) == len(B):
                break
            A, B = A2, B2
        if not A or not B:
            continue
        log("  round %d: surviving leaves %d / %d (max depth %d / %d)" % (
            rnd, len(A), len(B), max(dp for _, dp in A), max(dp for _, dp in B)))
        if max(dp for _, dp in A + B) >= maxdep or time.process_time() - t0 > cpu:
            log("  NOT EXCLUDED at max depth %d / cpu %.1f" % (maxdep, time.process_time() - t0))
            return False
        A = [(c, dp + 1) for (b, dp) in A for c in split(b) if not refute(MA, c)]
        B = [(c, dp + 1) for (b, dp) in B for c in split(b) if not refute(MB, c)]


def main():
    mode = sys.argv[1]
    if mode == 'box':
        ivs = [Fr(v) for v in sys.argv[2:6]]
        maxdep = int(sys.argv[6]) if len(sys.argv) > 6 else 18
        cpu = float(sys.argv[7]) if len(sys.argv) > 7 else 600
        print("box [%s,%s] x [%s,%s], sign (-,-), max depth %d, cpu cap %.0f" % (*ivs, maxdep, cpu))
        ok = run((ivs[0], ivs[1]), (ivs[2], ivs[3]), maxdep, cpu)
        print("XA INDEP BOX EXCLUDED" if ok else "XA INDEP BOX NOT EXCLUDED")
    elif mode == 'grid':
        lo7, hi7 = Fr(492689, 1280000), Fr(497689, 1280000)
        lo8, hi8 = Fr(497689, 1280000), Fr(502689, 1280000)
        nex = 0
        for i in range(5):
            for j in range(5):
                p = lo7 + (hi7 - lo7) * i / 4
                q = lo8 + (hi8 - lo8) * j / 4
                ok = run((p, p), (q, q), 18, 300, log=lambda *a: None)
                nex += ok
                print("point (%s, %s): %s" % (p, q, "EXCLUDED" if ok else "NOT EXCLUDED"), flush=True)
        print("grid points excluded: %d of 25" % nex)
        print("XA INDEP GRID PASS" if nex == 25 else "XA INDEP GRID INCOMPLETE")


if __name__ == '__main__':
    main()
