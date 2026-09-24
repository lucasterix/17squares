"""cons-check-cons-obst: independent exact checker (written by the checker, not the producer).

Checks exact rational candidates of the form {"L": r, "squares": [{"x","y","cos","sin"} x 17]}
with r an int or "p/q" string (floats rejected).  Unit squares, closed container [0,L]^2,
boundary contact allowed, interiors must be disjoint.

Method (exact Fractions throughout; floats only for display):
  * norm: cos^2 + sin^2 == 1 exactly, so u=(c,s), v=(-s,c) are orthonormal;
  * containment: the vertices are a + (e*u + d*v)/2, e,d in {-1,1}; their x range is
    x -/+ (|c|+|s|)/2 and y range y -/+ (|s|+|c|)/2, so all 68 vertices lie in [0,L]^2
    iff x-h>=0, x+h<=L, y-h>=0, y+h<=L with h=(|c|+|s|)/2 (checked for every square);
  * interiors: for each pair and each of the four edge normals n in {u_i,v_i,u_j,v_j},
    the projections are the closed intervals n.a_k -/+ (|n.u_k|+|n.v_k|)/2, so the weak
    separation gap on n is |n.(a_j-a_i)| - hw_i(n) - hw_j(n); interiors are disjoint iff
    some gap >= 0 (separating-axis criterion for two convex polygons, edge normals suffice).
  * comparison with U: the degree-18 polynomial p of reference_U.json and its interval
    (lo,hi).  Root uniqueness in (lo,hi) is established here by Descartes' rule of signs on
    q(x) = (1+x)^18 p((lo+hi x)/(1+x)) (exactly one sign variation => exactly one positive
    root of q => exactly one root of p in (lo,hi)); this is a different method from the
    verifier's Sturm sequence.  For L in (lo,hi): sign p(L) vs sign p(lo).

Usage: python own_exact_check.py OUT.jsonl FILE_OR_DIR [...]
Writes one JSON row per candidate file (sorted by path), newline='\n'.
"""
import hashlib
import json
import os
import re
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
RX = re.compile(r'-?\d+(?:/[1-9]\d*)?')


def rat(v):
    if type(v) is int:
        return F(v)
    if isinstance(v, str) and RX.fullmatch(v):
        return F(v)
    raise ValueError('non-rational entry %r' % (v,))


def load_ref():
    d = json.load(open(os.path.join(HERE, 'inputs', 'reference_U.json'), encoding='utf-8'))
    coef = [rat(c) for c in d['coefficients_descending']]  # descending
    lo, hi = (rat(x) for x in d['isolating_interval'])
    return coef, lo, hi


def peval(coef_desc, x):
    r = F(0)
    for c in coef_desc:
        r = r * x + c
    return r


def poly_mul(a, b):  # ascending coefficient lists
    out = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                out[i + j] += x * y
    return out


def poly_pow(a, k):
    out = [F(1)]
    for _ in range(k):
        out = poly_mul(out, a)
    return out


def descartes_unique(coef_desc, lo, hi):
    n = len(coef_desc) - 1
    asc = list(reversed(coef_desc))
    q = [F(0)] * (n + 1)
    for k, a in enumerate(asc):
        if a == 0:
            continue
        term = poly_mul(poly_pow([lo, hi], k), poly_pow([F(1), F(1)], n - k))
        for i, t in enumerate(term):
            q[i] += a * t
    signs = [1 if c > 0 else -1 for c in q if c != 0]
    var = sum(1 for s, t in zip(signs, signs[1:]) if s != t)
    return var


COEF, LO, HI = load_ref()
VAR = descartes_unique(COEF, LO, HI)
P_LO = peval(COEF, LO)
P_HI = peval(COEF, HI)
assert VAR == 1, 'Descartes count %d' % VAR
assert P_LO != 0 and P_HI != 0 and (P_LO > 0) != (P_HI > 0)


def cmp_U(L):
    if L <= LO:
        return 'less'
    if L >= HI:
        return 'greater'
    v = peval(COEF, L)
    if v == 0:
        return 'equal'
    return 'less' if (v > 0) == (P_LO > 0) else 'greater'


def U_float_bisect(bits=80):
    a, b = LO, HI
    for _ in range(bits):
        m = (a + b) / 2
        if (peval(COEF, m) > 0) == (P_LO > 0):
            a = m
        else:
            b = m
    return a, b


def check(data):
    L = rat(data['L'])
    sq = data['squares']
    if L <= 0 or len(sq) != 17:
        raise ValueError('need L>0 and 17 squares')
    Q = []
    for r in sq:
        x, y, c, s = (rat(r[k]) for k in ('x', 'y', 'cos', 'sin'))
        if c * c + s * s != 1:
            return {'norm_ok': False}
        Q.append((x, y, c, s))
    wall = None
    wall_arg = None
    for i, (x, y, c, s) in enumerate(Q):
        h = (abs(c) + abs(s)) / 2
        m = min(x - h, y - h, L - x - h, L - y - h)
        if wall is None or m < wall:
            wall, wall_arg = m, i
    pmin = None
    parg = None
    for i in range(17):
        xi, yi, ci, si = Q[i]
        for j in range(i + 1, 17):
            xj, yj, cj, sj = Q[j]
            dx, dy = xj - xi, yj - yi
            best = None
            for (nx, ny) in ((ci, si), (-si, ci), (cj, sj), (-sj, cj)):
                d = abs(nx * dx + ny * dy)
                hwi = (abs(nx * ci + ny * si) + abs(-nx * si + ny * ci)) / 2
                hwj = (abs(nx * cj + ny * sj) + abs(-nx * sj + ny * cj)) / 2
                g = d - hwi - hwj
                if best is None or g > best:
                    best = g
            if pmin is None or best < pmin:
                pmin, parg = best, (i, j)
    feas = wall >= 0 and pmin >= 0
    return {'norm_ok': True, 'L': str(L), 'L_float': float(L), 'min_wall': float(wall),
            'min_wall_sq': wall_arg, 'min_pair': float(pmin), 'worst_pair': list(parg),
            'wall_nonneg': wall >= 0, 'pair_nonneg': pmin >= 0, 'feasible': feas,
            'cmp_U': cmp_U(L)}


def main():
    out = sys.argv[1]
    files = []
    for a in sys.argv[2:]:
        if os.path.isdir(a):
            for f in sorted(os.listdir(a)):
                if f.endswith('_exact.json'):
                    files.append(os.path.join(a, f))
        else:
            files.append(a)
    with open(out, 'w', encoding='utf-8', newline='\n') as fo:
        for p in files:
            raw = open(p, 'rb').read()
            row = {'file': p.replace('\\', '/'), 'sha256': hashlib.sha256(raw).hexdigest()}
            try:
                row.update(check(json.loads(raw)))
            except (ValueError, KeyError, TypeError) as e:
                row['error'] = str(e)
            fo.write(json.dumps(row) + '\n')
    print('checked', len(files), 'files ->', out)


if __name__ == '__main__':
    if len(sys.argv) == 2 and sys.argv[1] == '--selftest':
        a, b = U_float_bisect()
        print('Descartes variations on (lo,hi):', VAR, ' U in [%r, %r]' % (float(a), float(b)))
        ctl = json.load(open(os.path.join(HERE, 'inputs', 'control_packing_at_V.json'), encoding='utf-8'))
        print('control at V:', json.dumps(check(ctl)))
    else:
        main()
