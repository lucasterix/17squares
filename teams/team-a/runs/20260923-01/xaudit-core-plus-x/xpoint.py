"""Auditor's exact point evaluator (own code; uses only xk.py primitives written by the auditor).

A configuration: r, two unit squares given by centre z and a rational unit edge direction u (as in the producer's
candidate files), optionally core left ends p and bottoms b.  All numbers exact.

Functions:
  sq(z, u)                     -> K = (cx, cy, c, g, 1/2) with the first-quadrant normal (c, g), c > 0, g >= 0
  atoms_rcore(...)             -> list of (name, excess) for R_core^0 (+SC), JB rows/columns, C2+ (if b given), AN
  point_rcert(r, K1, K2)       -> (feasible?, list of violated atoms) for the p-free relaxation R_cert at a point:
                                  C0, SC, C4, AN, JB rows, TA (Theorem A form (i)-(iii), exact), and capacity of
                                  Phi_1 u Phi_2 with the point-level Corollary 6* cuts >= 3.
Excess conventions: rectangle atoms use -(max separating gap over the axes n, n_perp, e_x, e_y); JB atoms use
sup(chord sum) - budget; SC uses f1 + f2 - D.  An atom holds iff excess <= 0.
"""
from fractions import Fraction as Fr

import xk
from xk import V, G, S, D_, DB, C, B, HALF


def sq(z, u):
    c, g = Fr(u[0]), Fr(u[1])
    assert c * c + g * g == 1
    for n in ((c, g), (-g, c), (-c, -g), (g, -c)):
        if n[0] > 0 and n[1] >= 0:
            return (Fr(z[0]), Fr(z[1]), n[0], n[1], HALF)
    raise AssertionError


def gap_rect(K, xi, yi):
    cx, cy, c, g, h = K
    P = xk.verts(K)
    R = [(xi[0], yi[0]), (xi[1], yi[0]), (xi[1], yi[1]), (xi[0], yi[1])]
    best = None
    for ax in ((c, g), (-g, c), (Fr(1), Fr(0)), (Fr(0), Fr(1))):
        pa = [p[0] * ax[0] + p[1] * ax[1] for p in P]
        pb = [q[0] * ax[0] + q[1] * ax[1] for q in R]
        gg = max(min(pb) - max(pa), min(pa) - max(pb))
        best = gg if best is None or gg > best else best
    return best


def gap_sq(K1, K2):
    P1, P2 = xk.verts(K1), xk.verts(K2)
    best = None
    for ax in ((K1[2], K1[3]), (-K1[3], K1[2]), (K2[2], K2[3]), (-K2[3], K2[2])):
        pa = [p[0] * ax[0] + p[1] * ax[1] for p in P1]
        pb = [q[0] * ax[0] + q[1] * ax[1] for q in P2]
        gg = max(min(pb) - max(pa), min(pa) - max(pb))
        best = gg if best is None or gg > best else best
    return best


def transpose(K):
    """image under (x, y) -> (y, x): normal (c, g) -> (g, c); first-quadrant representative."""
    cx, cy, c, g, h = K
    return sq((cy, cx), (g, c))


def sup_sum_vchords(Ks, lo, hi):
    return xk.sup_sum_hchords([transpose(K) for K in Ks], lo, hi)


def vshadow(K, band):
    """open y-projection of int K cap {x in open band}."""
    return xk.hshadow(transpose(K), band)


def f_of(K):
    w = K[2] + K[3]
    return w - G * (w * w - 1)


def contain_excess(K):
    P = xk.verts(K)
    return max(max(-p[0], -p[1], p[0] - V, p[1] - V) for p in P)


def atoms_rcore(r, K1, K2, p, b=None, jb=True, an=True):
    Ks = [K1, K2]
    cores = [(pi, pi + S) for pi in p]
    at = []
    for j in range(2):
        at.append(("C0 Q%d in container" % (j + 1), contain_excess(Ks[j])))
    at.append(("C0 interiors disjoint", -gap_sq(K1, K2)))
    at.append(("SC f1+f2<=D", f_of(K1) + f_of(K2) - DB))
    at += [("C1 p1>=0", -p[0]), ("C1 p2>=p1+s", p[0] + S - p[1]), ("C1 p3>=p2+s", p[1] + S - p[2]),
           ("C1 p3+s<=V", p[2] + S - V)]
    for j in range(2):
        K = Ks[j]
        for i in range(3):
            at.append(("C2 Q%d core%d" % (j + 1, i + 1), -gap_rect(K, cores[i], C[r])))
        for l in range(4):
            if l != r:
                for i in range(4):
                    at.append(("C4 Q%d B%d x C%d" % (j + 1, i, l), -gap_rect(K, B[i], C[l])))
        for i in range(3):
            for k in range(4):
                lo, hi = max(cores[i][0], C[k][0]), min(cores[i][1], C[k][1])
                if lo < hi:
                    for m in range(4):
                        at.append(("C5 Q%d core%d C%d B%d" % (j + 1, i + 1, k, m), -gap_rect(K, (lo, hi), B[m])))
        if b is not None:
            for i in range(3):
                at.append(("C2+ Q%d full core%d" % (j + 1, i + 1), -gap_rect(K, cores[i], (b[i], b[i] + S))))
        if an:
            # AN: int Q meets B x C_r (given C4) and J x B
            e1 = min(gap_rect(K, B[i], C[r]) for i in range(4))
            e2 = min(gap_rect(K, C[k], B[m]) for k in range(4) for m in range(4))
            at.append(("AN Q%d meets B x C_r" % (j + 1), e1))
            at.append(("AN Q%d meets J x B" % (j + 1), e2))
    if b is not None:
        for i in range(3):
            at.append(("C2+ b%d>=rs" % (i + 1), r * S - b[i]))
            at.append(("C2+ b%d<=rs+d" % (i + 1), b[i] - r * S - D_))
    if jb:
        for l in range(4):
            at.append(("JB row C%d" % l, xk.sup_sum_hchords(Ks, C[l][0], C[l][1]) - G - (1 if l == r else 0)))
        for k in range(4):
            lo, hi = C[k]
            pts = sorted({lo, hi} | {e for cc in cores for e in cc if lo < e < hi})
            for a, bb in zip(pts, pts[1:]):
                mid = (a + bb) / 2
                inc = any(cc[0] < mid < cc[1] for cc in cores)
                at.append(("JB col C%d (%s,%s) %s" % (k, a, bb, "in core" if inc else "outside"),
                           sup_sum_vchords(Ks, a, bb) - G - (0 if inc else 1)))
    return at


# ------------------------------------------------------------------ point-level corner lemma (Lemma 6*) and TA
def open_vchord(K, x):
    x0, x1 = xk.xext(K)
    if not (x0 < x < x1):
        return None
    return xk.vchord(K, x)


def open_hchord(K, y):
    y0, y1 = xk.yext(K)
    if not (y0 < y < y1):
        return None
    return xk.hchord(K, y)


def lemma6star_point(K, sx, sy, X, Y, ylo, xhi):
    """Exact test of the hypotheses (H1')-(H4') and the width inequality of Lemma 6* at one square
    (X, Y, ylo, xhi are PRIMED values)."""
    cx, cy, c, g, h = K
    if sx == sy:
        cp, gp = c, g
    else:
        cp, gp = g, c
    if not (cp > 0 and gp > 0):
        return False
    xc, yc = sx * cx, sy * cy
    w = cp + gp
    # (H1') x' = X meets closed edge e'_- and int Q'
    if not (xc - w / 2 < X <= xc + (gp - cp) / 2):
        return False
    # (H2') y' = Y meets e'_+ and int Q'
    if not (yc + (gp - cp) / 2 <= Y < yc + w / 2):
        return False
    # (H3') open chord at x' = X has upper end > ylo'  (original line x = sx X)
    vc = open_vchord(K, sx * X)
    if vc is None:
        return False
    up = vc[1] if sy == 1 else -vc[0]
    if not up > ylo:
        return False
    hc = open_hchord(K, sy * Y)
    if hc is None:
        return False
    left = hc[0] if sx == 1 else -hc[1]
    if not left < xhi:
        return False
    return (xhi - X) ** 2 + (Y - ylo) ** 2 < 1


def point_cuts(K, r):
    cuts = set()
    for typ, X in xk.XS:
        for Y in xk.pinned_Ys(r):
            for sx in (1, -1):
                for sy in (1, -1):
                    ylos = [Fr(m + 1) for m in range(4)] if sy == 1 else [-(m + G) for m in range(4)]
                    xhis = [m + G for m in range(4)] if sx == 1 else [-Fr(m + 1) for m in range(4)]
                    if any(lemma6star_point(K, sx, sy, sx * X, sy * Y, yl, xh) for yl in ylos for xh in xhis):
                        cuts.add((typ, X))
    return sorted(cuts)


def ta_point(K, r):
    """Theorem A hypotheses (i)-(iii) at the point (r in {1,2}; r = 2 by y-reflection)."""
    if r not in (1, 2):
        return False
    if r == 2:
        K = sq((K[0], V - K[1]), (K[2], -K[3]))
    # (i) G_x(Q) meets (s+d, 3s)
    gx = xk.hshadow(K, C[1])
    if gx is None or not (gx[0] < 3 * S and gx[1] > S + D_):
        return False
    Kr = sq((V - K[0], K[1]), (-K[2], K[3]))
    X, Y = 2 * S, 2 * S + D_
    return (lemma6star_point(K, 1, 1, X, Y, Fr(2), 2 + G) and lemma6star_point(Kr, 1, 1, X, Y, Fr(2), 2 + G))


def phi_point(K, r):
    out = []
    gx = xk.hshadow(K, C[r])
    if gx:
        out.append(gx)
    for m in range(4):
        fx = xk.hshadow(K, B[m])
        if fx is None:
            continue
        for k in range(4):
            lo, hi = max(fx[0], C[k][0]), min(fx[1], C[k][1])
            if lo < hi:
                out.append((lo, hi))
    return out


def point_rcert(r, K1, K2, jb=True):
    """Exact evaluation of the p-free relaxation R_cert at the point (K1, K2); returns (feasible, violations)."""
    bad = []
    Ks = [K1, K2]
    for j in range(2):
        if contain_excess(Ks[j]) > 0:
            bad.append("C0 container Q%d" % (j + 1))
    if gap_sq(K1, K2) < 0:
        bad.append("C0 overlap")
    if f_of(K1) + f_of(K2) > DB:
        bad.append("SC")
    for j in range(2):
        K = Ks[j]
        for l in range(4):
            if l != r and any(gap_rect(K, B[i], C[l]) < 0 for i in range(4)):
                bad.append("C4 Q%d row %d" % (j + 1, l))
        if not any(gap_rect(K, B[i], C[r]) < 0 for i in range(4)):
            bad.append("AN1 Q%d" % (j + 1))
        if not any(gap_rect(K, C[k], B[m]) < 0 for k in range(4) for m in range(4)):
            bad.append("AN2 Q%d" % (j + 1))
        if ta_point(K, r):
            bad.append("TA Q%d" % (j + 1))
    if jb:
        for l in range(4):
            if xk.sup_sum_hchords(Ks, C[l][0], C[l][1]) > G + (1 if l == r else 0):
                bad.append("JB row %d" % l)
    cap = xk.capacity(phi_point(K1, r) + phi_point(K2, r), point_cuts(K1, r) + point_cuts(K2, r))
    if cap < 3:
        bad.append("capacity %d" % cap)
    return (not bad), bad
