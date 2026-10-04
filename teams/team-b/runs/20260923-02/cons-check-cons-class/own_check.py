"""cons-check-cons-class: independent exact checker (Python stdlib, Fractions only).

Written by the checker; imports nothing from the producer (cons-class) and
nothing from the master verifier.  Two formulations are computed and must
agree:
  (A) vertex form: all 68 vertices against the four closed walls; pair
      separation from vertex projections on the four edge normals;
  (B) support-radius form: the projection of square k on a unit axis n is
      the closed interval C_k.n +- r_k(n), r_k(n) = (|u_k.n| + |v_k.n|)/2;
      containment iff w_k/2 <= x_k <= L - w_k/2 and same for y
      (w_k = |c_k| + |s_k|); weak separation on n iff
      |(C_i - C_j).n| >= r_i(n) + r_j(n).
Boundary contact allowed, interiors disjoint (weak inequalities).
U comparison: own isolation of the unique root of the reference polynomial
in (lo, hi) via Descartes' rule of signs after the Moebius map
x = (lo + hi*y)/(1 + y) (exactly one sign variation => exactly one simple
root); then sign(p(L)) against sign(p(lo)).  No Sturm sequence, no floats.
"""
import hashlib
import json
import math
import re
import sys
from fractions import Fraction as Fr
from pathlib import Path

HERE = Path(__file__).resolve().parent
_RAT = re.compile(r'(-?)(\d+)(?:/(\d+))?')


def rat(v):
    if type(v) is int:
        return Fr(v)
    if not isinstance(v, str):
        raise ValueError('non-string/non-int value %r' % (v,))
    m = _RAT.fullmatch(v)
    if not m:
        raise ValueError('bad rational %r' % (v,))
    num = int(m.group(2))
    den = int(m.group(3)) if m.group(3) is not None else 1
    if den <= 0:
        raise ValueError('non-positive denominator %r' % (v,))
    r = Fr(num, den)
    return -r if m.group(1) else r


# ---------------------------------------------------------------- reference U
def _load_poly():
    d = json.loads((HERE / 'inputs' / 'reference_U.json').read_text(encoding='utf-8'))
    desc = [rat(c) for c in d['coefficients_descending']]
    lo, hi = (rat(t) for t in d['isolating_interval'])
    return desc, lo, hi


def peval(desc, x):
    acc = Fr(0)
    for c in desc:
        acc = acc * x + c
    return acc


def _polymul(a, b):  # ascending coefficients
    out = [Fr(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                out[i + j] += x * y
    return out


def _polypow(a, k):
    out = [Fr(1)]
    for _ in range(k):
        out = _polymul(out, a)
    return out


def descartes_moebius_variations(desc, lo, hi):
    d = len(desc) - 1
    asc = list(reversed(desc))
    total = [Fr(0)] * (d + 1)
    for k, a in enumerate(asc):
        if a == 0:
            continue
        term = _polymul(_polypow([lo, hi], k), _polypow([Fr(1), Fr(1)], d - k))
        for i, t in enumerate(term):
            total[i] += a * t
    signs = [1 if t > 0 else -1 for t in total if t != 0]
    return sum(1 for s, t in zip(signs, signs[1:]) if s != t)


_REF = None


def reference():
    global _REF
    if _REF is None:
        desc, lo, hi = _load_poly()
        if not lo < hi:
            raise ValueError('bad interval')
        plo, phi = peval(desc, lo), peval(desc, hi)
        if plo == 0 or phi == 0 or (plo > 0) == (phi > 0):
            raise ValueError('no sign change at interval ends')
        v = descartes_moebius_variations(desc, lo, hi)
        if v != 1:
            raise ValueError('Descartes variations %d != 1' % v)
        _REF = (desc, lo, hi, plo > 0)
    return _REF


def compare_U(L):
    desc, lo, hi, plo_pos = reference()
    if L <= lo:
        return 'less'
    if L >= hi:
        return 'greater'
    pL = peval(desc, L)
    if pL == 0:
        return 'equal'
    return 'less' if (pL > 0) == plo_pos else 'greater'


def U_bracket(bits=200):
    """Rational bracket [a,b] of U with b-a <= (hi-lo)/2^bits (bisection)."""
    desc, lo, hi, plo_pos = reference()
    a, b = lo, hi
    for _ in range(bits):
        m = (a + b) / 2
        pm = peval(desc, m)
        if pm == 0:
            return m, m
        if (pm > 0) == plo_pos:
            a = m
        else:
            b = m
    return a, b


# ---------------------------------------------------------------- geometry
def check_packing(data, taus=None):
    L = rat(data['L'])
    sq = data['squares']
    if L <= 0 or not isinstance(sq, list) or len(sq) != 17:
        raise ValueError('need L>0 and 17 squares')
    Q = []
    for row in sq:
        x, y, c, s = (rat(row[k]) for k in ('x', 'y', 'cos', 'sin'))
        if c * c + s * s != 1:
            raise ValueError('cos^2+sin^2 != 1 exactly')
        Q.append((x, y, c, s))
    res = {'L': str(L), 'L_float': float(L)}
    # (A) vertices
    wallA = None
    wall_fail = []
    verts = []
    for k, (x, y, c, s) in enumerate(Q):
        V = []
        for a in (1, -1):
            for b in (1, -1):
                vx = x + (a * c - b * s) / 2
                vy = y + (a * s + b * c) / 2
                V.append((vx, vy))
                for mgn in (vx, vy, L - vx, L - vy):
                    wallA = mgn if wallA is None else min(wallA, mgn)
                    if mgn < 0:
                        wall_fail.append(k)
        verts.append(V)
    # (B) half-width formula
    wallB = None
    for (x, y, c, s) in Q:
        h = (abs(c) + abs(s)) / 2
        for mgn in (x - h, L - x - h, y - h, L - y - h):
            wallB = mgn if wallB is None else min(wallB, mgn)
    if wallA != wallB:
        raise AssertionError('wall margin mismatch between formulations')
    res['vertices_checked'] = 4 * len(Q)
    res['min_wall_margin'] = str(wallA)
    res['min_wall_margin_float'] = float(wallA)
    # pairs
    worst = None
    fails = []
    for i in range(17):
        xi, yi, ci, si = Q[i]
        for j in range(i + 1, 17):
            xj, yj, cj, sj = Q[j]
            bestA = bestB = None
            for (nx, ny) in ((ci, si), (-si, ci), (cj, sj), (-sj, cj)):
                pa = [vx * nx + vy * ny for vx, vy in verts[i]]
                pb = [vx * nx + vy * ny for vx, vy in verts[j]]
                gA = max(min(pb) - max(pa), min(pa) - max(pb))
                ri = (abs(ci * nx + si * ny) + abs(-si * nx + ci * ny)) / 2
                rj = (abs(cj * nx + sj * ny) + abs(-sj * nx + cj * ny)) / 2
                gB = abs((xi - xj) * nx + (yi - yj) * ny) - ri - rj
                if gA != gB:
                    raise AssertionError('pair gap mismatch %d %d' % (i, j))
                bestA = gA if bestA is None else max(bestA, gA)
            if bestA < 0:
                fails.append([i, j, float(bestA)])
            if worst is None or bestA < worst[0]:
                worst = (bestA, i, j)
    res['pairs_checked'] = 136
    res['min_pair_gap'] = str(worst[0])
    res['min_pair_gap_float'] = float(worst[0])
    res['worst_pair'] = [worst[1], worst[2]]
    feasible = (wallA >= 0) and not fails
    res['feasible'] = feasible
    if not feasible:
        res['wall_fail_squares'] = sorted(set(wall_fail))
        res['overlap_pairs'] = fails[:20]
    res['vs_U'] = compare_U(L)
    V_ = Fr(11689, 2500)
    res['L_le_V'] = L <= V_
    widths = [abs(c) + abs(s) for (_, _, c, s) in Q]
    W, M = Fr(2289, 2000), Fr(5479, 5000)
    res['count_width_le_W'] = sum(1 for w in widths if w <= W)
    res['count_width_le_M'] = sum(1 for w in widths if w <= M)
    res['count_width_gt_W'] = 17 - res['count_width_le_W']
    res['count_width_gt_M'] = 17 - res['count_width_le_M']
    res['_widths'] = widths
    return res


def class_check(res, designated, tau):
    widths = res['_widths']
    bad = [k for k in designated if not widths[k] <= tau]
    slack = min((tau - widths[k] for k in designated), default=None)
    return {'tau': str(tau), 'n_designated': len(designated),
            'all_designated_le_tau': not bad, 'violators': bad,
            'min_slack_float': None if slack is None else float(slack)}


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


if __name__ == '__main__':
    for p in sys.argv[1:]:
        d = json.loads(Path(p).read_text(encoding='utf-8'))
        r = check_packing(d)
        r.pop('_widths')
        r['input_sha256'] = sha256(p)
        print(json.dumps(r, indent=1))
