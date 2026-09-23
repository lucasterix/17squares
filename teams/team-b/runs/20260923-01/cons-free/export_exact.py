"""cons-free: exact rational reconstruction of a numerical (DISCOVERY) configuration.

Input : a decimal configuration {"L": str, "squares": [{"x","y","theta"}]} (17 squares),
        or a runner record containing such an object under "config".
Output: CANDIDATE_FORMAT.md JSON (rational L, x, y, cos, sin as "p/q" strings) plus a
        metadata JSON describing every step. Standard library only; exact Fractions.

Construction (all exact):
  1. t_i = rational approximation of tan(theta_i/2) (denominator <= DT); cos=(1-t^2)/(1+t^2),
     sin=2t/(1+t^2), so cos^2+sin^2=1 exactly and each square is an exact unit square.
  2. centres: rational approximations (denominator <= DC) of the decimal centres.
  3. exact residuals: m = min wall margin over 68 vertices; g = min over 136 pairs of the best
     separating gap over the 4 edge normals (gap = max(minB-maxA, minA-maxB)).
  4. uniform dilation about the origin by k >= 1: centres -> k*centres, L -> k*L.  Rotations are
     unchanged, so for every axis n and pair: gap' = k*gap + (k-1)*(h_i(n)+h_j(n)) >= k*gap+(k-1)
     (half-widths h >= 1/2), and every wall margin m' = k*m + (k-1)*h >= k*m + (k-1)/2.  Hence
     k >= max(1, (1+mu)/(1+g), (1/2+mu)/(1/2+m)) makes all margins >= mu.  k is rounded UP to a
     rational with denominator 10^K, then L is rounded UP (only enlarges right/top margins).
  5. everything is re-checked exactly (step 3 again); the master verifier is run separately.
Usage: python export_exact.py INPUT.json OUT_PREFIX [--mu 1e-12]
"""
import json
import math
import sys
from fractions import Fraction as F

DT = 10**9
DC = 10**12
KDEN = 10**15


def load(path):
    d = json.load(open(path, encoding='utf-8'))
    if 'config' in d:
        d = d['config']
    return d


def exact_squares(cfg):
    out = []
    for s in cfg['squares']:
        th = float(s['theta'])
        t = F(math.tan(th / 2)).limit_denominator(DT)
        c = (1 - t * t) / (1 + t * t)
        sn = 2 * t / (1 + t * t)
        x = F(s['x']).limit_denominator(DC)
        y = F(s['y']).limit_denominator(DC)
        out.append([x, y, c, sn, t])
    return out


def verts(q):
    x, y, c, s = q[:4]
    return [(x + (a * c - b * s) / 2, y + (a * s + b * c) / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def residuals(qs, L):
    P = [verts(q) for q in qs]
    m = None
    for V in P:
        for (x, y) in V:
            mm = min(x, y, L - x, L - y)
            m = mm if m is None else min(m, mm)
    g = None
    worst = None
    for i in range(len(qs)):
        for j in range(i + 1, len(qs)):
            best = None
            for o in (i, j):
                c, s = qs[o][2], qs[o][3]
                for nx, ny in ((c, s), (-s, c)):
                    a = [nx * x + ny * y for x, y in P[i]]
                    b = [nx * x + ny * y for x, y in P[j]]
                    gap = max(min(b) - max(a), min(a) - max(b))
                    if best is None or gap > best:
                        best = gap
            if g is None or best < g:
                g, worst = best, (i, j)
    return m, g, worst


def ceil_to(x, den):
    return F(-((-x.numerator * den) // x.denominator), den)


def main():
    args = sys.argv[1:]
    mu = F(1, 10**12)
    if '--mu' in args:
        k = args.index('--mu')
        mu = F(args[k + 1])
        del args[k:k + 2]
    src, prefix = args
    cfg = load(src)
    L0 = F(cfg['L'])
    qs = exact_squares(cfg)
    m0, g0, w0 = residuals(qs, L0)
    k = max(F(1), (1 + mu) / (1 + g0), (F(1, 2) + mu) / (F(1, 2) + m0))
    k = ceil_to(k, KDEN)
    qs2 = [[k * q[0], k * q[1], q[2], q[3], q[4]] for q in qs]
    L = ceil_to(k * L0, KDEN)
    m1, g1, w1 = residuals(qs2, L)
    assert m1 > 0 and g1 > 0, ('exact reconstruction not strictly feasible', m1, g1)
    cand = {'L': str(L), 'squares': [{'x': str(q[0]), 'y': str(q[1]), 'cos': str(q[2]), 'sin': str(q[3])} for q in qs2]}
    with open(prefix + '.json', 'w', encoding='utf-8', newline='\n') as f:
        json.dump(cand, f, indent=1)
        f.write('\n')
    meta = {'source': src, 'L_decimal_input': cfg['L'], 'DT': DT, 'DC': DC, 'mu': str(mu),
            'half_angle_t': [str(q[4]) for q in qs],
            'before_dilation': {'L': str(L0), 'min_wall_margin': float(m0), 'min_pair_gap': float(g0), 'worst_pair': w0},
            'dilation_k': str(k), 'dilation_k_float': float(k),
            'after': {'L': str(L), 'L_float': float(L), 'min_wall_margin': float(m1), 'min_pair_gap': float(g1), 'worst_pair': w1,
                      'min_wall_margin_exact': str(m1), 'min_pair_gap_exact': str(g1)},
            'note': 'Exact rational candidate reconstructed from floating DISCOVERY data; strictly feasible by exact recheck. '
                    'Master verifier output is recorded separately. No lower-bound implication.'}
    with open(prefix + '.meta.json', 'w', encoding='utf-8', newline='\n') as f:
        json.dump(meta, f, indent=1)
        f.write('\n')
    print(json.dumps({'L': meta['after']['L_float'], 'k': float(k), 'min_wall': float(m1), 'min_pair': float(g1),
                      'before': meta['before_dilation']}))


if __name__ == '__main__':
    main()
