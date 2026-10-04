"""tls_exact.py -- Team B worker tls (queue task B-20260924-009 rev 1, session 1).

EXACT tight-line slot capacity (TLS).  Python 3.12 standard library only.  Never run with -O.

Conventions (see TLS.tex):  closed unit squares, pairwise disjoint interiors, contained in [0,L]^2.
For a width parameter w0 in [1, sqrt 2):  A = w0 - (w0^2-1)/2,  l = 1 + w0 - w0^2,  T = 2A + 3l - L.
A tight (horizontal) quadruple is y = (y_1..y_4) with y_1 < A, y_4 > L - A, 0 < y_{b+1} - y_b < l;
equivalently y_b = top_b - s_b with top_b = A + (b-1) l and 0 < s_1 < s_2 < s_3 < s_4 < T.
True capacity of the line R x {y}:  cap(y) = sum over the components sigma of (0,L) x {y} minus the
union of the obstacle squares of floor(|sigma|).  Lemma TLS: |F| <= cap(y_1)+...+cap(y_4) for every
tight quadruple (F = squares of width <= w0 disjoint from the obstacles' interiors).

This module computes EXACTLY  min over all tight quadruples of sum_b cap(y_b)  (horizontal lines) and
the same for vertical lines, by
  (1) exact event enumeration in each window W_b = (top_b - T, top_b): vertex heights of the obstacle
      squares, and inside each open segment between consecutive vertex heights the heights where one
      of the (linear) gap lengths between consecutive chords / walls is an integer;
      cap is constant on each open cell between consecutive events (proof in TLS.tex, Lemma E);
  (2) a monotone-offset dynamic programme over the merged cells in the offset coordinate s
      (points and open intervals; two consecutive offsets may share a cell only if it is open).
The number type is generic: fractions.Fraction, or kfield.K (exact E1 in its number field).

Replay: python tls_exact.py  (self-test on a tiny configuration; the controls are in tls_controls.py)
"""
from fractions import Fraction as Fr
import math

W0_DESIGN = Fr(2539, 2500)    # design value 10156/10000 >= cos(1/64)+sin(1/64) (TLS.tex, Lemma W)
W0_TEST = Fr(2031, 2000)      # <= cos(1/64)+sin(1/64): its quadruple set contains that of every
                              # admissible w0 >= cos(1/64)+sin(1/64) (monotonicity, TLS.tex)
V = Fr(11689, 2500)
EXT461 = Fr(461300, 99853)
U_BELOW = Fr(4675530093, 1000000000)   # < U = 4.675530093604...; checked against E1 in K by controls


def fl(x):
    """exact floor for Fraction/int or for kfield.K (which has its own exact floor)."""
    if isinstance(x, (int, Fr)):
        return math.floor(x)
    return x.floor()


def consts(L, w0=W0_DESIGN):
    A = w0 - (w0 * w0 - 1) / 2
    l = 1 + w0 - w0 * w0
    T = 2 * A + 3 * l - L
    return A, l, T


# ----------------------------------------------------------------------------- squares
def rot_from_t(t):
    """rational rotation from t = tan(theta/2):  (cos, sin) = ((1-t^2)/(1+t^2), 2t/(1+t^2))."""
    t = Fr(t)
    return (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)


def square_vertices(cx, cy, c, s):
    """closed unit square with centre (cx,cy) and edge directions u=(c,s), v=(-s,c); CCW vertices."""
    h = Fr(1, 2)
    ux, uy = c * h, s * h
    vx, vy = -s * h, c * h
    return [(cx - ux - vx, cy - uy - vy), (cx + ux - vx, cy + uy - vy),
            (cx + ux + vx, cy + uy + vy), (cx - ux + vx, cy - uy + vy)]


class Poly:
    """a convex polygon (here: a unit square) prepared for exact horizontal chords."""
    __slots__ = ('v', 'edges', 'ymin', 'ymax', 'name')

    def __init__(self, verts, name=''):
        self.v = list(verts)
        self.name = name
        ys = [p[1] for p in self.v]
        self.ymin, self.ymax = min(ys), max(ys)
        self.edges = []
        n = len(self.v)
        for i in range(n):
            (x1, y1), (x2, y2) = self.v[i], self.v[(i + 1) % n]
            if y1 == y2:
                self.edges.append((x1, y1, x2, y2, None))
            else:
                self.edges.append((x1, y1, x2, y2, (x2 - x1) / (y2 - y1)))

    def chord(self, y):
        """closed chord {x : (x,y) in P} as (lo, hi), or None if empty."""
        if y < self.ymin or y > self.ymax:
            return None
        xs = []
        for (x1, y1, x2, y2, k) in self.edges:
            if k is None:
                if y1 == y:
                    xs.append(x1)
                    xs.append(x2)
                continue
            if (y1 <= y <= y2) or (y2 <= y <= y1):
                xs.append(x1 + (y - y1) * k)
        return min(xs), max(xs)

    def transposed(self):
        return Poly([(p[1], p[0]) for p in reversed(self.v)], self.name)


def polys_from_config(obst):
    """obst: list of dicts with exact 'cx','cy' and either 't' (tan half angle) or 'c','s'."""
    out = []
    for i, o in enumerate(obst):
        if 't' in o:
            c, s = rot_from_t(o['t'])
        else:
            c, s = o['c'], o['s']
        if c * c + s * s != 1:
            raise ValueError('rotation is not an exact unit vector (obstacle %d)' % i)
        out.append(Poly(square_vertices(o['cx'], o['cy'], c, s), o.get('name', 'O%d' % i)))
    return out


# ----------------------------------------------------------------------------- admissibility
def _normals(P):
    n = len(P.v)
    out = []
    for i in range(n):
        (x1, y1), (x2, y2) = P.v[i], P.v[(i + 1) % n]
        out.append((y2 - y1, x1 - x2))       # outward normal for CCW (unnormalised; SAT is scale-free)
    return out


def sat_separated(P, Q):
    """True iff some edge normal of P or Q separates them weakly (projections meet in <= 1 point),
    i.e. the closed convex polygons have disjoint interiors."""
    for (nx, ny) in _normals(P) + _normals(Q):
        a = [nx * x + ny * y for (x, y) in P.v]
        b = [nx * x + ny * y for (x, y) in Q.v]
        if max(a) <= min(b) or max(b) <= min(a):
            return True
    return False


def check_admissible(polys, L):
    """exact: containment in [0,L]^2 and pairwise disjoint interiors; raises on failure."""
    for P in polys:
        for (x, y) in P.v:
            if x < 0 or y < 0 or x > L or y > L:
                raise AssertionError('containment fails for ' + P.name)
    for i in range(len(polys)):
        for j in range(i + 1, len(polys)):
            if not sat_separated(polys[i], polys[j]):
                raise AssertionError('interiors overlap: %s %s' % (polys[i].name, polys[j].name))
    return True


# ----------------------------------------------------------------------------- line capacity
def chords_at(polys, y):
    out = []
    for idx, P in enumerate(polys):
        ch = P.chord(y)
        if ch is not None:
            out.append((ch[0], ch[1], idx))
    out.sort(key=lambda t: (t[0], t[1]))
    return out


def cap_line(polys, L, y):
    """sum of floor|sigma| over the components sigma of (0,L) x {y} minus the union of the polygons."""
    ch = chords_at(polys, y)
    tot = 0
    cur = 0            # right end of the covered part so far; the open line starts at 0
    for (lo, hi, _) in ch:
        if lo > cur:
            tot += fl(lo - cur)
        if hi > cur:
            cur = hi
    if L > cur:
        tot += fl(L - cur)
    return tot


def gaps_ordered(polys, L, y):
    """(order, gaps) with order = obstacle indices sorted by left chord end, gaps = [left_1 - 0,
    left_2 - right_1, ..., L - right_n]  (no merging; valid in open segments free of vertex heights)."""
    ch = chords_at(polys, y)
    order = [t[2] for t in ch]
    gaps = []
    cur = 0
    for (lo, hi, _) in ch:
        gaps.append(lo - cur)
        cur = hi
    gaps.append(L - cur)
    return order, gaps


def window_events(polys, L, lo, hi):
    """sorted list of exact event heights strictly inside the open window (lo, hi)."""
    vh = []
    for P in polys:
        for (_, y) in P.v:
            if lo < y < hi:
                vh.append(y)
    vh = _uniq_sorted(vh)
    cuts = [lo] + vh + [hi]
    ev = list(vh)
    for a, b in zip(cuts[:-1], cuts[1:]):
        ya = a + (b - a) / 3
        yb = a + 2 * (b - a) / 3
        oa, ga = gaps_ordered(polys, L, ya)
        ob, gb = gaps_ordered(polys, L, yb)
        if oa != ob:
            raise AssertionError('chord order changes inside a vertex-free segment (overlap?)')
        for g1, g2 in zip(ga, gb):
            if g1 < 0 or g2 < 0:
                raise AssertionError('negative gap: overlapping chords')
            if g1 == g2:
                continue
            slope = (g2 - g1) / (yb - ya)
            ga_ = g1 + (a - ya) * slope          # value at the segment ends (linear extension)
            gb_ = g1 + (b - ya) * slope
            kmin = fl(min(ga_, gb_))
            kmax = fl(max(ga_, gb_)) + 1
            for k in range(max(kmin, 0), kmax + 1):
                ys = ya + (k - g1) / slope
                if a < ys < b:
                    ev.append(ys)
    return _uniq_sorted(ev)


def _uniq_sorted(xs):
    xs = sorted(xs)
    out = []
    for x in xs:
        if not out or x != out[-1]:
            out.append(x)
    return out


# ----------------------------------------------------------------------------- monotone DP
def min_capacity(polys, L, w0=W0_DESIGN, want_witness=True):
    """EXACT min over all tight horizontal quadruples of sum_b cap(y_b).
    Returns dict(min=..., witness=[y_1..y_4], caps=[...], cells=..., per_window=...)."""
    A, l, T = consts(L, w0)
    if not T > 0:
        raise ValueError('T <= 0: no tight quadruples')
    if not T < l:
        raise ValueError('T >= l: the offset parametrisation needs T < l')
    tops = [A + b * l for b in range(4)]
    ev_s = []
    for b in range(4):
        evs = window_events(polys, L, tops[b] - T, tops[b])
        ev_s.extend(tops[b] - y for y in evs)
    q = _uniq_sorted(ev_s)
    # cells in increasing s: (0,q1), {q1}, (q1,q2), ..., {qM}, (qM,T)
    bounds = [Fr(0)] + q + [T]
    cells = []                       # (is_open, representative s, (a,b))
    for i in range(len(bounds) - 1):
        a, b = bounds[i], bounds[i + 1]
        cells.append((True, (a + b) / 2, (a, b)))
        if i < len(bounds) - 2:
            cells.append((False, b, (b, b)))
    capw = [[cap_line(polys, L, tops[b] - cs[1]) for cs in cells] for b in range(4)]
    n = len(cells)
    INF = 10 ** 9
    dp = [[INF] * n for _ in range(4)]
    par = [[None] * n for _ in range(4)]
    for c in range(n):
        dp[0][c] = capw[0][c]
    for b in range(1, 4):
        best, arg = INF, None
        for c in range(n):
            # predecessor in a strictly earlier cell, or the same cell if it is open
            cand, carg = best, arg
            if cells[c][0] and dp[b - 1][c] < cand:
                cand, carg = dp[b - 1][c], c
            if cand < INF:
                dp[b][c] = capw[b][c] + cand
                par[b][c] = carg
            if dp[b - 1][c] < best:
                best, arg = dp[b - 1][c], c
    m = min(dp[3])
    # loss area (search guidance only): sum over windows of the measure of offsets weighted by 4 - cap
    area = 0
    for b in range(4):
        for ci, (is_open, rep, (a, bb)) in enumerate(cells):
            if is_open:
                area += (bb - a) * (4 - capw[b][ci])
    res = {'min': m, 'ncells': n, 'T': T, 'A': A, 'l': l, 'loss_area': area / (4 * T),
           'window_min': [min(capw[b]) for b in range(4)],
           'window_max': [max(capw[b]) for b in range(4)]}
    if want_witness:
        c = dp[3].index(m)
        path = [c]
        for b in range(3, 0, -1):
            c = par[b][c]
            path.append(c)
        path.reverse()
        # choose strictly increasing offsets inside the chosen cells
        svals = []
        i = 0
        while i < 4:
            j = i
            while j + 1 < 4 and path[j + 1] == path[i]:
                j += 1
            is_open, rep, (a, b) = cells[path[i]]
            k = j - i + 1
            if is_open:
                for r in range(k):
                    svals.append(a + (b - a) * (r + 1) / (k + 1))
            else:
                if k != 1:
                    raise AssertionError('two offsets in one point cell')
                svals.append(rep)
            i = j + 1
        ys = [tops[b] - svals[b] for b in range(4)]
        caps = [cap_line(polys, L, y) for y in ys]
        # independent re-check of tightness and of the value
        if not (ys[0] < A and ys[3] > L - A and all(0 < ys[b + 1] - ys[b] < l for b in range(3))):
            raise AssertionError('witness quadruple is not tight')
        if sum(caps) != m:
            raise AssertionError('witness capacity mismatch')
        res['witness'] = ys
        res['witness_caps'] = caps
    return res


def min_capacity_both(polys, L, w0=W0_DESIGN, want_witness=True):
    h = min_capacity(polys, L, w0, want_witness)
    v = min_capacity([P.transposed() for P in polys], L, w0, want_witness)
    return h, v


def position_free_loss(polys, L, y):
    """sound position-free lower bound on 4 - cap(y):  4 - floor(L - sum of chord lengths)."""
    tot = 0
    for P in polys:
        ch = P.chord(y)
        if ch is not None:
            tot += ch[1] - ch[0]
    return 4 - fl(L - tot)


def dp_brute_check(polys, L, w0, grid=12):
    """sanity (not a proof): the DP minimum is <= the minimum over a rational grid of tight quadruples."""
    A, l, T = consts(L, w0)
    tops = [A + b * l for b in range(4)]
    pts = [T * Fr(i, grid + 1) for i in range(1, grid + 1)]
    caps = [[cap_line(polys, L, tops[b] - s) for s in pts] for b in range(4)]
    best = None
    n = len(pts)
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                for m in range(k + 1, n):
                    v = caps[0][i] + caps[1][j] + caps[2][k] + caps[3][m]
                    best = v if best is None else min(best, v)
    return best


if __name__ == '__main__':
    # self-test: one 45-degree square at the centre of [0,V]^2 (t = tan(pi/8) is irrational, use
    # t = 2/5 (about 43.6 deg) instead); plus an empty configuration.
    L = V
    for w0 in (W0_DESIGN, W0_TEST):
        h, v = min_capacity_both([], L, w0)
        assert h['min'] == 16 and v['min'] == 16, (h['min'], v['min'])
        P = polys_from_config([{'cx': L / 2, 'cy': L / 2, 't': Fr(2, 5)}])
        check_admissible(P, L)
        h, v = min_capacity_both(P, L, w0)
        g = dp_brute_check(P, L, w0)
        assert h['min'] <= g
        print('w0 = %s: centre square t=2/5: min cap H = %d, V = %d (grid check >= %d); cells %d'
              % (w0, h['min'], v['min'], g, h['ncells']))
    print('TLS_EXACT SELFTEST PASS')
