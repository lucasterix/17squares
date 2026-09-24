"""cons-check-cons-infl: independent exact checker (non-author; written without the producer's code).

Exact rational geometry for 17 closed unit squares a_i + R(theta_i)[-1/2,1/2]^2 in [0,L]^2.
Boundary contact allowed, interiors disjoint.

* rotations: rational (cos, sin) with cos^2 + sin^2 == 1 exactly (else REJECT);
* containment: all 68 vertices computed explicitly, 0 <= x,y <= L exactly;
* disjoint interiors: separating-axis test on the four edge normals of the pair,
  written with the centre/support-function form  gap(n) = |n.(c_j-c_i)| - h_i(n) - h_j(n),
  h_k(n) = (|n.u_k| + |n.v_k|)/2  (a different formula from the vertex min/max form of the
  master verifier; equal in value because a square is centrally symmetric);
  pass iff max over the 4 normals of gap >= 0 (weak separation = contact allowed);
* comparison with U: the single root of the reference polynomial in its isolating interval,
  root count certified by Descartes' rule on the Moebius-transformed polynomial with exact
  subdivision (Vincent-Collins-Akritas), not by a Sturm sequence; then the sign of p(L).

Standard library only.  Floats appear only in reported summaries, never in decisions.
"""
from fractions import Fraction as F
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAT = re.compile(r'-?\d+(?:/[1-9]\d*)?')


def rat(v):
    if type(v) is int:
        return F(v)
    if not isinstance(v, str) or not RAT.fullmatch(v):
        raise ValueError('non-rational field %r' % (v,))
    return F(v)


# ---------------------------------------------------------------- reference U
def _poly_eval(p_asc, x):
    r = F(0)
    for c in reversed(p_asc):
        r = r * x + c
    return r


def _taylor_shift_scale(p_asc, a, b):
    """coefficients (ascending in t) of (1+t)^d * p((a + b t)/(1+t)); exact."""
    d = len(p_asc) - 1
    # sum_k c_k (a + b t)^k (1+t)^(d-k)
    out = [F(0)] * (d + 1)
    for k, c in enumerate(p_asc):
        if c == 0:
            continue
        poly = [F(1)]
        for _ in range(k):  # multiply by (a + b t)
            nxt = [F(0)] * (len(poly) + 1)
            for i, q in enumerate(poly):
                nxt[i] += q * a
                nxt[i + 1] += q * b
            poly = nxt
        for _ in range(d - k):  # multiply by (1 + t)
            nxt = [F(0)] * (len(poly) + 1)
            for i, q in enumerate(poly):
                nxt[i] += q
                nxt[i + 1] += q
            poly = nxt
        for i, q in enumerate(poly):
            out[i] += c * q
    return out


def _sign_var(coeffs):
    s = [1 if c > 0 else -1 for c in coeffs if c != 0]
    return sum(1 for x, y in zip(s, s[1:]) if x != y)


def _roots_in_open(p_asc, a, b, depth=0):
    """exact number of roots of p in the open interval (a,b), by Descartes + bisection."""
    v = _sign_var(_taylor_shift_scale(p_asc, a, b))
    if v <= 1:
        return v
    if depth > 60:
        raise ValueError('root isolation did not terminate')
    m = (a + b) / 2
    return (_roots_in_open(p_asc, a, m, depth + 1) + (1 if _poly_eval(p_asc, m) == 0 else 0)
            + _roots_in_open(p_asc, m, b, depth + 1))


_REF = None


def reference(path=HERE / 'inputs' / 'reference_U.json'):
    global _REF
    if _REF is None:
        d = json.loads(Path(path).read_text(encoding='utf-8'))
        p = [F(c) for c in reversed(d['coefficients_descending'])]
        lo, hi = (rat(x) for x in d['isolating_interval'])
        if not lo < hi:
            raise ValueError('bad interval')
        plo, phi = _poly_eval(p, lo), _poly_eval(p, hi)
        if plo == 0 or phi == 0 or (plo > 0) == (phi > 0):
            raise ValueError('no sign change at the interval ends')
        n = _roots_in_open(p, lo, hi)
        if n != 1:
            raise ValueError('interval holds %d roots' % n)
        _REF = (p, lo, hi, plo > 0)
    return _REF


def compare_U(L):
    p, lo, hi, plo_pos = reference()
    if L <= lo:
        return 'less'
    if L >= hi:
        return 'greater'
    v = _poly_eval(p, L)
    if v == 0:
        return 'equal'
    # single root U in (lo,hi); p has the sign of p(lo) on (lo,U) and the opposite on (U,hi)
    return 'less' if (v > 0) == plo_pos else 'greater'


def U_bracket(bits=200):
    p, lo, hi, plo_pos = reference()
    a, b = lo, hi
    for _ in range(bits):
        m = (a + b) / 2
        v = _poly_eval(p, m)
        if v == 0:
            return m, m
        if (v > 0) == plo_pos:
            a = m
        else:
            b = m
    return a, b


# ---------------------------------------------------------------- geometry
def _half_extent(n, c, s):
    """support h(n) of the unit square with axes u=(c,s), v=(-s,c): (|n.u| + |n.v|)/2."""
    nx, ny = n
    return (abs(nx * c + ny * s) + abs(-nx * s + ny * c)) / 2


def check_squares(L, sq):
    """sq: list of (x, y, c, s) Fractions. Returns dict (exact values as Fractions)."""
    if len(sq) != 17:
        return {'geometry': 'REJECT', 'reason': 'need 17 squares'}
    for i, (x, y, c, s) in enumerate(sq):
        if c * c + s * s != 1:
            return {'geometry': 'REJECT', 'reason': 'square %d not a rotation' % i}
    if L <= 0:
        return {'geometry': 'REJECT', 'reason': 'L<=0'}
    wall = None
    wall_fail = None
    for i, (x, y, c, s) in enumerate(sq):
        for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            vx = x + (a * c - b * s) / 2
            vy = y + (a * s + b * c) / 2
            m = min(vx, vy, L - vx, L - vy)
            if wall is None or m < wall:
                wall = m
            if m < 0 and wall_fail is None:
                wall_fail = (i, a, b)
    pair = None
    pair_fail = None
    worst = None
    for i in range(17):
        xi, yi, ci, si = sq[i]
        for j in range(i + 1, 17):
            xj, yj, cj, sj = sq[j]
            dx, dy = xj - xi, yj - yi
            best = None
            for n in ((ci, si), (-si, ci), (cj, sj), (-sj, cj)):
                g = abs(n[0] * dx + n[1] * dy) - _half_extent(n, ci, si) - _half_extent(n, cj, sj)
                if best is None or g > best:
                    best = g
            if pair is None or best < pair:
                pair, worst = best, (i, j)
            if best < 0 and pair_fail is None:
                pair_fail = (i, j)
    ok = wall >= 0 and pair >= 0
    return {'geometry': 'PASS' if ok else 'FAIL', 'L': L, 'min_wall': wall, 'min_pair': pair,
            'worst_pair': worst, 'wall_fail': wall_fail, 'pair_fail': pair_fail}


def check_candidate_obj(d):
    L = rat(d['L'])
    sq = [tuple(rat(r[k]) for k in ('x', 'y', 'cos', 'sin')) for r in d['squares']]
    out = check_squares(L, sq)
    if out['geometry'] == 'PASS':
        out['cmpU'] = compare_U(L)
    return out


def main(argv):
    for a in argv:
        d = json.loads(Path(a).read_text(encoding='utf-8'))
        o = check_candidate_obj(d)
        print(json.dumps({'file': a, 'geometry': o['geometry'], 'L': str(o.get('L')),
                          'L_float': float(o['L']) if 'L' in o else None,
                          'min_wall': float(o['min_wall']) if o.get('min_wall') is not None else None,
                          'min_pair': float(o['min_pair']) if o.get('min_pair') is not None else None,
                          'cmpU': o.get('cmpU')}))


if __name__ == '__main__':
    main(sys.argv[1:])
