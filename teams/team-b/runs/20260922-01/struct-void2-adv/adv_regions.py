"""Exact region generators for the Corollary 8 features of VOID2.tex on a given exact packing
(own code of the adversary; definitions taken from VOID_BUDGET.tex and VOID2.tex, not from the
producer's code):
  - clean shrunken triangles Delta^-(X,e) (VOIDBUDGET section 1), tan tau = 1/64;
  - qualifying vertex-edge contacts (VOID2 Corollary 6): region Pi_+ u Pi_-;
  - Corollary 5 pockets Pi with free (a, b);
  - corner regions K' (kappa) and Tri(phi) cap {x,y > eps0} (kappa_s) at a corner point c of a frame.
"""
from fractions import Fraction as F
from adv_kernel import verts, tan_tilt, SC, inter_area, area, ccw, clip_hp, rect, cross

TAN_TAU = F(1, 64)
EPS0 = F(1, 64)
S0, C0 = F(3, 5), F(4, 5)
V0 = F(1, 4) * (F(24, 25) - F(128, 4097)) - F(1, 8)
VE = F(1, 4) * (F(24, 25) - F(128, 4097))
KAPPA = F(537289, 2867200)
KAPPA_S = F(537289, 2457600)
PI_C = F(583, 5000)


# ----------------------------------------------------------------------------- triangles
def rot_tau(d, sign):
    """direction d rotated by sign*tau, tan tau = 1/64 (scaled by sqrt(4097))"""
    if sign > 0:
        return (64 * d[0] - d[1], d[0] + 64 * d[1])
    return (64 * d[0] + d[1], -d[0] + 64 * d[1])


def line_meet(P, r, Q, s):
    den = r[0] * s[1] - r[1] * s[0]
    t = ((Q[0] - P[0]) * s[1] - (Q[1] - P[1]) * s[0]) / den
    return (P[0] + t * r[0], P[1] + t * r[1])


def corner_triangle(q, k):
    P = verts(q)
    A, B = P[k], P[(k + 1) % 4]
    for O in ((A[0], B[1]), (B[0], A[1])):
        if cross(A, B, O) < 0:          # right of A->B = outside the ccw square
            return A, B, O
    raise ValueError('axis-parallel edge')


def shrunk_triangle(q, k):
    A, B, O = corner_triangle(q, k)
    dA = (O[0] - A[0], O[1] - A[1])
    dB = (O[0] - B[0], O[1] - B[1])
    AB = (B[0] - A[0], B[1] - A[1])
    BA = (-AB[0], -AB[1])
    sA = 1 if dA[0] * AB[1] - dA[1] * AB[0] > 0 else -1
    sB = 1 if dB[0] * BA[1] - dB[1] * BA[0] > 0 else -1
    Om = line_meet(A, rot_tau(dA, sA), B, rot_tau(dB, sB))
    T = ccw([A, B, Om])
    return T, ccw([A, B, O])


def owner_ok(q):
    S, C = SC(q)
    return C < 1 and F(16, 4097) < (1 - C) ** 2          # cos t + 4 sin tau < 1


def clean_triangles(sq, L, tan_min=F(3, 4)):
    out = []
    for q in sq:
        if tan_tilt(q) < tan_min:
            continue
        assert owner_ok(q)
        for k in range(4):
            T, D = shrunk_triangle(q, k)
            if not all(0 <= p[0] <= L and 0 <= p[1] <= L for p in T):
                continue
            if inter_area(verts(q), T) != 0:
                raise AssertionError('owner meets its triangle')
            others = [o for o in sq if o is not q and inter_area(verts(o), T) > 0]
            if not all(tan_tilt(o) <= TAN_TAU for o in others):
                continue
            out.append(dict(kind='tri', name=f'T{q["i"]}.{k}{"u" if not others else ""}', polys=[T],
                            value=V0 if others else VE, touched=bool(others), owner=q['i']))
    return out


# ----------------------------------------------------------------------------- pockets (Cor. 5 / 6)
def contact_frames(sq, gmax):
    """all (Y, v-index, X, e-index) with v within gap g in [0, gmax] beyond edge e of X, foot in e,
    both edges of Y at v leaving the line of e away from X.  Returns frame data."""
    out = []
    for Y in sq:
        PY = verts(Y)
        for X in sq:
            if X is Y:
                continue
            PX = verts(X)
            for e in range(4):
                A, B = PX[e], PX[(e + 1) % 4]
                d = (B[0] - A[0], B[1] - A[1])
                if d[0] * d[0] + d[1] * d[1] != 1:
                    raise AssertionError('edge not unit')
                nout = (d[1], -d[0])
                for kv in range(4):
                    v = PY[kv]
                    w = (v[0] - A[0], v[1] - A[1])
                    g = w[0] * nout[0] + w[1] * nout[1]
                    t = w[0] * d[0] + w[1] * d[1]
                    if not (0 <= g <= gmax and 0 <= t <= 1):
                        continue
                    fs = [(PY[(kv + 1) % 4][0] - v[0], PY[(kv + 1) % 4][1] - v[1]),
                          (PY[(kv - 1) % 4][0] - v[0], PY[(kv - 1) % 4][1] - v[1])]
                    if not all(f[0] * nout[0] + f[1] * nout[1] > 0 for f in fs):
                        continue
                    fp = max(fs, key=lambda f: f[0] * d[0] + f[1] * d[1])
                    fm = min(fs, key=lambda f: f[0] * d[0] + f[1] * d[1])
                    cdel = fp[0] * d[0] + fp[1] * d[1]
                    sdel = fp[0] * nout[0] + fp[1] * nout[1]
                    if not (cdel > 0 and sdel > 0):
                        continue
                    q0 = (A[0] + t * d[0], A[1] + t * d[1])
                    out.append(dict(Y=Y['i'], kv=kv, X=X['i'], e=e, v=v, q0=q0, d=d, nout=nout, g=g, t=t,
                                    fp=fp, fm=fm, cdel=cdel, sdel=sdel))
    return out


def pocket(fr, side, a, b):
    """Corollary 5 pocket on side +1 (towards B, angle delta) or -1 (towards A, angle pi/2-delta).
    Returns (poly, |Pi|, |M|^2, g^2, ok) with ok = hypotheses of Cor. 5 (|M| < 1, g < 1, area cond.)"""
    q0, v, d = fr['q0'], fr['v'], fr['d']
    f = fr['fp'] if side == 1 else fr['fm']
    amax = (1 - fr['t']) if side == 1 else fr['t']
    assert 0 < a <= amax and 0 < b <= 1
    p1 = (q0[0] + side * a * d[0], q0[1] + side * a * d[1])
    p2 = (v[0] + b * f[0], v[1] + b * f[1])
    # the boundary of Pi must be q0 -> p1 -> p2 -> v -> q0 (edges on X, opening M, edge of Y, opening g):
    # check that this cyclic order is convex (all turns of one sign), then orient counter-clockwise
    quad = [q0, p1, p2, v]
    turns = [cross(quad[k], quad[(k + 1) % 4], quad[(k + 2) % 4]) for k in range(4)]
    conv = all(x >= 0 for x in turns) or all(x <= 0 for x in turns)
    quad = ccw(quad)
    ar = area(quad)
    m2 = (p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2
    g2 = fr['g'] ** 2
    ok = conv and m2 < 1 and g2 < 1 and ar + (m2 + g2) / 4 < 1
    return quad, ar, m2, g2, ok


def qualifying_contacts(sq, gmax=F(1, 1000)):
    out = []
    for fr in contact_frames(sq, gmax):
        s2 = 2 * fr['sdel'] * fr['cdel']
        if s2 < F(24, 25):
            continue
        polys, bound = [], F(0)
        for side in (1, -1):
            amax = (1 - fr['t']) if side == 1 else fr['t']
            a = min(amax, F(7, 10))
            # omega_+ = delta, omega_- = pi/2 - delta: sin + cos is the same number
            b = a * (fr['sdel'] + fr['cdel'])
            quad, ar, m2, g2, ok = pocket(fr, side, a, b)
            assert ok, 'Cor. 6 hypotheses fail'
            polys.append(quad)
            bound += ar - (m2 + g2) / 4
        claimed = s2 / 4 * (min(1 - fr['t'], F(7, 10)) ** 2 + min(fr['t'], F(7, 10)) ** 2) - fr['g']
        assert bound >= claimed >= PI_C, 'Cor. 6 bound'
        out.append(dict(kind='contact', name=f'C{fr["Y"]}.{fr["kv"]}/{fr["X"]}.{fr["e"]}', polys=polys,
                        value=PI_C, bound=bound, frame=fr))
    return out


def all_pockets(sq, gmax=F(1, 20), fracs=(F(1), F(3, 4), F(1, 2)), bfr=(F(1), F(3, 4), F(1, 2))):
    out = []
    for fr in contact_frames(sq, gmax):
        for side in (1, -1):
            amax = (1 - fr['t']) if side == 1 else fr['t']
            if amax == 0:
                continue
            for fa in fracs:
                a = fa * amax
                bopt = min(F(1), a * (fr['sdel'] + fr['cdel']))
                for fb in bfr:
                    b = fb * bopt
                    quad, ar, m2, g2, ok = pocket(fr, side, a, b)
                    val = ar - (m2 + g2) / 4
                    if ok and val > F(1, 200):
                        out.append(dict(kind='pocket', name=f'P{fr["Y"]}.{fr["kv"]}/{fr["X"]}.{fr["e"]}'
                                        f'{"+" if side == 1 else "-"}a{fa}b{fb}', polys=[quad], value=val))
    return out


# ----------------------------------------------------------------------------- corners
K0 = [(F(0), F(0)), (S0, F(0)), (S0 * C0 / (S0 + C0), S0 * C0 / (S0 + C0)), (F(0), S0)]
KPL = clip_hp(clip_hp(K0, F(-1), F(0), -EPS0), F(0), F(-1), -EPS0)


def to_glob(P, c, sx, sy):
    return ccw([(c[0] + sx * p[0], c[1] + sy * p[1]) for p in P])


def local_orientation(q, sx, sy):
    c, s = sx * q['c'], sy * q['s']
    cands = [(c, s), (-c, -s), (-s, c), (s, -c)]
    pos = [w for w in cands if w[0] > 0 and w[1] > 0]
    return pos[0] if len(pos) == 1 else None


def tri_region(cphi, sphi):
    return clip_hp(clip_hp(clip_hp(rect(F(0), F(1), F(0), F(1)), cphi, sphi, sphi * cphi),
                           F(-1), F(0), -EPS0), F(0), F(-1), -EPS0)
