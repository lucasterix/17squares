"""pf_fast.py -- floating-point PROPOSAL machinery for p3fold.py (never evidence).
For an option it computes, on the sample grid QS x QS, bitmasks proposing
  * P3 counts (points of the lattice in the inner rectangle int K; or 1 from the free-set reach test);
  * column / row attributions for FOLD (points of int K by canonical column/row; Lemma SIDE);
using the fact that along a vertical (horizontal) line every such set of phases is an interval.
Every refutation built from these proposals is re-verified exactly in p3fold.py; an inaccurate proposal
can only cost refutation power, never soundness."""
import math
from bisect import bisect_left, bisect_right
from p3cert2 import QS, CORNERS
from c13r2_kernel import s, d, h
SF = float(s); DF = float(d); HF = float(h)
GRID = [DF + HF * float(q) for q in QS]          # a-values = b-values (same list)
NQ = len(GRID)
FULL = (1 << NQ) - 1
MARG = 1e-10

def _mask(lo, hi):
    """bits of the grid points strictly inside (lo, hi), shrunk by MARG."""
    lo += MARG; hi -= MARG
    if not lo < hi:
        return 0
    i0 = bisect_right(GRID, lo); i1 = bisect_left(GRID, hi)
    if i1 <= i0:
        return 0
    return ((1 << i1) - 1) ^ ((1 << i0) - 1)

def _rect_interval(cx, cy, n1x, n1y, n2x, n2y, e1, e2, X):
    """open interval of y with (X, y) in the open rectangle {|n1.(p-c)|<e1, |n2.(p-c)|<e2}."""
    dx = X - cx; lo = -1e18; hi = 1e18
    for nx, ny, e in ((n1x, n1y, e1), (n2x, n2y, e2)):
        base = nx * dx
        if abs(ny) < 1e-15:
            if abs(base) >= e:
                return None
            continue
        a = (-e - base) / ny; b = (e - base) / ny
        if a > b:
            a, b = b, a
        lo = max(lo, a + cy); hi = min(hi, b + cy)
    return (lo, hi) if lo < hi else None

def _halfline(c0, c1, T):
    """set of b with c0 - c1 b > T, as an interval (lo, hi)."""
    if abs(c1) < 1e-15:
        return (-1e18, 1e18) if c0 > T else None
    x = (c0 - T) / c1
    return (-1e18, x) if c1 > 0 else (x, 1e18)

def _both(P, Q, TD, T):
    """P = (aP, bP) meaning P(b) = aP - bP b, same for Q: interval of b with P + TD Q > T and P - TD Q > T."""
    i1 = _halfline(P[0] + TD * Q[0], P[1] + TD * Q[1], T)
    i2 = _halfline(P[0] - TD * Q[0], P[1] - TD * Q[1], T)
    if i1 is None or i2 is None:
        return None
    lo = max(i1[0], i2[0]); hi = min(i1[1], i2[1])
    return (lo, hi) if lo < hi else None

def build(o, cph, sph, TD, rmax, rho):
    """fills o.p3m (list over ia of (c1, c2)), o.cm (list over ia of {M: (m1, m2)}), o.rm (list over ib of
    {N: (m1, m2)})."""
    kx, ky = (float(x) for x in CORNERS[o.ci])
    ex0, ex1, ey0, ey1 = (float(x) for x in o.E)
    ecx = (ex0 + ex1) / 2; ecy = (ey0 + ey1) / 2; rx = (ex1 - ex0) / 2; ry = (ey1 - ey0) / 2
    n1 = (float(cph), float(o.sg * sph)); n2 = (float(-o.sg * sph), float(cph))
    TD = float(TD); rmax = float(rmax); rho = float(rho)
    Rf = o.Rf
    p3m = []; cm = []; rm_h = []; hmc = []; hmr = []
    # G + E octagon half-widths along x, y, n1, n2
    hx = rx + rho * (abs(n1[0]) + abs(n2[0])); hy = ry + rho * (abs(n1[1]) + abs(n2[1]))
    h1 = rho + rx * abs(n1[0]) + ry * abs(n1[1]); h2 = rho + rx * abs(n2[0]) + ry * abs(n2[1])
    thr = rmax * (1 + TD * TD / 2) + 1e-9
    r1 = rx * abs(n1[0]) + ry * abs(n1[1]); r2 = rx * abs(n2[0]) + ry * abs(n2[1])
    px = kx + ecx; py = ky + ecy
    for axis in (0, 1):
        # axis 0: vertical lines x = a (index ia), masks over b; axis 1: horizontal lines y = b, masks over a
        for iu, u in enumerate(GRID):
            cells = {}
            if Rf is not None:
                cx, cy, m1x, m1y, m2x, m2y, e1, e2 = Rf
                for M in (0, 1):
                    if axis == 0:
                        itv = _rect_interval(cx, cy, m1x, m1y, m2x, m2y, e1, e2, u + M * SF)
                    else:
                        itv = _rect_interval(cy, cx, m1y, m1x, m2y, m2x, e1, e2, u + M * SF)
                    if itv is None:
                        continue
                    for N in (0, 1):
                        mk = _mask(itv[0] - N * SF, itv[1] - N * SF)
                        if mk:
                            cells[(M, N)] = mk      # axis 0: (col M, row N); axis 1: (row M, col N)
            # sides (Lemma SIDE) along this line: A1 = alpha1 - beta1 v, A2 = alpha2 - beta2 v
            if axis == 0:
                A1 = ((px - u) * n1[0] + py * n1[1], n1[1]); A2 = ((px - u) * n2[0] + py * n2[1], n2[1])
            else:
                A1 = (px * n1[0] + (py - u) * n1[1], n1[0]); A2 = (px * n2[0] + (py - u) * n2[1], n2[0])
            neg = lambda F: (-F[0], -F[1])
            sd = {}
            if rmax > 0:
                for key, P, Q, rp, rq in ((('c', 1), A1, A2, r1, r2), (('c', 0), neg(A1), A2, r1, r2),
                                          (('r', 1), A2, A1, r2, r1), (('r', 0), neg(A2), A1, r2, r1)):
                    itv = _both(P, Q, TD, thr + rp + TD * rq)
                    if itv is not None:
                        mk = _mask(itv[0], itv[1])
                        if mk:
                            sd[key] = mk
            own = 'c' if axis == 0 else 'r'
            # hole-motion witnesses (Lemma HM): along the line the SAME square has its point of index 1 at an
            # earlier sample and its point of index 0 at a later sample, in the same column (row)
            hm = {}
            for m in (0, 1):
                C1 = cells.get((m, 1), 0); C0 = cells.get((m, 0), 0)
                if C1 and C0:
                    lo1 = (C1 & -C1).bit_length() - 1; hi0 = C0.bit_length() - 1
                    if lo1 < hi0:
                        hm[m] = (lo1, hi0)
            (hmc if axis == 0 else hmr).append(hm)
            dic = {}
            for m in (0, 1):
                a1 = 0
                for n in (0, 1):
                    mk = cells.get((m, n), 0)
                    a1 |= mk
                a2 = cells.get((m, 0), 0) & cells.get((m, 1), 0)
                a1 |= sd.get((own, m), 0)
                if a1:
                    dic[m] = (a1, a2)
            if axis == 0:
                cm.append(dic)
                c1 = 0; c2 = 0
                vals = list(cells.values())
                for i, mk in enumerate(vals):
                    c1 |= mk
                    for mk2 in vals[i + 1:]:
                        c2 |= mk & mk2
                # reach: outside the octagon z - kappa - ec in slabs
                qx = u - kx - ecx
                if abs(qx) > hx * (1 + 1e-9) + 1e-12:
                    reach = FULL
                else:
                    lo = -hy; hi = hy
                    for (nx, ny, hh) in ((n1[0], n1[1], h1), (n2[0], n2[1], h2)):
                        a = (-hh - nx * qx) / ny; b = (hh - nx * qx) / ny
                        if a > b:
                            a, b = b, a
                        lo = max(lo, a); hi = min(hi, b)
                    mg = rho * 1e-9 + 1e-12
                    inside = _mask(lo + ky + ecy - 2 * mg - 2 * MARG, hi + ky + ecy + 2 * mg + 2 * MARG) if lo < hi else 0
                    reach = FULL & ~inside
                p3m.append((c1 | reach, c2))
            else:
                rm_h.append(dic)
    o.p3m = p3m; o.cm = cm; o.rm = rm_h; o.hmc = hmc; o.hmr = hmr
