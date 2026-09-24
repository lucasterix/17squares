"""cf_exact.py -- independent exact checker (cons-check-cons-frame, non-author).

Python 3.12 stdlib only; no import of producer code; no assert statements used for decisions.

Input: JSON {"L": "p/q", "squares": [{"x","y","cos","sin"} x 17]} with integer or "p/q" strings.
Checks, all in fractions.Fraction:
  * cos^2 + sin^2 == 1 exactly for every square;
  * all 68 vertices c +- u +- v (u = (cos,sin)/2, v = (-sin,cos)/2) satisfy 0 <= x, y <= L;
  * every one of the 136 pairs is weakly separated along one of the four edge normals
    n in {(c_i,s_i), (-s_i,c_i), (c_j,s_j), (-s_j,c_j)}: separation gap along unit n is
    |n.(c_i - c_j)| - h_i(n) - h_j(n) with support half-width h(n) = |n.u| + |n.v|;
    contact (gap = 0) is allowed (disjoint interiors).  By the separating axis theorem for two
    convex polygons, weak separation on some edge normal <=> disjoint interiors.
Comparison with U: reference_U.json (inputs/, copied from ba22bc4).  Uniqueness of the root in the
open isolating interval (a, b) is established here WITHOUT a Sturm sequence: p(a), p(b) have
opposite strict signs and the Descartes/Vincent test on (1+x)^n p((a + b x)/(1 + x)) has exactly
one sign variation (<= 1 root in (a, b) by Descartes' rule of signs).  Then for rational L:
L <= a -> less; L >= b -> greater; else sign p(L) = 0 -> equal, = sign p(a) -> less (root lies
to the right of L), otherwise greater.
"""
import hashlib
import json
import os
import re
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
_RAT = re.compile(r'-?\d+(?:/\d+)?')


def rat(v):
    if type(v) is int:
        return Fr(v)
    if not isinstance(v, str) or not _RAT.fullmatch(v):
        raise ValueError('non-rational entry %r' % (v,))
    return Fr(v)


# ------------------------------------------------------------------ reference U
def _peval_desc(p, x):
    r = Fr(0)
    for c in p:
        r = r * x + c
    return r


def _poly_mul(a, b):  # ascending coefficient lists
    out = [Fr(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                out[i + j] += x * y
    return out


def load_reference():
    ref = json.load(open(os.path.join(HERE, 'inputs', 'reference_U.json'), encoding='utf-8'))
    p = [Fr(c) for c in ref['coefficients_descending']]
    a, b = (rat(s) for s in ref['isolating_interval'])
    pa, pb = _peval_desc(p, a), _peval_desc(p, b)
    if not (a < b and pa != 0 and pb != 0 and (pa > 0) != (pb > 0)):
        raise RuntimeError('reference: no strict sign change on the isolating interval')
    # Vincent/Descartes: q(x) = (1+x)^n p((a + b x)/(1 + x)), roots of p in (a,b) <-> positive roots of q
    n = len(p) - 1
    asc = list(reversed(p))
    q = [Fr(0)] * (n + 1)
    num = [a, b]      # a + b x
    den = [Fr(1), Fr(1)]  # 1 + x
    for k, ck in enumerate(asc):
        if ck == 0:
            continue
        term = [Fr(1)]
        for _ in range(k):
            term = _poly_mul(term, num)
        for _ in range(n - k):
            term = _poly_mul(term, den)
        for i, t in enumerate(term):
            q[i] += ck * t
    signs = [1 if c > 0 else -1 for c in q if c != 0]
    var = sum(1 for s, t in zip(signs, signs[1:]) if s != t)
    if var != 1:
        raise RuntimeError('reference: Descartes test gives %d variations, not 1' % var)
    return p, a, b, (1 if pa > 0 else -1)


_REF = None


def ref():
    global _REF
    if _REF is None:
        _REF = load_reference()
    return _REF


def compare_U(L):
    p, a, b, sa = ref()
    if L <= a:
        return 'less'
    if L >= b:
        return 'greater'
    v = _peval_desc(p, L)
    if v == 0:
        return 'equal'
    return 'less' if (1 if v > 0 else -1) == sa else 'greater'


def U_bracket(width=Fr(1, 10 ** 40)):
    p, a, b, sa = ref()
    while b - a > width:
        m = (a + b) / 2
        v = _peval_desc(p, m)
        if v == 0:
            return m, m
        if (1 if v > 0 else -1) == sa:
            a = m
        else:
            b = m
    return a, b


# ------------------------------------------------------------------ geometry
def check_config(data):
    """Return a dict with exact results; raises ValueError on malformed input."""
    L = rat(data['L'])
    sq = data['squares']
    if not isinstance(sq, list) or len(sq) != 17 or L <= 0:
        raise ValueError('need L > 0 and exactly 17 squares')
    S = []
    for row in sq:
        x, y, c, s = (rat(row[k]) for k in ('x', 'y', 'cos', 'sin'))
        if c * c + s * s != 1:
            raise ValueError('cos^2+sin^2 != 1')
        S.append((x, y, c, s))
    half = Fr(1, 2)
    # 68 vertices
    wall_min, wall_arg = None, None
    for i, (x, y, c, s) in enumerate(S):
        ux, uy, vx, vy = c * half, s * half, -s * half, c * half
        for e1 in (-1, 1):
            for e2 in (-1, 1):
                px = x + e1 * ux + e2 * vx
                py = y + e1 * uy + e2 * vy
                m = min(px, py, L - px, L - py)
                if wall_min is None or m < wall_min:
                    wall_min, wall_arg = m, i
    # pairs via support functions on the four edge normals
    pair_min, pair_arg = None, None
    for i in range(17):
        xi, yi, ci, si = S[i]
        for j in range(i + 1, 17):
            xj, yj, cj, sj = S[j]
            dx, dy = xi - xj, yi - yj
            best = None
            for nx, ny in ((ci, si), (-si, ci), (cj, sj), (-sj, cj)):
                hi = (abs(nx * ci + ny * si) + abs(-nx * si + ny * ci)) * half
                hj = (abs(nx * cj + ny * sj) + abs(-nx * sj + ny * cj)) * half
                g = abs(nx * dx + ny * dy) - hi - hj
                if best is None or g > best:
                    best = g
            if pair_min is None or best < pair_min:
                pair_min, pair_arg = best, [i, j]
    feasible = wall_min >= 0 and pair_min >= 0
    # class data: exactly axis-parallel squares and exact wall contacts
    axis = [i for i, (x, y, c, s) in enumerate(S) if c == 0 or s == 0]
    walls = {'B': [], 'R': [], 'T': [], 'L': []}
    for i in axis:
        x, y = S[i][0], S[i][1]
        if y == half:
            walls['B'].append(i)
        if x == L - half:
            walls['R'].append(i)
        if y == L - half:
            walls['T'].append(i)
        if x == half:
            walls['L'].append(i)
    flush = sorted(set(sum(walls.values(), [])))
    return {
        'L': str(L), 'L_float': float(L),
        'feasible': feasible,
        'min_wall': str(wall_min), 'min_wall_float': float(wall_min), 'min_wall_square': wall_arg,
        'min_pair_gap': str(pair_min), 'min_pair_gap_float': float(pair_min), 'min_pair': pair_arg,
        'cmp_U': compare_U(L),
        'n_axis_exact': len(axis), 'n_axis_flush_exact': len(flush),
        'wall_counts_incl_corners': {k: len(v) for k, v in walls.items()},
    }


def check_file(path):
    raw = open(path, 'rb').read()
    out = {'file': path, 'sha256': hashlib.sha256(raw).hexdigest()}
    try:
        out.update(check_config(json.loads(raw)))
        out['status'] = 'checked'
    except (ValueError, KeyError, TypeError, ZeroDivisionError) as e:
        out['status'] = 'INPUT_REJECTED'
        out['error'] = str(e)
    return out


if __name__ == '__main__':
    for pth in sys.argv[1:]:
        print(json.dumps(check_file(pth)))
