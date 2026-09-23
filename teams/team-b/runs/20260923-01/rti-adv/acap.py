"""acap.py -- rti-adv's own exact line-capacity kernel (independent design).

Coordinates (t, w): the lines are l_w = {w = const}, t is the (unit-speed) coordinate along them,
so dA = dt dw.  Input: a convex container polygon, convex obstacle polygons, optional w-range
(w1, w2), optional cuts {t <= h_lo} and {t >= h_hi}; everything already in (t, w) coordinates.
    cap = int_{w-range} sum_{components sigma of l_w minus obstacles} floor|sigma| dw.

Method (differs from the producer's pairwise-crossing + layer-cake kernel):
  * slabs between consecutive vertex levels (all polygon vertices, range ends);
  * in a slab, every boundary function t = alpha*w + beta (container ends, cut ends, lower/upper
    end of every obstacle chord) is affine; sort them at the slab midpoint and CHECK that every
    ADJACENT pair keeps its order at both slab ends (affine => on the whole closed sub-slab);
    otherwise split at the crossing of the offending pair and recurse;
  * with the (weak) order fixed, the components are read at the midpoint and each component
    length g is affine on [u0, u1]; its floor integral is evaluated in closed form:
        int floor(g) = n*(u1-u0) + (1/|g'|) * sum_{k=n+1}^{floor(max g)} (max g - k),  n = floor(min g).
Every decision goes through ak.sign / ak.floor_ (exact for Fractions and K; jets checked at 0+
and TAU0), so on a translation family the result is one exact affine function of tau.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ak import sign, floor_, iszero, inv_tf, CertFail, need  # noqa: E402


def _lt(a, b):
    return sign(b - a) > 0


def _sort(vals, key=lambda x: x):
    out = []
    for v in vals:
        kv = key(v)
        pos = len(out)
        for i, u in enumerate(out):
            if sign(kv - key(u)) < 0:
                pos = i
                break
        out.insert(pos, v)
    return out


def _uniq_sorted(vals):
    out = []
    for v in _sort(vals):
        if out and iszero(v - out[-1]):
            continue
        out.append(v)
    return out


class Fn:
    __slots__ = ('kind', 'a', 'b', 'oid')

    def __init__(self, kind, a, b, oid=None):
        self.kind, self.a, self.b, self.oid = kind, a, b, oid

    def at(self, w):
        if iszero(self.a):
            return self.b
        return self.a * w + self.b


def _edge_fn(P, Q):
    dt = Q[0] - P[0]
    dw = Q[1] - P[1]
    if iszero(dt):
        a = 0
    else:
        a = dt * inv_tf(dw)
    b = P[0] - a * P[1] if not iszero(a) else P[0]
    return a, b


def _chord_fns(poly, wm):
    """the two affine end-point functions of the chord of a convex polygon at level wm
    (wm strictly inside the polygon's w-range, not a vertex level). Returns (lower, upper)."""
    m = len(poly)
    fns = []
    for k in range(m):
        P, Q = poly[k], poly[(k + 1) % m]
        s1 = sign(P[1] - wm)
        s2 = sign(Q[1] - wm)
        if s1 * s2 < 0:
            fns.append(_edge_fn(P, Q))
        elif s1 == 0 or s2 == 0:
            raise CertFail('chord at a vertex level')
    need(len(fns) == 2, f'convex chord: {len(fns)} edges')
    (a1, b1), (a2, b2) = fns
    v1 = a1 * wm + b1 if not iszero(a1) else b1
    v2 = a2 * wm + b2 if not iszero(a2) else b2
    if sign(v2 - v1) > 0:
        return fns[0], fns[1]
    need(sign(v1 - v2) > 0, 'degenerate chord')
    return fns[1], fns[0]


def _wext(poly):
    ws = [p[1] for p in poly]
    lo = hi = ws[0]
    for x in ws[1:]:
        if sign(x - lo) < 0:
            lo = x
        if sign(x - hi) > 0:
            hi = x
    return lo, hi


def floor_integral(g0, g1, slope, u0, u1):
    """int_{u0}^{u1} floor(g) for affine g with g(u0)=g0, g(u1)=g1, g' = slope (tau-free), g >= 0."""
    if iszero(slope):
        return floor_(g0) * (u1 - u0)
    if sign(slope) > 0:
        lo, hi, ms = g0, g1, slope
    else:
        lo, hi, ms = g1, g0, -slope
    n = floor_(lo)
    nh = floor_(hi)
    tot = n * (u1 - u0)
    if nh > n:
        s = 0
        for k in range(n + 1, nh + 1):
            s = s + (hi - k)
        tot = tot + s * inv_tf(ms)
    return tot


def capacity(container, obstacles, w_range=None, cut_lo=None, cut_hi=None, stats=None):
    cw0, cw1 = _wext(container)
    lo, hi = cw0, cw1
    if w_range is not None:
        if sign(w_range[0] - lo) > 0:
            lo = w_range[0]
        if sign(w_range[1] - hi) < 0:
            hi = w_range[1]
    if sign(hi - lo) <= 0:
        return 0
    levels = [lo, hi]
    obs_ext = [_wext(P) for P in obstacles]
    for P in list(obstacles) + [container]:
        for p in P:
            if _lt(lo, p[1]) and _lt(p[1], hi):
                levels.append(p[1])
    levels = _uniq_sorted(levels)
    total = 0
    for i in range(len(levels) - 1):
        a, b = levels[i], levels[i + 1]
        wm = (a + b) * _HALF
        fns = []
        cl, ch = _chord_fns(container, wm)
        fns.append(Fn('LOW', *cl))
        fns.append(Fn('HIGH', *ch))
        if cut_lo is not None:
            fns.append(Fn('LOW', 0, cut_lo))
        if cut_hi is not None:
            fns.append(Fn('HIGH', 0, cut_hi))
        for k, (P, (plo, phi)) in enumerate(zip(obstacles, obs_ext)):
            if _lt(plo, wm) and _lt(wm, phi):
                fl, fh = _chord_fns(P, wm)
                fns.append(Fn('OA', *fl, oid=k))
                fns.append(Fn('OB', *fh, oid=k))
        stack = [(a, b)]
        while stack:
            u0, u1 = stack.pop()
            need(sign(u1 - u0) > 0, 'empty sub-slab')
            if stats is not None:
                stats['subslabs'] = stats.get('subslabs', 0) + 1
            m = (u0 + u1) * _HALF
            vm = {id(f): f.at(m) for f in fns}
            # order just to the right of u0: value at u0, ties broken by slope
            v0 = {id(f): f.at(u0) for f in fns}
            order = []
            for f in fns:
                pos = len(order)
                for i, g in enumerate(order):
                    s0 = sign(v0[id(f)] - v0[id(g)])
                    if s0 == 0:
                        s0 = sign(f.a - g.a)
                    if s0 < 0:
                        pos = i
                        break
                order.insert(pos, f)
            split = None
            for f, g in zip(order, order[1:]):
                da = g.a - f.a
                db = g.b - f.b
                if iszero(da) and iszero(db):
                    continue
                d0 = v0[id(g)] - v0[id(f)]
                d1 = g.at(u1) - f.at(u1)
                need(sign(d0) >= 0, 'order at u0')
                if sign(d1) < 0:
                    need(not iszero(da) and sign(d0) > 0, 'crossing at u0 with wrong slope order')
                    split = (-db) * inv_tf(da)
                    break
            if split is not None:
                stack.append((u0, split))
                stack.append((split, u1))
                continue
            # structure fixed on [u0, u1]: components at m
            lows = [f for f in fns if f.kind == 'LOW']
            highs = [f for f in fns if f.kind == 'HIGH']
            lo_f = lows[0]
            for f in lows[1:]:
                if sign(vm[id(f)] - vm[id(lo_f)]) > 0:
                    lo_f = f
            hi_f = highs[0]
            for f in highs[1:]:
                if sign(vm[id(f)] - vm[id(hi_f)]) < 0:
                    hi_f = f
            if sign(vm[id(hi_f)] - vm[id(lo_f)]) <= 0:
                continue
            ivs = {}
            for f in fns:
                if f.kind in ('OA', 'OB'):
                    ivs.setdefault(f.oid, {})[f.kind] = f
            ivl = _sort([(v['OA'], v['OB']) for v in ivs.values()], key=lambda p: vm[id(p[0])])
            cur = lo_f
            gaps = []
            for (fa, fb) in ivl:
                if sign(vm[id(hi_f)] - vm[id(cur)]) <= 0:
                    break
                if sign(vm[id(fa)] - vm[id(cur)]) > 0:
                    if sign(vm[id(hi_f)] - vm[id(fa)]) > 0:
                        gaps.append((cur, fa))
                    else:
                        gaps.append((cur, hi_f))
                        cur = hi_f
                        break
                if sign(vm[id(fb)] - vm[id(cur)]) > 0:
                    cur = fb
            if sign(vm[id(hi_f)] - vm[id(cur)]) > 0:
                gaps.append((cur, hi_f))
            for (fl, fh) in gaps:
                g0 = fh.at(u0) - fl.at(u0)
                g1 = fh.at(u1) - fl.at(u1)
                need(sign(g0) >= 0 and sign(g1) >= 0, 'negative component length at a sub-slab end')
                total = total + floor_integral(g0, g1, fh.a - fl.a, u0, u1)
    return total


from fractions import Fraction as _Fr  # noqa: E402
_HALF = _Fr(1, 2)


# ----------------------------------------------------------------------------- axis frames
def box(L):
    return [(0, 0), (L, 0), (L, L), (0, L)]


def to_V(poly):
    """vertical lines x = w; t = y."""
    return [(p[1], p[0]) for p in poly]


def to_H(poly):
    """horizontal lines y = w; t = x."""
    return [(p[0], p[1]) for p in poly]


def cap_axis(orient, L, obst_xy, w_range=None, cut_lo=None, cut_hi=None, stats=None):
    """orient 'V': lines x = w (cuts on y);  'H': lines y = w (cuts on x).
    The container [0,L]^2 is handled with constant end functions 0 and L (no division by L)."""
    tr = to_V if orient == 'V' else to_H
    obs = [tr(P) for P in obst_xy]
    return capacity(_Box(L), obs, w_range, cut_lo, cut_hi, stats)


class _Box(list):
    """container [0,L]^2 in (t,w): chord functions are the constants 0 and L."""

    def __init__(self, L):
        super().__init__([(0, 0), (L, 0), (L, L), (0, L)])
        self.L = L
