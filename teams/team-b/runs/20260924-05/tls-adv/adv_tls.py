"""adv_tls.py -- independent exact TLS evaluator (adversary tls-adv, run 20260924-05).

Written from the definitions in TLS.tex (Def. tight, Def. true capacity); does NOT import or copy
the producer's code.  Python 3.12 standard library; never run with -O (assertions are checks).

Arithmetic is generic over an ordered field whose elements support + - * / and comparisons:
fractions.Fraction, or kfield.K (worker rti's exact number field of E1, imported from its original
location teams/team-b/runs/20260923-01/rti/, used only as arithmetic; floor via K.floor()).

Method (independent of the producer's 'two sample points' affine extension):
  * every polygon edge is stored once as x = k*y + d on [ylo, yhi] (k, d exact), horizontal edges
    separately;
  * the closed chord R_y at height y is [min, max] of the edge intersections (point chords at an
    extreme vertex are kept: they split a free component);
  * true capacity at y: sweep of the closed chords sorted by left end, sum of floors of the open
    free components of (0, L);
  * critical heights in a window W_b = (top_b - T, top_b): vertex heights inside W_b, and on each
    vertex-free open segment (y0, y1) the integer events of the affine gap functions, where the two
    boundary edges of every active polygon are identified from the edge list (min <= y0, max >= y1);
    the order of the chords is asserted strict and the gaps asserted >= 0 at the segment midpoint;
  * all critical offsets s = top_b - y of the four windows are merged; each window capacity is
    evaluated DIRECTLY (sweep) at every point cell and at the midpoint of every open cell;
  * monotone DP: C1 <= C2 <= C3 <= C4 (cells), equality only for open cells; the witness quadruple
    is rebuilt with strictly increasing offsets, re-checked against Definition tight, and its direct
    capacity sum is asserted equal to the DP value.
"""
from fractions import Fraction as Fr
import math

HALF = Fr(1, 2)


def flo(v):
    if isinstance(v, (int, Fr)):
        return math.floor(v)
    return v.floor()


def rot_t(t):
    t = Fr(t)
    c = (1 - t * t) / (1 + t * t)
    s = 2 * t / (1 + t * t)
    if c * c + s * s != 1:
        raise AssertionError('rotation not exact')
    return c, s


def square_verts(cx, cy, c, s):
    """closed unit square, centre (cx, cy), edge directions (c, s), (-s, c); CCW vertices."""
    out = []
    for a, b in ((HALF, -HALF), (HALF, HALF), (-HALF, HALF), (-HALF, -HALF)):
        out.append((cx + c * a - s * b, cy + s * a + c * b))
    return out


def width_cs(c, s):
    return abs(c) + abs(s)


class Poly:
    __slots__ = ('v', 'edges', 'hedges', 'ylo', 'yhi')

    def __init__(self, verts):
        self.v = list(verts)
        self.edges = []    # (ylo, yhi, k, d): x = k*y + d
        self.hedges = []   # (y, xa, xb)
        n = len(self.v)
        for i in range(n):
            (x1, y1), (x2, y2) = self.v[i], self.v[(i + 1) % n]
            if y1 == y2:
                self.hedges.append((y1, x1, x2))
            else:
                k = (x2 - x1) / (y2 - y1)
                d = x1 - k * y1
                lo, hi = (y1, y2) if y1 < y2 else (y2, y1)
                self.edges.append((lo, hi, k, d))
        ys = [p[1] for p in self.v]
        self.ylo, self.yhi = min(ys), max(ys)

    def chord(self, y):
        if y < self.ylo or y > self.yhi:
            return None
        xs = []
        for (lo, hi, k, d) in self.edges:
            if lo <= y <= hi:
                xs.append(k * y + d)
        for (yh, xa, xb) in self.hedges:
            if yh == y:
                xs.append(xa)
                xs.append(xb)
        if not xs:
            raise AssertionError('chord: no intersection inside the y-range')
        return (min(xs), max(xs))


def transpose(verts):
    return [(y, x) for (x, y) in verts]


def admissible(vlist, L):
    """exact: containment of all vertices in [0,L]^2 and pairwise disjoint interiors (separating
    axis over edge normals, weak inequalities = contact allowed).  Returns (ok, message, ncontact)."""
    for i, P in enumerate(vlist):
        for (x, y) in P:
            if x < 0 or y < 0 or x > L or y > L:
                return False, 'containment fails for obstacle %d' % i, 0
    ncont = 0
    for i in range(len(vlist)):
        for j in range(i + 1, len(vlist)):
            P, Q = vlist[i], vlist[j]
            sep = None
            for R in (P, Q):
                n = len(R)
                for e in range(n):
                    (x1, y1), (x2, y2) = R[e], R[(e + 1) % n]
                    nx, ny = y1 - y2, x2 - x1
                    pp = [nx * x + ny * y for (x, y) in P]
                    qq = [nx * x + ny * y for (x, y) in Q]
                    if max(pp) <= min(qq) or max(qq) <= min(pp):
                        g = max(min(qq) - max(pp), min(pp) - max(qq))
                        sep = g if sep is None else max(sep, g)
            if sep is None:
                return False, 'interiors of %d and %d overlap' % (i, j), 0
            if sep == 0:
                ncont += 1
    return True, 'ok', ncont


def capacity(polys, y, L):
    """true capacity of the horizontal line at height y (Definition true capacity)."""
    ivs = []
    for P in polys:
        ch = P.chord(y)
        if ch is not None:
            ivs.append(ch)
    ivs.sort(key=lambda t: t[0])
    pos = None
    tot = 0
    for (a, b) in ivs:
        left = 0 if pos is None else pos
        if a > left:
            tot += flo(a - left)
        if pos is None or b > pos:
            pos = b
    left = 0 if pos is None else pos
    if L > left:
        tot += flo(L - left)
    return tot


def params(L, w0):
    w0 = Fr(w0)
    A = w0 - (w0 * w0 - 1) / 2
    l = 1 + w0 - w0 * w0
    T = 2 * A + 3 * l - L
    if not (T > 0 and T < l):
        raise AssertionError('need 0 < T < l')
    tops = [A + b * l for b in range(4)]
    return A, l, T, tops


def dedupe_sorted(vals):
    vals = sorted(vals)
    out = []
    for v in vals:
        if not out or not (v == out[-1]):
            out.append(v)
    return out


def window_critical(polys, lo, hi, L):
    """critical heights in the open window (lo, hi): vertex heights and integer events."""
    vh = []
    for P in polys:
        for (_, y) in P.v:
            if lo < y < hi:
                vh.append(y)
    vh = dedupe_sorted(vh)
    crit = list(vh)
    bounds = [lo] + vh + [hi]
    nseg = 0
    for i in range(len(bounds) - 1):
        y0, y1 = bounds[i], bounds[i + 1]
        ym = (y0 + y1) * HALF
        nseg += 1
        chords = []   # (left (k,d), right (k,d), value left at ym)
        for P in polys:
            if P.yhi <= y0 or P.ylo >= y1:
                continue
            if not (P.ylo <= y0 and P.yhi >= y1):
                raise AssertionError('vertex height inside a segment')
            es = [(k, d) for (elo, ehi, k, d) in P.edges if elo <= y0 and ehi >= y1]
            if len(es) != 2:
                raise AssertionError('expected exactly two boundary edges, got %d' % len(es))
            (k1, d1), (k2, d2) = es
            x1, x2 = k1 * ym + d1, k2 * ym + d2
            if not x1 < x2:
                (k1, d1), (k2, d2), x1, x2 = (k2, d2), (k1, d1), x2, x1
            if not x1 < x2:
                raise AssertionError('degenerate chord inside a segment')
            ch = P.chord(ym)
            if not (ch[0] == x1 and ch[1] == x2):
                raise AssertionError('edge identification disagrees with direct chord')
            chords.append(((k1, d1), (k2, d2), x1, x2))
        chords.sort(key=lambda t: t[2])
        for j in range(len(chords) - 1):
            if not chords[j][3] <= chords[j + 1][2]:
                raise AssertionError('chords overlap at a segment midpoint (not a packing)')
            if chords[j][2] == chords[j + 1][2]:
                raise AssertionError('equal left ends')
        gaps = []
        zero = L - L
        if not chords:
            gaps.append((zero, L))
        else:
            k, d = chords[0][0]
            gaps.append((k, d))                          # alpha_1 - 0
            for j in range(len(chords) - 1):
                (ka, da), (kb, db) = chords[j + 1][0], chords[j][1]
                gaps.append((ka - kb, da - db))          # alpha_{j+1} - beta_j
            k, d = chords[-1][1]
            gaps.append((-k, L - d))                      # L - beta_n
        for (k, d) in gaps:
            if k * ym + d < 0:
                raise AssertionError('negative gap')
            if k == 0:
                continue
            v0, v1 = k * y0 + d, k * y1 + d
            a, b = (v0, v1) if v0 < v1 else (v1, v0)
            n = flo(a) + 1
            while n < b:
                ye = (n - d) / k
                if not (y0 < ye < y1):
                    raise AssertionError('event outside its segment')
                crit.append(ye)
                n += 1
    return dedupe_sorted(crit), nseg


def min_capacity(polys, L, w0, want_detail=False):
    """exact min over all tight quadruples of sum_b cap(y_b), horizontal lines."""
    A, l, T, tops = params(L, w0)
    offs = []
    ncrit = []
    for b in range(4):
        cr, _ = window_critical(polys, tops[b] - T, tops[b], L)
        ncrit.append(len(cr))
        offs.extend(tops[b] - y for y in cr)
    E = dedupe_sorted(offs)
    zero = L - L
    for e in E:
        if not (zero < e < T):
            raise AssertionError('offset outside (0,T)')
    # cells: open (lo, hi) and points
    cells = []
    pts = [zero] + E + [T]
    for i in range(len(pts) - 1):
        cells.append(('open', pts[i], pts[i + 1]))
        if i + 1 < len(pts) - 1:
            cells.append(('pt', pts[i + 1], pts[i + 1]))
    rep = [(c[1] + c[2]) * HALF if c[0] == 'open' else c[1] for c in cells]
    capt = [[capacity(polys, tops[b] - r, L) for r in rep] for b in range(4)]
    nC = len(cells)
    INF = 10 ** 9
    best = [capt[0][:]]
    arg = [[None] * nC]
    for b in range(1, 4):
        prev = best[-1]
        cur, ca = [INF] * nC, [None] * nC
        pm, pa = INF, None    # prefix min over i < j
        for j in range(nC):
            cand, ci = pm, pa
            if cells[j][0] == 'open' and prev[j] < cand:
                cand, ci = prev[j], j
            if cand < INF:
                cur[j] = cand + capt[b][j]
                ca[j] = ci
            if prev[j] < pm:
                pm, pa = prev[j], j
        best.append(cur)
        arg.append(ca)
    m = min(best[3])
    j = best[3].index(m)
    seq = [j]
    for b in range(3, 0, -1):
        j = arg[b][j]
        seq.append(j)
    seq.reverse()
    # rebuild strictly increasing offsets
    s = []
    i = 0
    while i < 4:
        r = 1
        while i + r < 4 and seq[i + r] == seq[i]:
            r += 1
        c = cells[seq[i]]
        if r == 1:
            s.append(rep[seq[i]])
        else:
            if c[0] != 'open':
                raise AssertionError('repeated point cell')
            for q in range(1, r + 1):
                s.append(c[1] + (c[2] - c[1]) * Fr(q, r + 1))
        i += r
    y = [tops[b] - s[b] for b in range(4)]
    # Definition tight, checked directly
    if not (y[0] < A and y[3] > L - A and all(y[b] < y[b + 1] and y[b + 1] - y[b] < l for b in range(3))):
        raise AssertionError('witness not tight')
    val = sum(capacity(polys, y[b], L) for b in range(4))
    if val != m:
        raise AssertionError('witness value %d != DP %d' % (val, m))
    res = {'min': m, 'witness_offsets': s, 'witness_y': y, 'caps': [capacity(polys, y[b], L) for b in range(4)],
           'ncells': nC, 'ncrit': ncrit,
           'window_min': [min(capt[b]) for b in range(4)], 'window_max': [max(capt[b]) for b in range(4)]}
    if want_detail:
        res['cells'] = cells
        res['capt'] = capt
        res['T'] = T
        res['tops'] = tops
    return res


def both_directions(vlist, L, w0, want_detail=False):
    H = [Poly(P) for P in vlist]
    Vv = [Poly(transpose(P)) for P in vlist]
    return min_capacity(H, L, w0, want_detail), min_capacity(Vv, L, w0, want_detail)


def brute_check(polys, L, w0, rnd, n=200, den=10 ** 6):
    """sanity: random exact tight quadruples have capacity >= the DP minimum (returns min seen)."""
    A, l, T, tops = params(L, w0)
    best = None
    for _ in range(n):
        raw = sorted(rnd.randrange(1, den) for _ in range(4))
        if len(set(raw)) < 4:
            continue
        s = [T * Fr(r, den) for r in raw]
        v = sum(capacity(polys, tops[b] - s[b], L) for b in range(4))
        best = v if best is None else min(best, v)
    return best


def _selftest():
    L = Fr(11689, 2500)
    w0 = Fr(2031, 2000)
    # empty box: 16
    h = min_capacity([], L, w0)
    assert h['min'] == 16, h
    # an axis square centred on a window: loses on that window only
    A, l, T, tops = params(L, w0)
    yc = tops[1] - T / 2
    P = Poly(square_verts(Fr(1, 2), yc, Fr(1), Fr(0)))
    r = min_capacity([P], L, w0)
    assert r['min'] == 15, r    # axis square at the wall meets only window 2: cap 3 there
    # a 45-degree square with vertex exactly on a line: point chord splits a component
    c = s = None
    t = Fr(41421356, 100000000)   # tan(22.5deg) approx
    c, s = rot_t(t)
    Q = Poly(square_verts(Fr(2), Fr(2), c, s))
    top = Q.yhi
    # a line exactly through the top vertex: chord is a point
    ch = Q.chord(top)
    assert ch[0] == ch[1]
    cap_pt = capacity([Q], top, L)
    xv = ch[0]
    assert cap_pt == flo(xv) + flo(L - xv), (cap_pt, xv)
    print('ADV_TLS SELFTEST PASS')


if __name__ == '__main__':
    _selftest()
