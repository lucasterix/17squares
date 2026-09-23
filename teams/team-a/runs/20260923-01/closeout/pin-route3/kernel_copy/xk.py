"""Independent exact kernel of the auditor xaudit-core-plus-x (Team A run 20260923-01).

Written from the mathematics in core-plus-x/CORE_PLUS.md and TOKEN_STRUCTURE.tex, NOT imported from the producer's
code.  Only the box-tree CONVENTION (root boxes, dyadic indices, the split rule) must coincide with the producer's
bb2.py, because the certificate traces are expressed in it; that convention is re-implemented here from its
description, and a mismatch would make the replay fail, never pass wrongly.

Every decision uses fractions.Fraction (exact).  Never run with python -O (asserts are part of the checks).

Conventions: squares are closed; chords are OPEN interior chords; bands C_k = (ks+d,(k+1)s) and windows
B_i = (i+gamma, i+1) are open.  A square is (cx, cy, c, g, h): centre, first-quadrant unit normal n=(c,g) with
c,g >= 0, half side h; its points p satisfy |n.(p-z)| <= h and |n_perp.(p-z)| <= h, n_perp = (-g, c).

Kill tests (each: every (Q1,Q2) of the box pair violates some atom of R_cert, derivations in the audit report):
  A1  SC via f_min:  f(w_max) + (sqrt2 - gamma)_lower >= D  (single) / f1min + f2min > D (pair)
  A2  containment (K0 y-extent, empty admissible x-range)
  A3  (C4) covering of the admissible x-range by forbidden translation intervals
  A6/A7 (AN) outer square misses every B_i x C_r / every C_k x B_m
  A4  Corollary A1 family (Theorem A), r in {1,2}
  A5  capacity of the x-certain forbidden set with corner cuts < 3
  PM  measure bound, P4 JB row budgets, P2 disjointness (SAT translation interval), P3 joint capacity.
"""
from fractions import Fraction as Fr

V = Fr(11689, 2500)
G = V - 4
S = Fr(3937, 4000)
D_ = V - 4 * S            # d
DB = S + D_               # D
C = [(k * S + D_, (k + 1) * S) for k in range(4)]
B = [(i + G, Fr(i + 1)) for i in range(4)]
# rational enclosures of sqrt2 (tighter than the producer's; exact checks below)
R2HI = Fr(1414213563, 10 ** 9)
R2LO = Fr(1414213562, 10 ** 9)
assert R2LO * R2LO < 2 < R2HI * R2HI
assert (G + D_) ** 2 < 2
HALF = Fr(1, 2)

# ------------------------------------------------------------------ box convention (must match the certificates)
RT = {}
WT = (Fr(2), Fr(1, 2), Fr(1))


def roots(t1=(Fr(0), Fr(1)), t2=(Fr(0), Fr(1))):
    RT[1] = ((Fr(t1[0]), Fr(t1[1])), (HALF, V / 2), (HALF, V - HALF))
    RT[2] = ((Fr(t2[0]), Fr(t2[1])), (HALF, V - HALF), (HALF, V - HALF))


roots()


def box_ranges(bx):
    """bx = (root, kt, it, kx, ix, ky, iy) -> ((t0,t1),(x0,x1),(y0,y1)) exact."""
    out = []
    for a in range(3):
        lo, hi = RT[bx[0]][a]
        k, i = bx[1 + 2 * a], bx[2 + 2 * a]
        w = (hi - lo) / (2 ** k)
        out.append((lo + i * w, lo + (i + 1) * w))
    return out


def weighted_width(bx, a):
    lo, hi = RT[bx[0]][a]
    return WT[a] * (hi - lo) / (2 ** bx[1 + 2 * a])


def bsize(bx):
    return max(weighted_width(bx, a) for a in range(3))


def bsplit(bx):
    ws = [weighted_width(bx, a) for a in range(3)]
    m = max(ws)
    a = min(j for j in range(3) if ws[j] == m)       # ties -> smallest axis index
    k, i = bx[1 + 2 * a], bx[2 + 2 * a]
    lo = list(bx)
    hi = list(bx)
    lo[1 + 2 * a], lo[2 + 2 * a] = k + 1, 2 * i
    hi[1 + 2 * a], hi[2 + 2 * a] = k + 1, 2 * i + 1
    return [tuple(lo), tuple(hi)]


# ------------------------------------------------------------------ elementary geometry
def normal(t):
    q = 1 + t * t
    return ((1 - t * t) / q, 2 * t / q)


def w_of(t):
    return (1 + 2 * t - t * t) / (1 + t * t)


def f_of_w(w):
    return w - G * (w * w - 1)


def yext(K):
    cx, cy, c, g, h = K
    e = h * (c + g)
    return cy - e, cy + e


def xext(K):
    cx, cy, c, g, h = K
    e = h * (c + g)
    return cx - e, cx + e


def hchord(K, y):
    """closed horizontal chord [xl, xr] of K at height y, or None (analytic, from the two slab inequalities)."""
    cx, cy, c, g, h = K
    Y = y - cy
    lo = None
    hi = None
    # slab 1: -h <= c X + g Y <= h
    if c > 0:
        a, b = (-h - g * Y) / c, (h - g * Y) / c
        lo, hi = a, b
    elif abs(g * Y) > h:
        return None
    # slab 2: -h <= -g X + c Y <= h  <=>  (cY - h)/g <= X <= (cY + h)/g
    if g > 0:
        a, b = (c * Y - h) / g, (c * Y + h) / g
        lo = a if lo is None or a > lo else lo
        hi = b if hi is None or b < hi else hi
    elif abs(c * Y) > h:
        return None
    if lo > hi:
        return None
    return (cx + lo, cx + hi)


def vchord(K, x):
    cx, cy, c, g, h = K
    X = x - cx
    lo = None
    hi = None
    if g > 0:
        lo, hi = (-h - c * X) / g, (h - c * X) / g
    elif abs(c * X) > h:
        return None
    if c > 0:
        a, b = (g * X - h) / c, (g * X + h) / c
        lo = a if lo is None or a > lo else lo
        hi = b if hi is None or b < hi else hi
    elif abs(g * X) > h:
        return None
    if lo > hi:
        return None
    return (cy + lo, cy + hi)


def vert_heights(K):
    cx, cy, c, g, h = K
    return [cy + h * (g + c), cy + h * (g - c), cy + h * (c - g), cy - h * (g + c)]


def hshadow(K, band):
    """open x-projection of int K cap {y in open band}; None if empty."""
    lo, hi = band
    y0, y1 = yext(K)
    if not (y0 < hi and y1 > lo):
        return None
    a, b = max(lo, y0), min(hi, y1)
    cand = [a, b] + [v for v in vert_heights(K) if a < v < b]
    ls, rs = [], []
    for y in cand:
        ch = hchord(K, y)
        if ch is not None:
            ls.append(ch[0])
            rs.append(ch[1])
    return (min(ls), max(rs))


def inside_open(K, px, py):
    cx, cy, c, g, h = K
    u = c * (px - cx) + g * (py - cy)
    v = -g * (px - cx) + c * (py - cy)
    return -h < u < h and -h < v < h


def verts(K):
    cx, cy, c, g, h = K
    return [(cx + h * (a * c - b * g), cy + h * (a * g + b * c)) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def interiors_meet_rect(K, xi, yi):
    """int K meets the open rectangle xi x yi?  SAT on the axes n, n_perp, e_x, e_y (all edge normals)."""
    cx, cy, c, g, h = K
    P = verts(K)
    R = [(xi[0], yi[0]), (xi[1], yi[0]), (xi[1], yi[1]), (xi[0], yi[1])]
    for ax in ((c, g), (-g, c), (Fr(1), Fr(0)), (Fr(0), Fr(1))):
        pa = [p[0] * ax[0] + p[1] * ax[1] for p in P]
        pb = [q[0] * ax[0] + q[1] * ax[1] for q in R]
        if min(pb) >= max(pa) or min(pa) >= max(pb):
            return False
    return True


def sup_sum_hchords(Ks, lo, hi):
    """sup over y in the OPEN interval (lo, hi) of the sum of open horizontal chord lengths of the squares Ks."""
    bps = {lo, hi}
    for K in Ks:
        for v in vert_heights(K):
            if lo < v < hi:
                bps.add(v)
    bps = sorted(bps)
    best = Fr(0)
    for a, b in zip(bps, bps[1:]):
        mid = (a + b) / 2
        sa = sb = Fr(0)
        for K in Ks:
            y0, y1 = yext(K)
            if y0 < mid < y1:
                ca, cb = hchord(K, a), hchord(K, b)
                sa += ca[1] - ca[0]
                sb += cb[1] - cb[0]
        best = max(best, sa, sb)
    return best


def translation_interval(K1, K2):
    """Open interval (lo, hi) of delta such that int K1 meets int (K2 + (delta, 0)); None if empty.
    SAT over the four edge normals of both squares (squares centred at x = 0)."""
    axes = [(K1[2], K1[3]), (-K1[3], K1[2]), (K2[2], K2[3]), (-K2[3], K2[2])]
    P1, P2 = verts(K1), verts(K2)
    lo, hi = None, None
    for ux, uy in axes:
        p1 = [p[0] * ux + p[1] * uy for p in P1]
        p2 = [p[0] * ux + p[1] * uy for p in P2]
        a1, b1, a2, b2 = min(p1), max(p1), min(p2), max(p2)
        # overlap of open projections: a2 + delta ux < b1 and a1 < b2 + delta ux
        if ux == 0:
            if not (a2 < b1 and a1 < b2):
                return None
            continue
        e1, e2 = (a1 - b2) / ux, (b1 - a2) / ux
        l_, h_ = (e1, e2) if ux > 0 else (e2, e1)
        lo = l_ if lo is None or l_ > lo else lo
        hi = h_ if hi is None or h_ < hi else hi
    if lo is None:
        return (None, None)
    return (lo, hi) if lo < hi else None


# ------------------------------------------------------------------ capacity with cuts (exact optimum)
def free_components(forb):
    """closed components [u, v] (u < v) of [0, V] minus the union of the open intervals forb."""
    iv = sorted((a, b) for a, b in forb if a < b)
    comps = []
    cur = Fr(0)
    for a, b in iv:
        if a > cur:
            comps.append((cur, min(a, V)))
        if b > cur:
            cur = b
        if cur >= V:
            break
    if cur < V:
        comps.append((cur, V))
    return [(u, v) for u, v in comps if u < v]


def capacity(forb, cuts):
    """max number of pairwise disjoint open s-intervals (p, p+s) inside [0, V] avoiding every open interval of forb
    and every cut: ('L', X) forbids p < X <= p+s; ('R', X) forbids p <= X < p+s.  Exact."""
    tot = 0
    for u, v in free_components(forb):
        xs = sorted({X for _, X in cuts if u < X < v})
        pts = [u] + xs + [v]
        Lset = {X for t, X in cuts if t == 'L'}
        Rset = {X for t, X in cuts if t == 'R'}
        for a, b in zip(pts, pts[1:]):
            ln = b - a
            strict = (a in Rset) or (b in Lset)
            if ln <= 0:
                continue
            q = ln / S
            n = q.numerator // q.denominator
            if strict and q.denominator == 1:
                n -= 1
            tot += n
    return tot


# ------------------------------------------------------------------ per-box single data
def wmax_wmin(t0, t1):
    wa, wb = w_of(t0), w_of(t1)
    lo = min(wa, wb)
    # w is increasing on [0, sqrt2-1] and decreasing after; sqrt2-1 in [t0,t1] iff (t0+1)^2 <= 2 <= (t1+1)^2
    if (t0 + 1) ** 2 <= 2 <= (t1 + 1) ** 2:
        hi = R2HI
    else:
        hi = max(wa, wb)
    return lo, hi


XS = [('L', k * S) for k in range(1, 5)] + [('R', k * S + D_) for k in range(0, 4)]


def pinned_Ys(r):
    out = []
    for l in range(1, 5):
        if l - 1 != r:
            out.append(l * S)
    for l in range(0, 4):
        if l != r:
            out.append(l * S + D_)
    return out


def cuts_for_box(t0, t1, x0, x1, y0, y1, r):
    """Corollary 6* cuts valid for EVERY square of the box, from Lemma 6* with robust hypotheses:
    (H1'),(H2') from exact ranges of centre and normal; (H3'),(H4') from the chords of the full inner square
    (Lemma 7, which lies inside every member); any admissible (ylo', xhi') pair is tried."""
    n0, n1 = normal(t0), normal(t1)
    c_rng = (n1[0], n0[0])           # c decreasing in t
    g_rng = (n0[1], n1[1])           # g increasing in t
    wlo, _ = wmax_wmin(t0, t1)
    tm = (t0 + t1) / 2
    nm = normal(tm)
    mf = R2HI * (t1 - t0) / 2 + (x1 - x0) / 2 + (y1 - y0) / 2
    if mf >= HALF:
        return []
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    Kin = (xm, ym, nm[0], nm[1], HALF - mf)
    kin_x, kin_y = xext(Kin), yext(Kin)
    Ys = pinned_Ys(r)
    cuts = set()
    for sx in (1, -1):
        for sy in (1, -1):
            if sx == sy:
                cp, gp = c_rng, g_rng
                gmc_min = n0[1] - n0[0]          # g - c increasing in t: min at t0
            else:
                cp, gp = g_rng, c_rng
                gmc_min = n1[0] - n1[1]          # c - g decreasing in t: min at t1
            gmc_max = -(n1[0] - n1[1]) if sx == sy else -(n0[1] - n0[0])
            if not (cp[0] > 0 and gp[0] > 0):
                continue
            xpr = (x0, x1) if sx == 1 else (-x1, -x0)
            ypr = (y0, y1) if sy == 1 else (-y1, -y0)
            # candidate ylo' (vertical segment {X} x B_m) and xhi' (horizontal segment B_i x {Y})
            ylos = [Fr(m + 1) for m in range(4)] if sy == 1 else [-(m + G) for m in range(4)]
            xhis = [m + G for m in range(4)] if sx == 1 else [-Fr(m + 1) for m in range(4)]
            for typ, X in XS:
                Xp = sx * X
                # (H1') for all members: x'_c - w/2 < X' <= x'_c + (g'-c')/2
                if not (xpr[1] - wlo / 2 < Xp and Xp <= xpr[0] + gmc_min / 2):
                    continue
                # the line x = X must cross int Kin (strictly inside its x-extent): then the relative interior
                # of Kin's chord lies in int Kin, hence in int Q for every member
                if not (kin_x[0] < X < kin_x[1]):
                    continue
                vc = vchord(Kin, X)
                if vc is None or not (vc[0] < vc[1]):
                    continue
                # open chord of every member at x = X contains (vc[0], vc[1]); primed upper end lower bound:
                up = vc[1] if sy == 1 else -vc[0]
                okylo = [yl for yl in ylos if yl < up]
                if not okylo:
                    continue
                for Y in Ys:
                    Yp = sy * Y
                    # (H2') for all members: y'_c + (g'-c')/2 <= Y' < y'_c + w/2
                    if not (ypr[1] + gmc_max / 2 <= Yp and Yp < ypr[0] + wlo / 2):
                        continue
                    if not (kin_y[0] < Y < kin_y[1]):
                        continue
                    hc = hchord(Kin, Y)
                    if hc is None or not (hc[0] < hc[1]):
                        continue
                    left = hc[0] if sx == 1 else -hc[1]
                    okxhi = [xh for xh in xhis if xh > left]
                    if not okxhi:
                        continue
                    if any((xh - Xp) ** 2 + (Yp - yl) ** 2 < 1 for xh in okxhi for yl in okylo):
                        cuts.add((typ, X))
    return sorted(cuts)


class Single:
    __slots__ = ("kill", "fmin", "wmax", "K0", "X", "Glen", "phi", "cuts")


def single(bx, r):
    (t0, t1), (x0, x1), (y0, y1) = box_ranges(bx)
    d = Single()
    d.kill = None
    d.K0 = None
    wlo, whi = wmax_wmin(t0, t1)
    d.wmax = whi
    d.fmin = f_of_w(whi)                          # f decreasing in w on [1, sqrt2 + tiny]
    if d.fmin + (R2LO - G) >= DB:                 # A1: f1 + f2 > D for every member
        d.kill = "A1"
        return d
    tm = (t0 + t1) / 2
    nm = normal(tm)
    m0 = R2HI * (t1 - t0) / 2 + (y1 - y0) / 2
    if m0 >= HALF:
        return d
    ym = (y0 + y1) / 2
    K0 = (Fr(0), ym, nm[0], nm[1], HALF - m0)
    d.K0 = K0
    ky0, ky1 = yext(K0)
    if ky0 < 0 or ky1 > V:
        d.kill = "A2"
        return d
    kx0, kx1 = xext(K0)
    xa, xb = max(x0, -kx0), min(x1, V - kx1)
    if xa > xb:
        d.kill = "A2"
        return d
    d.X = (xa, xb)
    # A3: (C4) -- int(K0 + x) meets B_i x C_l iff x in (B_i^- - sh^+, B_i^+ - sh^-)
    fb = []
    for l in range(4):
        if l == r:
            continue
        sh = hshadow(K0, C[l])
        if sh is None:
            continue
        for i in range(4):
            fb.append((B[i][0] - sh[1], B[i][1] - sh[0]))
    if covers(fb, xa, xb):
        d.kill = "A3"
        return d
    # A6/A7: outer square (every member lies inside it)
    mo = R2HI * (t1 - t0) / 2 + (x1 - x0) / 2 + (y1 - y0) / 2
    Kout = ((x0 + x1) / 2, ym, nm[0], nm[1], HALF + mo)
    if not any(interiors_meet_rect(Kout, B[i], C[r]) for i in range(4)):
        d.kill = "A6"
        return d
    if not any(interiors_meet_rect(Kout, C[k], B[m]) for k in range(4) for m in range(4)):
        d.kill = "A7"
        return d
    # A4: Corollary A1 family
    if r in (1, 2):
        rho = max(abs(x0 - V / 2), abs(x1 - V / 2), abs(y0 - V / 2), abs(y1 - V / 2))
        if rho < (1 - D_) / 2:
            n0, n1 = normal(t0), normal(t1)
            cg = max(abs(n0[0] - n0[1]), abs(n1[0] - n1[1]))
            if cg <= D_ - 2 * rho:
                d.kill = "A4"
                return d
    # x-certain forbidden set for the row-r cores
    phi = []
    gsh = hshadow(K0, C[r])
    d.Glen = (gsh[1] - gsh[0]) if gsh else Fr(0)
    if gsh and gsh[0] + xb < gsh[1] + xa:
        phi.append((gsh[0] + xb, gsh[1] + xa))
    for m in range(4):
        fsh = hshadow(K0, B[m])
        if fsh is None:
            continue
        a, b = fsh[0] + xb, fsh[1] + xa
        if not a < b:
            continue
        for k in range(4):
            lo, hi = max(a, C[k][0]), min(b, C[k][1])
            if lo < hi:
                phi.append((lo, hi))
    d.phi = phi
    d.cuts = cuts_for_box(t0, t1, x0, x1, y0, y1, r)
    if capacity(phi, d.cuts) < 3:
        d.kill = "A5"
        return d
    return d


def covers(opens, a, b):
    """closed [a, b] contained in the union of the open intervals?"""
    iv = sorted(o for o in opens if o[0] < o[1])
    reach = None      # we need a point strictly covered at a, then chain
    cur = a
    while True:
        nxt = None
        for lo, hi in iv:
            if lo < cur < hi and (nxt is None or hi > nxt):
                nxt = hi
        if nxt is None:
            return False
        if nxt > b:
            return True
        cur = nxt


def pair(d1, d2, r, jb):
    if d1.fmin + d2.fmin > DB:
        return "P1"
    if d1.K0 is None or d2.K0 is None:
        return None
    (a1, b1), (a2, b2) = d1.X, d2.X
    dmin = max(Fr(0), a1 - b2, a2 - b1)
    w1, w2 = d1.wmax, d2.wmax
    ovl = max(Fr(0), min(w1, w2, (w1 + w2) / 2 - dmin))
    if d1.Glen + d2.Glen - ovl > DB:
        return "PM"
    if jb:
        for l in range(4):
            bud = G + (1 if l == r else 0)
            if sup_sum_hchords([d1.K0, d2.K0], C[l][0], C[l][1]) > bud:
                return "P4"
    ti = translation_interval(d1.K0, d2.K0)
    if ti is not None:
        lo, hi = ti
        dl, dh = a2 - b1, b2 - a1
        if lo is not None and lo < dl and dh < hi:
            return "P2"
    if capacity(d1.phi + d2.phi, d1.cuts + d2.cuts) < 3:
        return "P3"
    return None


_SC = {}


def single_cached(bx, r):
    key = (bx, r)
    v = _SC.get(key)
    if v is None:
        if len(_SC) > 400000:
            _SC.clear()
        v = single(bx, r)
        _SC[key] = v
    return v


def kill(b1, b2, r, jb):
    d1 = single_cached(b1, r)
    if d1.kill:
        return "1" + d1.kill
    d2 = single_cached(b2, r)
    if d2.kill:
        return "2" + d2.kill
    return pair(d1, d2, r, jb)
