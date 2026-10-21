"""FLOAT mirror of bb_pair.node_kill, used ONLY to steer the search (discovery).  Every kill it proposes must be
re-proved by the exact verifier (bb_verify.py) with fractions.Fraction; a float kill that fails exactly is a
verification failure, never a certificate.  Kills are proposed only with a safety margin TOL.
The inner square is the same object as in bb_core.box_inner (same formula, evaluated in floats)."""
import math

V = 11689 / 2500
G = V - 4
S = 3937 / 4000
DD = V - 4 * S
DB = S + DD
C = [(k * S + DD, (k + 1) * S) for k in range(4)]
B = [(i + G, i + 1.0) for i in range(4)]
F_LOWER = 1.4142135 - G
SQ2 = 1.4142136
TOL = 1e-9


def frame(t):
    q = 1 + t * t
    return ((1 - t * t) / q, 2 * t / q)


class K:
    __slots__ = ("P", "u", "v", "xs", "ys")

    def __init__(self, z, n, hs):
        c, g = n
        x, y = z
        self.u = (c, g)
        self.v = (-g, c)
        self.P = [(x + hs * (a * c - b * g), y + hs * (a * g + b * c)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.xs = [p[0] for p in self.P]
        self.ys = [p[1] for p in self.P]


def box_inner(box):
    t0, t1, x0, x1, y0, y1 = box
    tm = (t0 + t1) / 2
    hx, hy = (x1 - x0) / 2, (y1 - y0) / 2
    m = SQ2 / 2 * 2 * max(t1 - tm, tm - t0) + math.sqrt(hx * hx + hy * hy) * 1.000001
    if m >= 0.5:
        return None
    return K(((x0 + x1) / 2, (y0 + y1) / 2), frame(tm), 0.5 - m)


def wf(t):
    return (1 - t * t + 2 * t) / (1 + t * t)


def fmin(t0, t1):
    hi = max(wf(t0), wf(t1))
    if t0 <= SQ2 - 1 and t1 >= 1.4142135 - 1:
        hi = SQ2
    return hi - G * (hi * hi - 1)


def gap(P, Q, normals):
    best = -1e18
    for n in normals:
        a = [p[0] * n[0] + p[1] * n[1] for p in P]
        b = [q[0] * n[0] + q[1] * n[1] for q in Q]
        g = max(min(b) - max(a), min(a) - max(b))
        if g > best:
            best = g
    return best


AX = [(1.0, 0.0), (0.0, 1.0)]


def rect_gap(k, xi, yi):
    R = [(xi[0], yi[0]), (xi[1], yi[0]), (xi[1], yi[1]), (xi[0], yi[1])]
    return gap(k.P, R, [k.u, k.v] + AX)


def closed_chord(k, axis, lev):
    o = 1 - axis
    P = k.P
    pts = []
    for i in range(4):
        a, b = P[i], P[(i + 1) % 4]
        if a[o] == b[o]:
            if a[o] == lev:
                pts += [a[axis], b[axis]]
            continue
        t = (lev - a[o]) / (b[o] - a[o])
        if 0 <= t <= 1:
            pts.append(a[axis] + t * (b[axis] - a[axis]))
    return (min(pts), max(pts)) if pts else None


def shadow(k, axis, band):
    o = 1 - axis
    lo, hi = band
    co = k.ys if axis == 0 else k.xs
    lo_o, hi_o = min(co), max(co)
    if not (lo_o < hi and hi_o > lo):
        return None
    a, b = max(lo, lo_o), min(hi, hi_o)
    ca = k.xs if axis == 0 else k.ys
    pts = [ca[i] for i in range(4) if a <= co[i] <= b]
    for lev in (a, b):
        c = closed_chord(k, axis, lev)
        if c:
            pts += [c[0], c[1]]
    return (min(pts), max(pts))


def phi(k, r):
    out = []
    g = shadow(k, 0, C[r])
    if g:
        out.append(g)
    for i in range(4):
        fx = shadow(k, 0, B[i])
        if fx is None:
            continue
        for kk in range(4):
            a, b = max(fx[0], C[kk][0]), min(fx[1], C[kk][1])
            if a < b:
                out.append((a, b))
    return out


def capacity(forb):
    iv = sorted((a + TOL, b - TOL) for a, b in forb if b - a > 2 * TOL)
    cur = 0.0
    tot = 0
    for a, b in iv:
        if a > cur:
            tot += int(math.floor((a - cur + TOL) / S))
        cur = max(cur, b)
    if V > cur:
        tot += int(math.floor((V - cur + TOL) / S))
    return tot


def chord_sum_pieces(ks, axis, lo, hi):
    """list of (a, b, va, vb): on each open knot piece (a,b) of (lo,hi) the chord sum is affine with end limits va, vb."""
    o = 1 - axis
    knots = sorted(set([lo, hi] + [(p[o]) for k in ks for p in k.P if lo < p[o] < hi]))
    out = []
    for a, b in zip(knots, knots[1:]):
        if b - a <= 0:
            continue
        mid = (a + b) / 2
        va = vb = 0.0
        for k in ks:
            co = k.ys if axis == 0 else k.xs
            if min(co) < mid < max(co):
                ca = closed_chord(k, axis, a)
                cb = closed_chord(k, axis, b)
                va += (ca[1] - ca[0]) if ca else 0.0
                vb += (cb[1] - cb[0]) if cb else 0.0
        out.append((a, b, va, vb))
    return out


_cache = {}


def single(box, r):
    key = (box, r)
    res = _cache.get(key)
    if res is not None:
        return res
    t0, t1, x0, x1, y0, y1 = box
    fm = fmin(t0, t1)
    res = {"fmin": fm, "K": None, "phi": None, "kill": None}
    if fm >= DB - F_LOWER + TOL:
        res["kill"] = "S1"
    else:
        k = box_inner(box)
        res["K"] = k
        if k is not None:
            if min(k.xs) < -TOL or min(k.ys) < -TOL or max(k.xs) > V + TOL or max(k.ys) > V + TOL:
                res["kill"] = "S2"
            if res["kill"] is None:
                for l in range(4):
                    if l != r and any(rect_gap(k, B[i], C[l]) < -TOL for i in range(4)):
                        res["kill"] = "S3"
                        break
            if res["kill"] is None and r in (1, 2):
                ya, yb = (y0, y1) if r == 1 else (V - y1, V - y0)
                rho = max(abs(x0 - V / 2), abs(x1 - V / 2), abs(ya - V / 2), abs(yb - V / 2))
                if rho < (1 - DD) / 2 - TOL:
                    cg = max(abs(frame(t)[0] - frame(t)[1]) for t in (t0, t1))
                    if cg <= DD - 2 * rho - TOL:
                        res["kill"] = "S4"
            if res["kill"] is None:
                res["phi"] = phi(k, r)
                if capacity(res["phi"]) < 3:
                    res["kill"] = "S5"
    if len(_cache) > 300000:
        _cache.clear()
    _cache[key] = res
    return res


def node_kill(b1, b2, r, jb):
    s1, s2 = single(b1, r), single(b2, r)
    if s1["kill"]:
        return "1" + s1["kill"]
    if s2["kill"]:
        return "2" + s2["kill"]
    if s1["fmin"] + s2["fmin"] > DB + TOL:
        return "P1"
    k1, k2 = s1["K"], s2["K"]
    if k1 is None or k2 is None:
        return None
    if gap(k1.P, k2.P, [k1.u, k1.v, k2.u, k2.v]) < -TOL:
        return "P2"
    forb = list(s1["phi"]) + list(s2["phi"])
    if jb:
        for kk in range(4):
            for a, b, va, vb in chord_sum_pieces([k1, k2], 1, C[kk][0], C[kk][1]):
                if max(va, vb) > G + 1 + TOL:
                    return "P3o"
                if va > G + TOL and vb > G + TOL:
                    forb.append((a, b))
                elif va > G + TOL:
                    forb.append((a, a + (b - a) * (va - G) / (va - vb)))
                elif vb > G + TOL:
                    forb.append((b - (b - a) * (vb - G) / (vb - va), b))
    if capacity(forb) < 3:
        return "P3"
    if jb:
        for l in range(4):
            bud = G + (1 if l == r else 0)
            for a, b, va, vb in chord_sum_pieces([k1, k2], 0, C[l][0], C[l][1]):
                if max(va, vb) > bud + TOL:
                    return "P4"
    return None
