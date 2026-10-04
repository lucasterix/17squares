"""Independent exact checker for rational 17-square candidates (cons-check-cons-sym).

Written by the checker without importing producer or master code.
Exact arithmetic only (fractions.Fraction); no tolerance, no floats in decisions.

Geometry (closed unit squares, boundary contact allowed, interiors disjoint):
  square k: centre a_k=(x_k,y_k), orthonormal frame u_k=(c_k,s_k), v_k=(-s_k,c_k),
  requires c_k^2+s_k^2 == 1 exactly (so u_k, v_k are exact unit vectors).
  Containment in [0,L]^2: projection of square k on e_x is
     [x_k - h_k, x_k + h_k] with h_k = (|c_k|+|s_k|)/2, same on e_y
  (support function of a centred square with half-edge 1/2). Checked as
  x_k-h_k>=0, L-x_k-h_k>=0, y_k-h_k>=0, L-y_k-h_k>=0. Cross-check: all
  4 vertices a_k +/- u_k/2 +/- v_k/2 inside [0,L]^2 (same numbers).
  Pairs: for each axis n in {u_i,v_i,u_j,v_j} (unit vectors), the projection
  intervals are centred at n.a_i, n.a_j with half-widths
     w_k(n) = (|n.u_k| + |n.v_k|)/2;
  gap(n) = |n.(a_j-a_i)| - w_i(n) - w_j(n). Interiors are disjoint iff
  max_n gap(n) >= 0 (separating-axis theorem for two convex polygons: the
  edge normals of both polygons suffice; weak separation allows touching).

Comparison with U: U is the unique root of P_L (degree 18, coefficients read
from archive/legacy_workspace/root_exact3.py, cross-checked with
inputs/reference_U.json) in (9351/2000, 11689/2500). Checked here with an own
Sturm sequence (exactly one distinct real root in the open interval) and a
sign change P(lo)*P(hi)<0; then for lo<L<hi: L>U iff sign P(L)==sign P(hi).

Usage: python check_exact.py CANDIDATE.json [...]
Prints one JSON object per candidate; exit 0 iff all parsed and all feasible.
"""
import hashlib
import json
import re
import sys
from fractions import Fraction as Q
from pathlib import Path

REPO = Path(__file__).resolve().parents[5]
RAT = re.compile(r'-?[0-9]+(/[0-9]+)?')


def rat(v):
    if isinstance(v, bool):
        raise ValueError('bool not allowed')
    if isinstance(v, int):
        return Q(v)
    if not isinstance(v, str) or not RAT.fullmatch(v):
        raise ValueError('not an exact rational string: %r' % (v,))
    if '/' in v and int(v.split('/')[1]) == 0:
        raise ValueError('zero denominator')
    return Q(v)


# ---------- reference polynomial ----------
def load_poly():
    src = (REPO / 'archive/legacy_workspace/root_exact3.py').read_text(encoding='utf-8')
    m = re.search(r'PL_c\s*=\s*\[([^\]]*)\]', src)
    coeffs = [int(t) for t in m.group(1).replace('\n', ' ').split(',') if t.strip()]
    ref = json.loads((Path(__file__).resolve().parent / 'inputs/reference_U.json').read_text(encoding='utf-8'))
    assert coeffs == [int(c) for c in ref['coefficients_descending']], 'poly mismatch'
    assert len(coeffs) == 19
    return [Q(c) for c in coeffs]  # descending


def peval(p, x):  # descending coefficients, Horner
    r = Q(0)
    for c in p:
        r = r * x + c
    return r


def pderiv(p):
    n = len(p) - 1
    return [c * (n - i) for i, c in enumerate(p[:-1])]


def prem(a, b):  # remainder of a by b, descending coefficient lists
    a = list(a)
    while len(a) >= len(b) and any(a):
        if a[0] == 0:
            a.pop(0)
            continue
        f = a[0] / b[0]
        for i in range(len(b)):
            a[i] -= f * b[i]
        a.pop(0)
    while a and a[0] == 0:
        a.pop(0)
    return a


def sturm_chain(p):
    ch = [p, pderiv(p)]
    while True:
        r = prem(ch[-2], ch[-1])
        if not r:
            break
        ch.append([-c for c in r])
    return ch


def sign_changes(ch, x):
    s = [peval(q, x) for q in ch]
    s = [v for v in s if v != 0]
    return sum(1 for a, b in zip(s, s[1:]) if (a > 0) != (b > 0))


LO, HI = Q(9351, 2000), Q(11689, 2500)
_P = None


def reference():
    global _P
    if _P is None:
        p = load_poly()
        ch = sturm_chain(p)
        plo, phi = peval(p, LO), peval(p, HI)
        assert plo != 0 and phi != 0 and (plo > 0) != (phi > 0), 'no sign change'
        nroots = sign_changes(ch, LO) - sign_changes(ch, HI)
        assert nroots == 1, 'root count %d' % nroots
        _P = (p, phi > 0)
    return _P


def compare_U(L):
    p, hipos = reference()
    if L <= LO:
        return 'less'
    if L >= HI:
        return 'greater'
    v = peval(p, L)
    if v == 0:
        return 'equal'
    return 'greater' if (v > 0) == hipos else 'less'


def U_interval(bits=200):
    """Bisection enclosure of U (for decimal reporting only)."""
    p, hipos = reference()
    lo, hi = LO, HI
    for _ in range(bits):
        m = (lo + hi) / 2
        v = peval(p, m)
        if v == 0:
            return m, m
        if (v > 0) == hipos:
            hi = m
        else:
            lo = m
    return lo, hi


# ---------- geometry ----------
def check(data):
    L = rat(data['L'])
    sq = data['squares']
    if not isinstance(sq, list) or len(sq) != 17:
        raise ValueError('need exactly 17 squares')
    S = []
    for k, r in enumerate(sq):
        x, y, c, s = (rat(r[key]) for key in ('x', 'y', 'cos', 'sin'))
        if c * c + s * s != 1:
            raise ValueError('square %d: cos^2+sin^2 != 1' % k)
        S.append((x, y, c, s))
    # containment
    wall_min = None
    wall_arg = None
    for k, (x, y, c, s) in enumerate(S):
        h = (abs(c) + abs(s)) / 2
        m = min(x - h, y - h, L - x - h, L - y - h)
        # vertex cross-check
        vm = None
        for e in (-1, 1):
            for d in (-1, 1):
                px = x + (e * c - d * s) / 2
                py = y + (e * s + d * c) / 2
                t = min(px, py, L - px, L - py)
                vm = t if vm is None else min(vm, t)
        assert vm == m, 'containment cross-check mismatch at square %d' % k
        if wall_min is None or m < wall_min:
            wall_min, wall_arg = m, k
    # pairs
    pair_min = None
    pair_arg = None
    for i in range(17):
        xi, yi, ci, si = S[i]
        for j in range(i + 1, 17):
            xj, yj, cj, sj = S[j]
            dx, dy = xj - xi, yj - yi
            best = None
            for (nx, ny) in ((ci, si), (-si, ci), (cj, sj), (-sj, cj)):
                wi = (abs(nx * ci + ny * si) + abs(-nx * si + ny * ci)) / 2
                wj = (abs(nx * cj + ny * sj) + abs(-nx * sj + ny * cj)) / 2
                g = abs(nx * dx + ny * dy) - wi - wj
                if best is None or g > best:
                    best = g
            if pair_min is None or best < pair_min:
                pair_min, pair_arg = best, (i, j)
    feasible = wall_min >= 0 and pair_min >= 0
    return {
        'L': str(L), 'L_decimal': dec(L, 18),
        'feasible': feasible,
        'min_wall_margin': dec(wall_min, 20), 'min_wall_square': wall_arg,
        'min_pair_best_gap': dec(pair_min, 20), 'min_pair': list(pair_arg),
        'min_wall_margin_exact_positive': wall_min > 0,
        'min_pair_gap_exact_positive': pair_min > 0,
        'comparison_to_U': compare_U(L),
    }


def dec(q, n):
    """Exact decimal truncation toward -inf of rational q to n places (string)."""
    s = '-' if q < 0 else ''
    a = abs(q)
    ip = a.numerator // a.denominator
    fr = a - ip
    digits = (fr * 10 ** n).numerator // (fr * 10 ** n).denominator
    return '%s%d.%0*d' % (s, ip, n, digits)


def main(argv):
    ok = True
    lo, hi = U_interval()
    for path in argv:
        raw = Path(path).read_bytes()
        out = {'file': path.replace('\\', '/'), 'sha256': hashlib.sha256(raw).hexdigest(),
               'crlf': b'\r\n' in raw}
        try:
            out.update(check(json.loads(raw)))
            Lq = rat(json.loads(raw)['L'])
            out['L_minus_U_enclosure'] = [dec(Lq - hi, 20), dec(Lq - lo, 20)]
            ok = ok and out['feasible']
        except (ValueError, KeyError, TypeError, AssertionError) as e:
            out['error'] = repr(e)
            ok = False
        print(json.dumps(out))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
