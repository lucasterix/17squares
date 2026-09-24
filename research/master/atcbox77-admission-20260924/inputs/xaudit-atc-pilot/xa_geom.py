"""xa_geom.py -- auditor's own exact geometry library (xaudit-atc-pilot, Team A run 20260924-13).

Written from the lemmas (LEMMA_ATC.md, C14X.md at 708739c, the producer's PROOF.txt statements), NOT imported
from and not copied from the producer's code.  Python standard library, fractions.Fraction only.  No floats in
any decision made here.

Contents
  constants V, s, d, gamma, iota, sigma0
  w14_components(H)        -> exact x- and y-components of [0,V] minus X4 (resp. Y4), W14 bounds recomputed
  band_lines(H, R)         -> the 41-per-band-and-axis rational lines with the Fix anchors of H and slot
                              bounds (E_i, S_i) derived from my own stacking argument
  octagon(mlo, mhi, sign)  -> exact polygon of kappa R_th0 Q cap kappa R_th1 Q (clipping), CCW vertex list
  chord_poly(P, ax, u)     -> open chord (lo, hi) of int P on the line at frame offset u (edge intersection)
  chord_hp(N, r, ax, u)    -> the same from the half-plane envelopes (second construction, cross-check)
  actual_square(m, sign)   -> exact half-planes of R_theta Q (theta = sign * t), for actual-chord tests
  atc_line_ok(slots, a, b) -> True iff some split i has E_i <= a and S_i >= b (necessary condition of ATC(a))
  sat_disjoint(z0,sq0,z1,sq1) -> exact separating-axis test for two unit squares (disjoint interiors)
"""
from fractions import Fraction as Fr

V = Fr(11689, 2500)
s = Fr(3937, 4000)
d = V - 4 * s                 # 3693/5000
gam = V - 4                   # 1689/2500
iota = (1 - s) / 2            # 63/8000
sig0 = 1 - d / 64
HALF = Fr(1, 2)


def cs(m):
    m = Fr(m)
    return (1 - m * m) / (1 + m * m), 2 * m / (1 + m * m)


# ---------------------------------------------------------------- W14 bounds and X4 components (C14X section 1-2)
def w14_bounds(H):
    """P[(k,l)] = (P-, P+) for the x core corner p of token (k,l); Q[(k,l)] = (Q-, Q+) for q."""
    occ = [(k, l) for k in range(4) for l in range(4) if (k, l) not in H]
    lo = {k: max(k * s, iota) for k in range(4)}
    hi = {k: min(k * s + d, V - s - iota) for k in range(4)}
    P, Q = {}, {}
    for l in range(4):                      # row l: chain along k
        ks = [k for k in range(4) if (k, l) in occ]
        for j, k in enumerate(ks):
            pm = max(lo[ks[i]] + (j - i) * sig0 for i in range(j + 1))
            pp = min(hi[ks[i]] - (i - j) * sig0 for i in range(j, len(ks)))
            P[(k, l)] = (pm, pp)
    for k in range(4):                      # column k: chain along l
        ls = [l for l in range(4) if (k, l) in occ]
        for j, l in enumerate(ls):
            qm = max(lo[ls[i]] + (j - i) * sig0 for i in range(j + 1))
            qp = min(hi[ls[i]] - (i - j) * sig0 for i in range(j, len(ls)))
            Q[(k, l)] = (qm, qp)
    return occ, P, Q


def _components(intervals):
    """intervals: list of open intervals (lo, hi) (guaranteed coverage of one token).  Returns the closed
    components of [0,V] minus {x : at least 4 of the open intervals contain x}."""
    pts = sorted(set([Fr(0), V] + [a for (a, b) in intervals] + [b for (a, b) in intervals]))
    pts = [p for p in pts if 0 <= p <= V]

    def cnt(x):
        return sum(1 for (a, b) in intervals if a < x < b)
    # X4 is open; x in X4 iff cnt(x) >= 4.  Decide membership at every breakpoint and every open gap midpoint.
    pieces = []   # (lo, hi, in_X4) along [0, V]
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        pieces.append((a, a, cnt(a) >= 4))
        pieces.append((a, b, cnt((a + b) / 2) >= 4))
    pieces.append((V, V, cnt(V) >= 4))
    comps = []
    cur = None
    for (a, b, inx) in pieces:
        if not inx:
            if cur is None:
                cur = [a, b]
            else:
                cur[1] = b
        else:
            if cur is not None:
                comps.append(tuple(cur))
                cur = None
    if cur is not None:
        comps.append(tuple(cur))
    return comps


def w14_components(H):
    occ, P, Q = w14_bounds(H)
    xi = [(P[c][1], P[c][0] + s) for c in occ if P[c][1] < P[c][0] + s]
    yi = [(Q[c][1], Q[c][0] + s) for c in occ if Q[c][1] < Q[c][0] + s]
    return _components(xi), _components(yi)


def live(comp):
    """|J| >= sqrt2 - gamma, exactly."""
    L = comp[1] - comp[0]
    return (L + gam) ** 2 >= 2


# ---------------------------------------------------------------- band lines with Fix anchors (ATC(a))
def slots_for(anchors):
    """anchors sorted, pairwise disjoint closed intervals [g,h] of length < 1.  Returns [(E_i, S_i)], i=0..n:
    E_i = least possible top of the i lowest anchored unit intervals stacked above 0,
    S_i = greatest possible bottom of the n-i highest ones stacked below V (my own recursion)."""
    n = len(anchors)
    E = [Fr(0)]
    for (g, h) in anchors:
        top = max(E[-1] + 1, h)
        if top - 1 > g:
            top = None       # cannot happen for the Fix anchors used here (checked by caller)
        E.append(top)
    S = [None] * (n + 1)
    S[n] = V
    for r in range(n - 1, -1, -1):
        g, h = anchors[r]
        S[r] = min(S[r + 1] - 1, g)
    return list(zip(E, S))


def band_lines(H, R=40):
    """[(ax, t, slots)] in the order ax in (v,h), band k in 0..3, then r = 1..R-1, then the two near-end lines.
    Vertical band-k lines carry the Fix tokens (k,l) not in H, anchors [ls+d,(l+1)s]; horizontal band-k lines the
    tokens (a,k) not in H, anchors [as+d,(a+1)s]."""
    out = []
    for ax in ('v', 'h'):
        for k in range(4):
            lo, hi = k * s + d, (k + 1) * s
            if ax == 'v':
                idx = sorted(l for l in range(4) if (k, l) not in H)
            else:
                idx = sorted(a for a in range(4) if (a, k) not in H)
            anchors = [(j * s + d, (j + 1) * s) for j in idx]
            sl = slots_for(anchors)
            assert all(e is not None for (e, _) in sl)
            # every anchored interval must also fit: E_i - 1 <= g_i (checked) and S_i + 1 >= h_{i+1}
            for i, (g, h) in enumerate(anchors):
                assert sl[i + 1][0] - 1 <= g
                assert sl[i][1] + 1 >= h
            ts = [lo + (hi - lo) * Fr(r, R) for r in range(1, R)]
            ts += [lo + (hi - lo) / 10 ** 6, hi - (hi - lo) / 10 ** 6]
            for t in ts:
                assert lo < t < hi
                out.append((ax, t, tuple(sl)))
    return out


def atc_line_ok(slots, a, b):
    """Necessary condition of ATC(a) for one T chord with lower end <= a and upper end >= b."""
    return any(E <= a and S_ >= b for (E, S_) in slots)


# ---------------------------------------------------------------- octagon (Lemma OCT) and polygons
def square_normals(c, a, sign):
    """outward unit edge normals n(theta + j pi/2), theta = sign * t, cos t = c, sin t = a."""
    sa = sign * a
    return [(c, sa), (-sa, c), (-c, -sa), (sa, -c)]


def clip(poly, n, r):
    """Sutherland-Hodgman clip of a CCW polygon by n.p <= r (exact)."""
    out = []
    L = len(poly)
    for i in range(L):
        P, Qp = poly[i], poly[(i + 1) % L]
        fp = n[0] * P[0] + n[1] * P[1] - r
        fq = n[0] * Qp[0] + n[1] * Qp[1] - r
        if fp <= 0:
            out.append(P)
        if (fp < 0 < fq) or (fq < 0 < fp):
            lam = fp / (fp - fq)
            out.append((P[0] + lam * (Qp[0] - P[0]), P[1] + lam * (Qp[1] - P[1])))
    # remove consecutive duplicates
    res = []
    for p in out:
        if not res or res[-1] != p:
            res.append(p)
    if len(res) > 1 and res[0] == res[-1]:
        res.pop()
    return res


def octagon(mlo, mhi, sign):
    """returns dict with kappa, the 8 defining normals, the CCW vertex list of K and its edge normals/supports."""
    c0, a0 = cs(mlo)
    c1, a1 = cs(mhi)
    cosD = c0 * c1 + a0 * a1
    assert cosD > 0
    kappa = (1 + cosD) / 2
    N = square_normals(c0, a0, sign) + square_normals(c1, a1, sign)
    r = kappa / 2
    poly = [(Fr(-2), Fr(-2)), (Fr(2), Fr(-2)), (Fr(2), Fr(2)), (Fr(-2), Fr(2))]
    for n in N:
        poly = clip(poly, n, r)
    edges = []
    for i in range(len(poly)):
        P, Qp = poly[i], poly[(i + 1) % len(poly)]
        nrm = (Qp[1] - P[1], -(Qp[0] - P[0]))            # outward for CCW
        hK = max(nrm[0] * v[0] + nrm[1] * v[1] for v in poly)
        edges.append((nrm, hK))
    return {'kappa': kappa, 'N': N, 'r': r, 'poly': poly, 'edges': edges, 'cosD': cosD}


def chord_poly(poly, ax, u):
    """open chord of int(poly) on the line {x = u} (ax 'v', chord in y) or {y = u} (ax 'h', chord in x),
    poly centred at 0.  Returns (lo, hi) or None if the line misses the interior."""
    if ax == 'v':
        P = poly
    else:
        P = [(y, x) for (x, y) in poly]
    xs = [p[0] for p in P]
    if not (min(xs) < u < max(xs)):
        return None
    ys = []
    L = len(P)
    for i in range(L):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % L]
        if x1 == x2:
            if x1 == u:
                ys += [y1, y2]
            continue
        if min(x1, x2) <= u <= max(x1, x2):
            lam = (u - x1) / (x2 - x1)
            ys.append(y1 + lam * (y2 - y1))
    return (min(ys), max(ys))


def chord_hp(N, r, ax, u):
    """same chord from the half-planes n.p <= r (lower/upper envelopes); None if empty."""
    lows, highs = [], []
    for (nx, ny) in N:
        if ax == 'v':
            p, q = ny, nx          # q*u + p*y <= r
        else:
            p, q = nx, ny          # p*x + q*u <= r
        assert p != 0
        val = (r - q * u) / p
        if p > 0:
            highs.append(val)
        else:
            lows.append(val)
    lo, hi = max(lows), min(highs)
    return (lo, hi) if lo < hi else None


# ---------------------------------------------------------------- actual unit squares
def actual_square(m, sign):
    c, a = cs(m)
    return {'c': c, 'a': a, 'N': square_normals(c, a, sign), 'r': HALF, 'sign': sign,
            'w': c + a}


def sq_halfwidth(sq, n):
    """support half-width of the unit square in direction n (n a unit normal of either square)."""
    c, sa = sq['c'], sq['sign'] * sq['a']
    u = (c, sa)
    v = (-sa, c)
    return (abs(n[0] * u[0] + n[1] * u[1]) + abs(n[0] * v[0] + n[1] * v[1])) / 2


def sat_disjoint(z0, sq0, z1, sq1):
    """True iff the closed unit squares have disjoint interiors (exact SAT over the 4 candidate normals)."""
    D = (z1[0] - z0[0], z1[1] - z0[1])
    for sq_own in (sq0, sq1):
        for n in sq_own['N'][:2]:
            if abs(n[0] * D[0] + n[1] * D[1]) >= sq_halfwidth(sq0, n) + sq_halfwidth(sq1, n):
                return True
    return False


def f_of_w(w):
    return w - gam * (w * w - 1)
