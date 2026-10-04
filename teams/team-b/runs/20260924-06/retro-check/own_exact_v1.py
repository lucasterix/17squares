"""retro-check: independent exact checker (non-author), version own_exact_v1.

Written by the retro-check worker without reusing retro's code. Python stdlib only, exact Fractions, no tolerance.
Never run with python -O (explicit raises are used anyway).

Domain: n closed unit squares Q_i = c_i + R_i [-1/2, 1/2]^2 with rational centre c_i = (x, y) and rational
(cos, sin), cos^2 + sin^2 = 1 exactly; container [0, L]^2; boundary contact allowed; interiors must be disjoint.

Containment: an axis-aligned bounding box of Q_i is c_i +- h_i (both coordinates) with h_i = (|cos| + |sin|)/2,
and it is attained by vertices, so Q_i is in [0, L]^2 iff h_i <= x_i <= L - h_i and h_i <= y_i <= L - h_i.
Interiors: two convex polygons have disjoint interiors iff some closed separating line exists, and it may be
chosen parallel to an edge of one of them (0 is not interior to the Minkowski difference, whose edge normals
are edge normals of the two squares). For a unit vector u, the projection of Q_k is the interval
u.c_k +- (|u.a_k| + |u.b_k|)/2 with a_k = (cos_k, sin_k), b_k = (-sin_k, cos_k). The gap along u is
|u.(c_j - c_i)| - hw_i(u) - hw_j(u); the pair is interior-disjoint iff the maximum gap over the 4 normals >= 0.

Comparisons: q2 (A + B sqrt2, B > 0): L < A + B sqrt 2 iff L - A < 0 or (L - A)^2 < 2 B^2 (never equal, sqrt2
irrational, B != 0). U: own Sturm-sequence root count in the reference isolating interval, then sign test.
"""
import json
import re
import sys
from fractions import Fraction as F

RAT = re.compile(r'-?[0-9]+(/[0-9]+)?')


class Rejected(Exception):
    pass


def rat(v):
    if isinstance(v, bool):
        raise Rejected('bool is not a rational')
    if isinstance(v, int):
        return F(v)
    if not isinstance(v, str) or not RAT.fullmatch(v):
        raise Rejected(f'non-rational field {v!r}')
    num, _, den = v.partition('/')
    if den and int(den) == 0:
        raise Rejected('zero denominator')
    return F(int(num), int(den) if den else 1)


def parse(cfg, n=None):
    if not isinstance(cfg, dict) or 'L' not in cfg or not isinstance(cfg.get('squares'), list):
        raise Rejected('need an object with L and squares')
    L = rat(cfg['L'])
    if L <= 0:
        raise Rejected('L must be positive')
    sq = []
    for r in cfg['squares']:
        x, y, c, s = rat(r['x']), rat(r['y']), rat(r['cos']), rat(r['sin'])
        if c * c + s * s != 1:
            raise Rejected('cos^2 + sin^2 != 1')
        sq.append((x, y, c, s))
    if n is not None and len(sq) != n:
        raise Rejected(f'need {n} squares, got {len(sq)}')
    return L, sq


def halfwidth(sq, ux, uy):
    _, _, c, s = sq
    return (abs(ux * c + uy * s) + abs(-ux * s + uy * c)) / 2


def pair_gap(p, q):
    best = None
    for (_, _, c, s) in (p, q):
        for ux, uy in ((c, s), (-s, c)):
            d = abs(ux * (q[0] - p[0]) + uy * (q[1] - p[1]))
            g = d - halfwidth(p, ux, uy) - halfwidth(q, ux, uy)
            if best is None or g > best:
                best = g
    return best


def check(cfg, n=None):
    """Return dict: feasible, wall_violations [(i, margin)], conflicts [(i, j, gap)], min_wall, min_pair."""
    L, sq = parse(cfg, n)
    walls, confl = [], []
    min_wall, min_pair, worst = None, None, None
    for i, (x, y, c, s) in enumerate(sq):
        h = (abs(c) + abs(s)) / 2
        m = min(x - h, L - h - x, y - h, L - h - y)
        if m < 0:
            walls.append((i, m))
        min_wall = m if min_wall is None else min(min_wall, m)
    for i in range(len(sq)):
        for j in range(i + 1, len(sq)):
            g = pair_gap(sq[i], sq[j])
            if g < 0:
                confl.append((i, j, g))
            if min_pair is None or g < min_pair:
                min_pair, worst = g, (i, j)
    return {'L': L, 'n': len(sq), 'feasible': not walls and not confl, 'wall_violations': walls,
            'conflicts': confl, 'min_wall': min_wall, 'min_pair': min_pair, 'worst_pair': worst}


def cmp_q2(L, A, B):
    if B <= 0:
        raise Rejected('B must be > 0')
    d = L - A
    if d < 0:
        return 'less'
    return 'less' if d * d < 2 * B * B else 'greater'


# ---- own Sturm machinery for the algebraic U ----
def peval(p, x):  # p ascending
    r = F(0)
    for a in reversed(p):
        r = r * x + a
    return r


def strip(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def pmod(a, b):
    a = strip(a)
    b = strip(b)
    while len(a) >= len(b) and a:
        f = a[-1] / b[-1]
        k = len(a) - len(b)
        for i, bi in enumerate(b):
            a[i + k] -= f * bi
        a = strip(a)
    return a


def sturm_seq(p):
    seq = [strip(p), strip([i * p[i] for i in range(1, len(p))])]
    while True:
        r = pmod(seq[-2], seq[-1])
        if not r:
            break
        seq.append([-v for v in r])
    return seq


def sign_changes(seq, x):
    sg = [v for v in (peval(q, x) for q in seq) if v != 0]
    return sum(1 for a, b in zip(sg, sg[1:]) if (a > 0) != (b > 0))


def load_U(path):
    d = json.load(open(path, encoding='utf-8'))
    p = [rat(v) for v in reversed(d['coefficients_descending'])]
    lo, hi = (rat(v) for v in d['isolating_interval'])
    seq = sturm_seq(p)
    nroots = sign_changes(seq, lo) - sign_changes(seq, hi)
    if not (lo < hi and peval(p, lo) != 0 and peval(p, hi) != 0 and nroots == 1):
        raise Rejected('reference interval does not isolate exactly one root')
    return p, lo, hi


def cmp_U(L, U):
    p, lo, hi = U
    if L <= lo:
        return 'less'
    if L >= hi:
        return 'greater'
    v = peval(p, L)
    if v == 0:
        return 'equal'
    # exactly one root in (lo, hi), and it is simple or of odd multiplicity iff p changes sign; test both ends
    slo, shi = peval(p, lo) > 0, peval(p, hi) > 0
    if slo == shi:
        raise Rejected('no sign change across the isolating interval')
    return 'less' if (v > 0) == slo else 'greater'


if __name__ == '__main__':
    path = sys.argv[1]
    n = int(sys.argv[2]) if len(sys.argv) > 2 else None
    r = check(json.load(open(path, encoding='utf-8')), n)
    print({k: (str(v) if isinstance(v, F) else v) for k, v in r.items() if k not in ('conflicts',)},
          [(i, j, str(g)) for i, j, g in r['conflicts']])
