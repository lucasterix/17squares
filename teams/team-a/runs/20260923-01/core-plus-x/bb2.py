"""Engine v2 for box certificates of R_core (family A-CORE, worker core-plus-x).  ONE code path, two number modes:
  exact mode  (fractions.Fraction, TOL = 0)   -> the only mode whose kills count (bb2_verify.py);
  float mode  (float, TOL = 1e-9 margins)     -> discovery / steering only (bb2_search.py).

A box is (root, kt, it, kx, ix, ky, iy) (bb2 roots below).  Square parameters: normal parameter t (normal angle
2 atan t), centre (x, y).  Key object (Lemma 7 with zero x-uncertainty, CORE_PLUS.md sec. 4.3): the square
K0 with centre (0, y_m), normal n(t_m), half side 1/2 - m0, m0 = sqrt2 * max|t - t_m| + h_y.  Every square Q of the
box with centre x-coordinate x_Q contains K0 + (x_Q, 0).  Hence x-translation-invariant quantities of Q (chord
lengths at a height, band-shadow lengths) are bounded below by those of K0, and x-dependent atoms are handled by
exact Minkowski computations over the whole x-range of the box.

Tests (each implies that NO (Q1, Q2) of the node satisfies R_core):
 single: S1 SC-tilt; S2 containment (y-extent of K0, or empty admissible x-range); S3 C4 over the whole
         admissible x-range (open forbidden x-intervals cover it); S4 Theorem A family; S5 capacity of the x-certain
         forbidden set Phi < 3.
 pair:   P1 SC; PM measure |G_1| + |G_2| - overlap > D; P4 JB rows (x-free); P2 disjointness via the Minkowski
         difference chord; P3 capacity of Phi_1 u Phi_2 (x-certain) < 3; P5 (small boxes) run-01 style test with the
         JB column budgets on the full Lemma-7 inner squares.
"""
import math
from fractions import Fraction as Fr

_V = Fr(11689, 2500)
_G = _V - 4
_S = Fr(3937, 4000)
_D = _V - 4 * _S


class Mode:
    def __init__(self, exact):
        self.exact = exact
        cv = (lambda z: Fr(z)) if exact else (lambda z: float(z))
        self.cv = cv
        self.V, self.G, self.S, self.DD = cv(_V), cv(_G), cv(_S), cv(_D)
        self.DB = self.S + self.DD
        self.C = [(cv(k * _S + _D), cv((k + 1) * _S)) for k in range(4)]
        self.B = [(cv(i + _G), cv(i + 1)) for i in range(4)]
        self.SQ2UP = cv(Fr(14142136, 10000000))
        self.SQ2LO = cv(Fr(14142135, 10000000))
        self.F_LOWER = self.SQ2LO - self.G
        self.HALF = cv(Fr(1, 2))
        self.ONE = cv(1)
        self.ZERO = cv(0)
        self.TOL = cv(0) if exact else 1e-9


EX = Mode(True)
FL = Mode(False)
assert Fr(14142135, 10000000) ** 2 < 2 < Fr(14142136, 10000000) ** 2

# ---------------------------------------------------------------- boxes
ROOTS = {}
WEIGHT = (Fr(2), Fr(1, 2), Fr(1))      # split priority weights for (t, x, y)


def set_roots(dom=None):
    """dom: {"t1": [lo, hi], "t2": [lo, hi]} strings; x of root 1 is [1/2, V/2] (mirror WLOG)."""
    dom = dom or {}
    t1 = tuple(Fr(v) for v in dom.get("t1", ["0", "1"]))
    t2 = tuple(Fr(v) for v in dom.get("t2", ["0", "1"]))
    ROOTS[1] = (t1, (Fr(1, 2), _V / 2), (Fr(1, 2), _V - Fr(1, 2)))
    ROOTS[2] = (t2, (Fr(1, 2), _V - Fr(1, 2)), (Fr(1, 2), _V - Fr(1, 2)))
    _WC.clear()


_WC = {}


def width(box, a):
    key = (box[0], a, box[1 + 2 * a])
    w = _WC.get(key)
    if w is None:
        lo, hi = ROOTS[box[0]][a]
        w = WEIGHT[a] * (hi - lo) / (2 ** key[2])
        _WC[key] = w
    return w


def size(box):
    return max(width(box, a) for a in range(3))


def split(box):
    ws = [width(box, a) for a in range(3)]
    a = max(range(3), key=lambda j: (ws[j], -j))
    c1, c2 = list(box), list(box)
    k, i = box[1 + 2 * a], box[2 + 2 * a]
    c1[1 + 2 * a], c1[2 + 2 * a] = k + 1, 2 * i
    c2[1 + 2 * a], c2[2 + 2 * a] = k + 1, 2 * i + 1
    return [tuple(c1), tuple(c2)]


def coords(box, M):
    out = []
    for (lo, hi), k, i in zip(ROOTS[box[0]], box[1::2], box[2::2]):
        w = (hi - lo) / (2 ** k)
        out += [M.cv(lo + i * w), M.cv(lo + (i + 1) * w)]
    return out


def vol(box):
    e = coords(box, EX)
    return float((e[1] - e[0]) * (e[3] - e[2]) * (e[5] - e[4]))


# ---------------------------------------------------------------- geometry (mode agnostic)
def frame(t):
    q = 1 + t * t
    return ((1 - t * t) / q, 2 * t / q)


def square(cx, cy, n, hs):
    c, g = n
    return [(cx + hs * (a * c - b * g), cy + hs * (a * g + b * c)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def closed_chord(P, axis, lev):
    o = 1 - axis
    pts = []
    for j in range(len(P)):
        a, b = P[j], P[(j + 1) % len(P)]
        if a[o] == b[o]:
            if a[o] == lev:
                pts += [a[axis], b[axis]]
            continue
        lo, hi = (a[o], b[o]) if a[o] < b[o] else (b[o], a[o])
        if lo <= lev <= hi:
            t = (lev - a[o]) / (b[o] - a[o])
            pts.append(a[axis] + t * (b[axis] - a[axis]))
    return (min(pts), max(pts)) if pts else None


def shadow(P, axis, band):
    """projection on `axis` of int(P) cap {coordinate[1-axis] in open band}: open interval or None."""
    o = 1 - axis
    lo, hi = band
    lo_o = min(p[o] for p in P)
    hi_o = max(p[o] for p in P)
    if not (lo_o < hi and hi_o > lo):
        return None
    a, b = max(lo, lo_o), min(hi, hi_o)
    pts = [p[axis] for p in P if a <= p[o] <= b]
    for lev in (a, b):
        c = closed_chord(P, axis, lev)
        if c:
            pts += [c[0], c[1]]
    return (min(pts), max(pts))


def sup_chord_sum(Ps, axis, lo, hi):
    """sup over the open interval (lo, hi) of the sum of open chord lengths (see cpx_exact.sup_chord_sum)."""
    o = 1 - axis
    knots = sorted(set([lo, hi] + [p[o] for P in Ps for p in P if lo < p[o] < hi]))
    best = None
    for a, b in zip(knots, knots[1:]):
        mid = (a + b) / 2
        ta = tb = 0
        for P in Ps:
            if min(p[o] for p in P) < mid < max(p[o] for p in P):
                ca, cb = closed_chord(P, axis, a), closed_chord(P, axis, b)
                ta = ta + ((ca[1] - ca[0]) if ca else 0)
                tb = tb + ((cb[1] - cb[0]) if cb else 0)
        v = ta if ta > tb else tb
        if best is None or v > best:
            best = v
    return best


def covered(a, b, opens, tol):
    """True iff the closed interval [a, b] is covered by the union of the open intervals (shrunk by tol)."""
    iv = sorted((lo + tol, hi - tol) for lo, hi in opens if hi - lo > 2 * tol)
    cur = a
    while True:
        best = None
        for lo, hi in iv:
            if lo < cur < hi or (lo < cur and hi > cur):
                if best is None or hi > best:
                    best = hi
        if best is None:
            return False
        if best > b:
            return True
        cur = best


def capacity(forb, M, cuts=()):
    """Max number of pairwise disjoint open s-intervals (p, p+s) in [0, V] avoiding the open intervals `forb` and
    respecting the cuts.  A cut (X, 'L', k) with X = ks forbids p < X <= p + s; a cut (X, 'R', k) with X = ks + d
    forbids p <= X < p + s.  Each free closed component is split at the cuts strictly inside it; on a piece whose
    right end is an L-cut (resp. left end an R-cut) the cores must stay strictly away from that end, which lowers
    the count by one exactly when the piece length is an integer multiple of s.  Integer-ness is decided exactly
    (exact mode) or symbolically from the structural endpoints 0, V, ks, ks + d (float mode, generic otherwise).
    Cuts at component ends are ignored (over-count, conservative)."""
    iv = sorted((lo + M.TOL, hi - M.TOL) for lo, hi in forb if hi - lo > 2 * M.TOL)
    comps = []
    cur, cur_tag = M.ZERO, ("W0",)
    for lo, hi in iv:
        if lo > cur:
            comps.append(((cur, cur_tag), (lo, None)))
        if hi > cur:
            cur, cur_tag = hi, None
    if M.V > cur:
        comps.append(((cur, cur_tag), (M.V, ("WV",))))
    tot = 0
    cs = sorted(cuts)
    for (a, ta), (b, tb) in comps:
        pts = [(a, ta)] + [(c[0], (c[1], c[2])) for c in cs if a < c[0] < b] + [(b, tb)]
        for (u, tu), (v, tv) in zip(pts, pts[1:]):
            L = v - u
            n = int(math.floor((L + M.TOL) / M.S)) if not M.exact else L // M.S
            strict = (tu is not None and tu[0] == "R") or (tv is not None and tv[0] == "L")
            if strict and n > 0:
                if M.exact:
                    integer = (L / M.S).denominator == 1
                else:
                    integer = False
                    if tu is not None and tv is not None:
                        coef = lambda tg: (0, 0) if tg[0] == "W0" else (4, 1) if tg[0] == "WV" else \
                            (tg[1], 0) if tg[0] == "L" else (tg[1], 1)
                        (su, du), (sv, dv) = coef(tu), coef(tv)
                        integer = (dv - du) == 0
                if integer:
                    n -= 1
            tot += n
    return tot


def hull(points):
    pts = sorted(set(points))
    if len(pts) <= 2:
        return pts
    cross = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


# ---------------------------------------------------------------- per-box data
def w_range(t0, t1, M):
    wf = lambda t: (1 - t * t + 2 * t) / (1 + t * t)
    lo = min(wf(t0), wf(t1))
    hi = max(wf(t0), wf(t1))
    if t0 <= M.SQ2UP - 1 and t1 >= M.SQ2LO - 1:
        hi = M.SQ2UP
    return lo, hi


def single_data(box, r, M):
    t0, t1, x0, x1, y0, y1 = coords(box, M)
    d = {"box": (t0, t1, x0, x1, y0, y1), "kill": None}
    wlo, whi = w_range(t0, t1, M)
    d["fmin"] = whi - M.G * (whi * whi - 1)
    d["wmax"] = whi
    if d["fmin"] >= M.DB - M.F_LOWER + M.TOL:
        d["kill"] = "S1"
        return d
    tm = (t0 + t1) / 2
    n = frame(tm)
    dt = (t1 - t0) / 2
    hy = (y1 - y0) / 2
    m0 = M.SQ2UP * dt + hy
    if m0 >= M.HALF:
        d["K0"] = None
        return d
    ym = (y0 + y1) / 2
    K0 = square(M.ZERO, ym, n, M.HALF - m0)
    d["K0"] = K0
    d["n"], d["m0"], d["tm"] = n, m0, tm
    # S2: containment
    if min(p[1] for p in K0) < -M.TOL or max(p[1] for p in K0) > M.V + M.TOL:
        d["kill"] = "S2"
        return d
    xa = max(x0, -min(p[0] for p in K0))
    xb = min(x1, M.V - max(p[0] for p in K0))
    if xa > xb + M.TOL:
        d["kill"] = "S2"
        return d
    if xb < xa:           # float only: keep a degenerate range
        xb = xa
    d["X"] = (xa, xb)
    # S3: C4 forbidden x-intervals cover the admissible range
    forb = []
    for l in range(4):
        if l == r:
            continue
        sh = shadow(K0, 0, M.C[l])
        if sh is None:
            continue
        for i in range(4):
            forb.append((M.B[i][0] - sh[1], M.B[i][1] - sh[0]))
    if covered(xa, xb, forb, M.TOL):
        d["kill"] = "S3"
        return d
    # S6/S7: thm:anisotropic (inherited): int Q meets B x J and J x B; with (C4) int Q meets B x C_r.
    # Outer square (Lemma 7, outer form): every Q of the box lies in the square with centre (x_m, y_m), normal
    # n(t_m) and half side 1/2 + m, m = sqrt2 max|t - t_m| + sqrt(h_x^2 + h_y^2) <= sqrt2 dt + h_x + h_y.
    mo = M.SQ2UP * dt + (x1 - x0) / 2 + hy
    Kout = square((x0 + x1) / 2, ym, n, M.HALF + mo)
    axes = [n, (-n[1], n[0]), (M.ONE, M.ZERO), (M.ZERO, M.ONE)]
    def meets(xi, yi):
        R = [(xi[0], yi[0]), (xi[1], yi[0]), (xi[1], yi[1]), (xi[0], yi[1])]
        best = None
        for nn in axes:
            a = [p[0] * nn[0] + p[1] * nn[1] for p in Kout]
            b = [q[0] * nn[0] + q[1] * nn[1] for q in R]
            g = max(min(b) - max(a), min(a) - max(b))
            if best is None or g > best:
                best = g
        return best < M.TOL      # float: 'maybe meets' unless separated by more than TOL
    if not any(meets(M.B[i], M.C[r]) for i in range(4)):
        d["kill"] = "S6"
        return d
    if not any(meets(M.C[k], M.B[m]) for k in range(4) for m in range(4)):
        d["kill"] = "S7"
        return d
    # S4: Theorem A (Corollary A1) on the whole box
    if r in (1, 2):
        ya, yb = (y0, y1) if r == 1 else (M.V - y1, M.V - y0)
        rho = max(abs(x0 - M.V / 2), abs(x1 - M.V / 2), abs(ya - M.V / 2), abs(yb - M.V / 2))
        if rho < (1 - M.DD) / 2 - M.TOL:
            cg = max(abs(frame(t)[0] - frame(t)[1]) for t in (t0, t1))
            if cg <= M.DD - 2 * rho - M.TOL:
                d["kill"] = "S4"
                return d
    # certain forbidden x-set Phi over the admissible range: intersection over x in [xa, xb] of Phi(K0 + x)
    phi = []
    g = shadow(K0, 0, M.C[r])
    d["Glen"] = (g[1] - g[0]) if g else M.ZERO
    if g and (g[0] + xb) < (g[1] + xa):
        phi.append((g[0] + xb, g[1] + xa))
    for i in range(4):
        fx = shadow(K0, 0, M.B[i])
        if fx is None or not (fx[0] + xb < fx[1] + xa):
            continue
        a, b = fx[0] + xb, fx[1] + xa
        for k in range(4):
            lo, hi = max(a, M.C[k][0]), min(b, M.C[k][1])
            if lo < hi:
                phi.append((lo, hi))
    d["phi"] = phi
    d["cuts"] = corner_cuts(d, r, M, (t0, t1, x0, x1, y0, y1))
    if capacity(phi, M, d["cuts"]) < 3:
        d["kill"] = "S5"
        return d
    return d


def corner_cuts(d, r, M, box):
    """Vertical lines X (ends of column bands) that no row-r core may straddle, by the general corner lemma
    (Lemma 6*, CORE_PLUS.md sec. 5) applied robustly to every square of the box."""
    t0, t1, x0, x1, y0, y1 = box
    fr0, fr1 = frame(t0), frame(t1)
    cs = [fr0[0], fr1[0]]
    gs = [fr0[1], fr1[1]]
    # c = cos a decreases and g = sin a increases in t, so the extremes are at the ends
    c_lo, c_hi, g_lo, g_hi = min(cs), max(cs), min(gs), max(gs)
    wlo, whi = w_range(t0, t1, M)
    # full inner square (Lemma 7 with x-uncertainty)
    tm = (t0 + t1) / 2
    n = frame(tm)
    mf = M.SQ2UP * (t1 - t0) / 2 + (x1 - x0) / 2 + (y1 - y0) / 2
    if mf >= M.HALF:
        return []
    hs = M.HALF - mf
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2

    def inside(px, py):
        u = (px - xm) * n[0] + (py - ym) * n[1]
        v = -(px - xm) * n[1] + (py - ym) * n[0]
        return abs(u) < hs - M.TOL and abs(v) < hs - M.TOL

    Xs = [(k * M.S, "L", k) for k in range(1, 5)] + [(k * M.S + M.DD, "R", k) for k in range(0, 4)]
    Ys = [(l * M.S, l - 1) for l in range(1, 5)] + [(l * M.S + M.DD, l) for l in range(0, 4)]
    Ys = [Y for Y, row in Ys if row != r]
    ylos_std = [M.cv(m) for m in (1, 2, 3, 4)]                  # upper ends of B-intervals
    xhis_std = [M.cv(m) + M.G for m in (0, 1, 2, 3)]            # lower ends of B-intervals
    cuts = []
    for sx in (1, -1):
        for sy in (1, -1):
            same = (sx == sy)
            # primed first-quadrant normal (c', g') ranges
            cp_lo, cp_hi = (c_lo, c_hi) if same else (g_lo, g_hi)
            gp_lo, gp_hi = (g_lo, g_hi) if same else (c_lo, c_hi)
            if not (cp_lo > M.TOL and gp_lo > M.TOL):
                continue
            gmc_lo, gmc_hi = gp_lo - cp_hi, gp_hi - cp_lo
            xp_lo, xp_hi = (x0, x1) if sx == 1 else (-x1, -x0)
            yp_lo, yp_hi = (y0, y1) if sy == 1 else (-y1, -y0)
            xmp, ymp = sx * xm, sy * ym
            ylos = [v for v in ylos_std] if sy == 1 else [-(M.cv(m) + M.G) for m in (0, 1, 2, 3)]
            xhis = [v for v in xhis_std] if sx == 1 else [-M.cv(m) for m in (1, 2, 3, 4)]
            for Xt in Xs:
                X = Xt[0]
                Xp = sx * X
                # (H1) Xp in the closed x'-range of e_- and inside the open x'-projection, for all members
                if not (xp_hi - wlo / 2 < Xp - M.TOL and Xp + M.TOL <= xp_lo + gmc_lo / 2):
                    continue
                # (H3) a point (Xp, y*') with y*' > ylo' inside every member: y*' = ymp
                if not inside(X, sy * ymp):
                    continue
                cand_ylo = [v for v in ylos if v < ymp - M.TOL]
                if not cand_ylo:
                    continue
                ylo = max(cand_ylo)
                for Y, _row in [(Y, 0) for Y in Ys]:
                    Yp = sy * Y
                    # (H2) Yp in the closed y'-range of e_+ and inside the open y'-projection
                    if not (yp_hi + gmc_hi / 2 + M.TOL <= Yp and Yp < yp_lo + wlo / 2 - M.TOL):
                        continue
                    # (H4) a point (x*', Yp) with x*' < xhi' inside every member: x*' = xmp
                    if not inside(sx * xmp, Y):
                        continue
                    cand_xhi = [v for v in xhis if v > xmp + M.TOL]
                    if not cand_xhi:
                        continue
                    xhi = min(cand_xhi)
                    if (xhi - Xp) ** 2 + (Yp - ylo) ** 2 < 1 - M.TOL:
                        cuts.append(Xt)
    return sorted(set(cuts))


def pair_kill(d1, d2, r, jb, M, small_test=None):
    if d1["fmin"] + d2["fmin"] > M.DB + M.TOL:
        return "P1"
    K1, K2 = d1.get("K0"), d2.get("K0")
    if K1 is None or K2 is None:
        return None
    X1, X2 = d1["X"], d2["X"]
    # PM: measure of G_1 u G_2 must be <= D
    dmin = max(M.ZERO, X1[0] - X2[1], X2[0] - X1[1])
    w1, w2 = d1["wmax"], d2["wmax"]
    ovl = max(M.ZERO, min(w1, w2, (w1 + w2) / 2 - dmin))
    if d1["Glen"] + d2["Glen"] - ovl > M.DB + M.TOL:
        return "PM"
    # P4: JB rows (chord lengths are x-translation invariant)
    if jb:
        for l in range(4):
            bud = M.G + (1 if l == r else 0)
            if sup_chord_sum([K1, K2], 0, M.C[l][0], M.C[l][1]) > bud + M.TOL:
                return "P4"
    # P2: interiors of K1 + x1 and K2 + x2 meet for every x1 in X1, x2 in X2
    H = hull([(q[0] - p[0], q[1] - p[1]) for q in K1 for p in K2])     # K1 - K2
    ys = [p[1] for p in H]
    if min(ys) < 0 < max(ys):
        c = closed_chord(H, 0, M.ZERO)
        # K1 + x1 meets int(K2 + x2)  iff  x2 - x1 in int(K1 - K2) ... with delta = x2 - x1:
        # int(K1 + x1) cap int(K2 + x2) != 0  iff  (x2 - x1, 0) in int(K1 - K2)
        dl, dh = X2[0] - X1[1], X2[1] - X1[0]
        if c and c[0] + M.TOL < dl and dh < c[1] - M.TOL:
            return "P2"
    # P3: capacity of the x-certain forbidden sets
    if capacity(d1["phi"] + d2["phi"], M, d1["cuts"] + d2["cuts"]) < 3:
        return "P3"
    if small_test is not None:
        return small_test(d1, d2, r, jb, M)
    return None


_CACHE = {True: {}, False: {}}


def single(box, r, M):
    c = _CACHE[M.exact]
    key = (box, r)
    d = c.get(key)
    if d is None:
        if len(c) > 300000:
            c.clear()
        d = single_data(box, r, M)
        c[key] = d
    return d


def node_kill(b1, b2, r, jb, M):
    d1 = single(b1, r, M)
    if d1["kill"]:
        return "1" + d1["kill"]
    d2 = single(b2, r, M)
    if d2["kill"]:
        return "2" + d2["kill"]
    return pair_kill(d1, d2, r, jb, M)


ROOT1 = (1, 0, 0, 0, 0, 0, 0)
ROOT2 = (2, 0, 0, 0, 0, 0, 0)
set_roots()
