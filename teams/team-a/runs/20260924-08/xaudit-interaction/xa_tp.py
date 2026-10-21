"""xa_tp.py -- auditor's independent re-implementation of the T-only tilt-point model of TEAM-A-R08-ATC-TP.

Own code (non-author); only xa_geom / xa_w14 are imported.  Exact Fractions in every decision.

Model at a pinned tilt pair (both T squares typed in one cell of a constant hole set H):
  (Z)  typing box from MY OWN W14 live components and the C14X sub-label rows B2/B3 (xa_w14.typing_box);
  (A)  single-square ATC(a), Fix anchors, on the SAME 41 rational lines per band and axis as the claim
       (lo + (hi-lo) r/40, r = 1..39, and lo + (hi-lo)/10^6, hi - (hi-lo)/10^6, band C_k = (lo, hi));
  (TT) exact separating-axis disjointness of the two T squares.
Algorithm (different from the worker's): bisection of the longer side; single-square box refutation from
half-plane envelopes (lower envelope = max of lower bounds, convex; upper = min of upper bounds, concave,
so over an offset interval the worst values are at its two ends); then a partner-pruning fixpoint: an
A-box is dropped when NO B-box admits separation from it (and vice versa), survivors are bisected and
re-refuted.  Invariant: every admissible pair (z0, z1) has z0 in some A-box and z1 in some B-box.
EXCLUDED when one list becomes empty.  NOT EXCLUDED when a surviving box reaches the depth limit.

Usage: /opt/homebrew/bin/python3 xa_tp.py INSTANCE m0 m1 g0 g1 [maxdepth]
  INSTANCE in si12_0102, si20_0101, si20_0202, cross20 (T0 in 0101, T1 in 0202; positive control)
"""
import sys
import time
from fractions import Fraction as Fr

from xa_geom import V, S, D, GAM, Square
from xa_w14 import typing_box

INST = {
    'si12_0102': ({(0, 1), (1, 2)}, ((0, '1'), (0, '2')), ((0, '1'), (0, '2'))),
    'si20_0101': ({(1, 1), (2, 2)}, ((0, '1'), (0, '1')), ((0, '1'), (0, '1'))),
    'si20_0202': ({(1, 1), (2, 2)}, ((0, '2'), (0, '2')), ((0, '2'), (0, '2'))),
    'cross20':   ({(1, 1), (2, 2)}, ((0, '1'), (0, '1')), ((0, '2'), (0, '2'))),
}
NL = 40


class Shape:
    def __init__(self, m, g):
        self.sq = Square.from_half_tan(0, 0, m, g)
        c, a = self.sq.c, self.sq.a
        self.w = abs(c) + abs(a)
        self.f = self.w - GAM * (self.w * self.w - 1)
        cs = self.sq.corners()
        self.xr = (min(p[0] for p in cs), max(p[0] for p in cs))
        self.yr = (min(p[1] for p in cs), max(p[1] for p in cs))
        self.normals = [self.sq.u(), self.sq.v()]
        hp = []
        for n in self.normals:
            hp += [n, (-n[0], -n[1])]
        # vertical lines: n0 U + n1 Y < 1/2  ->  Y < (1/2 - n0 U)/n1 (n1 > 0) or Y > ... (n1 < 0)
        self.v_lo = [(Fr(1, 2) / n[1], -n[0] / n[1]) for n in hp if n[1] < 0]
        self.v_hi = [(Fr(1, 2) / n[1], -n[0] / n[1]) for n in hp if n[1] > 0]
        # horizontal lines: n0 X + n1 U < 1/2 -> X < (1/2 - n1 U)/n0 (n0 > 0) or X > ... (n0 < 0)
        self.h_lo = [(Fr(1, 2) / n[0], -n[1] / n[0]) for n in hp if n[0] < 0]
        self.h_hi = [(Fr(1, 2) / n[0], -n[1] / n[0]) for n in hp if n[0] > 0]
        assert len(self.v_lo) == 2 and len(self.v_hi) == 2 and len(self.h_lo) == 2 and len(self.h_hi) == 2

    def halfwidth(self, n):
        u, v = self.normals
        return (abs(n[0] * u[0] + n[1] * u[1]) + abs(n[0] * v[0] + n[1] * v[1])) / 2


def lines_for(H):
    occ = [(k, l) for k in range(4) for l in range(4) if (k, l) not in H]
    out = []
    for axis in ('v', 'h'):
        for k in range(4):
            lo, hi = k * S + D, (k + 1) * S
            ts = [lo + (hi - lo) * Fr(r, NL) for r in range(1, NL)] + [lo + (hi - lo) / 10 ** 6,
                                                                      hi - (hi - lo) / 10 ** 6]
            other = sorted(l for (kk, l) in occ if kk == k) if axis == 'v' else \
                sorted(kk for (kk, l) in occ if l == k)
            G = [(j * S + D, (j + 1) * S) for j in other]         # Fix anchors [Q1, Q0 + s]
            E = [Fr(0)]
            for (g, h) in G:
                E.append(max(E[-1], h - 1) + 1)
            Sx = [V]
            for (g, h) in reversed(G):
                Sx.append(min(Sx[-1], g + 1) - 1)
            Sx.reverse()
            slots = list(zip(E, Sx))
            for t in ts:
                out.append((axis, t, slots))
    return out


def env(pairs, u, mode):
    vals = [b0 + b1 * u for (b0, b1) in pairs]
    return max(vals) if mode == 'max' else min(vals)


def refuted(sh, box, lines):
    x0, x1, y0, y1 = box
    for (axis, t, slots) in lines:
        if axis == 'v':
            u0, u1 = t - x1, t - x0
            if not (sh.xr[0] < u0 and u1 < sh.xr[1]):
                continue
            amax = y1 + max(env(sh.v_lo, u0, 'max'), env(sh.v_lo, u1, 'max'))
            bmin = y0 + min(env(sh.v_hi, u0, 'min'), env(sh.v_hi, u1, 'min'))
        else:
            u0, u1 = t - y1, t - y0
            if not (sh.yr[0] < u0 and u1 < sh.yr[1]):
                continue
            amax = x1 + max(env(sh.h_lo, u0, 'max'), env(sh.h_lo, u1, 'max'))
            bmin = x0 + min(env(sh.h_hi, u0, 'min'), env(sh.h_hi, u1, 'min'))
        if all(amax < E or bmin > Sx for (E, Sx) in slots):
            return True
    return False


def bisect(box):
    x0, x1, y0, y1 = box
    if x1 - x0 >= y1 - y0:
        xm = (x0 + x1) / 2
        return [(x0, xm, y0, y1), (xm, x1, y0, y1)]
    ym = (y0 + y1) / 2
    return [(x0, x1, y0, ym), (x0, x1, ym, y1)]


def cover(sh, Z, depth, lines):
    kept, nref, stack = [], 0, [(Z, 0)]
    while stack:
        box, dep = stack.pop()
        if refuted(sh, box, lines):
            nref += 1
            continue
        if dep >= depth:
            kept.append((box, dep))
        else:
            stack += [(b, dep + 1) for b in bisect(box)]
    return kept, nref


def compatible(sh0, b0, sh1, b1):
    """Some pair of centres in b0 x b1 admits a separating edge normal (exact, corners of the difference box)."""
    x0, x1, y0, y1 = b0
    p0, p1, q0, q1 = b1
    dxl, dxh, dyl, dyh = p0 - x1, p1 - x0, q0 - y1, q1 - y0
    for (own, oth) in ((sh0, sh1), (sh1, sh0)):
        for n in own.normals:
            need = Fr(1, 2) + oth.halfwidth(n)
            mx = n[0] * (dxh if n[0] > 0 else dxl) + n[1] * (dyh if n[1] > 0 else dyl)
            mn = n[0] * (dxl if n[0] > 0 else dxh) + n[1] * (dyl if n[1] > 0 else dyh)
            if mx >= need or -mn >= need:
                return True
    return False


def run(inst, m0, m1, g0, g1, maxdepth=26, start=10, log=print):
    H, cell0, cell1 = INST[inst]
    lines = lines_for(H)
    sh0, sh1 = Shape(m0, g0), Shape(m1, g1)
    Z0 = typing_box(H, sh0.f, *cell0)
    Z1 = typing_box(H, sh1.f, *cell1)
    Z0 = (Z0[0][0], Z0[0][1], Z0[1][0], Z0[1][1])
    Z1 = (Z1[0][0], Z1[0][1], Z1[1][0], Z1[1][1])
    log("typing boxes: Z0 = %s  Z1 = %s" % ([str(x) for x in Z0], [str(x) for x in Z1]))
    A, r0 = cover(sh0, Z0, start, lines)
    B, r1 = cover(sh1, Z1, start, lines)
    nref = r0 + r1
    rnd = 0
    while True:
        rnd += 1
        # partner-pruning fixpoint
        while True:
            A2 = [b for b in A if any(compatible(sh0, b[0], sh1, c[0]) for c in B)]
            B2 = [c for c in B if any(compatible(sh0, b[0], sh1, c[0]) for b in A2)]
            stable = len(A2) == len(A) and len(B2) == len(B)
            A, B = A2, B2
            if stable or not A or not B:
                break
        log("  round %d: surviving boxes %d / %d, refuted so far %d" % (rnd, len(A), len(B), nref))
        if not A or not B:
            return True, nref, rnd
        if any(d >= maxdepth for (_, d) in A + B):
            return False, nref, rnd
        newA, newB = [], []
        for (L, new, sh) in ((A, newA, sh0), (B, newB, sh1)):
            for (box, d) in L:
                for c in bisect(box):
                    if refuted(sh, c, lines):
                        nref += 1
                    else:
                        new.append((c, d + 1))
        A, B = newA, newB


def main():
    inst = sys.argv[1]
    m0, m1 = Fr(sys.argv[2]), Fr(sys.argv[3])
    g0, g1 = int(sys.argv[4]), int(sys.argv[5])
    md = int(sys.argv[6]) if len(sys.argv) > 6 else 26
    t0 = time.time()
    print("xa_tp %s m=(%s, %s) signs (%+d, %+d) maxdepth %d" % (inst, m0, m1, g0, g1, md), flush=True)
    ok, nref, rnd = run(inst, m0, m1, g0, g1, maxdepth=md, log=lambda s: print(s, flush=True))
    print("refuted boxes %d, rounds %d, %.0f s" % (nref, rnd, time.time() - t0))
    print("XA TP EXCLUDED" if ok else "XA TP NOT EXCLUDED (depth limit)")


if __name__ == "__main__":
    main()
