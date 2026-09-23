"""cons-class: exact rational reconstruction of a class-constrained numerical (DISCOVERY) packing,
with EXACT class-membership and side checks. Standard library only; exact Fractions throughout.

Adapted with attribution from teams/team-b/runs/20260923-01/cons-free/export_exact.py (worker cons-free).

Input : a runner record / exported config {"L", "tau", "squares": [{"x","y","theta","narrow"}]}
        (uses "config_slp" if present, else "config").
Output: PREFIX.json  (CANDIDATE_FORMAT.md: rational L, x, y, cos, sin)
        PREFIX.meta.json (all construction data and exact checks)

Construction (all exact after reading the decimals):
  1. half-angle tangent h_i: designated-narrow squares use h = sign(t)*floor(|tan(theta/2)|*DT)/DT
     (rounded TOWARD ZERO: |theta| does not increase, and the width |cos|+|sin| is increasing in
     |theta| on [0, pi/4], so rounding cannot push a narrow square out of its class); free squares
     use the folded angle in [-pi/4, pi/4) and the nearest fraction with denominator <= DT.
     cos = (1-h^2)/(1+h^2), sin = 2h/(1+h^2): cos^2+sin^2 = 1 exactly.
  2. centres: nearest fractions with denominator <= DC.
  3. exact residuals m (min wall margin, 68 vertices) and g (min over 136 pairs of the best
     separating gap over the 4 edge normals).
  4. uniform dilation about the origin by k >= 1 (angles unchanged, so class membership is
     unchanged): gap' = k*gap + (k-1)*(h_i(n)+h_j(n)) >= k*gap + (k-1) and m' >= k*m + (k-1)/2
     (support half-widths >= 1/2), so k >= max(1, (1+mu)/(1+g), (1/2+mu)/(1/2+m)) makes all
     margins >= mu. k is rounded UP to denominator KDEN; L is rounded UP to denominator KDEN.
  5. exact re-check of step 3; exact class check: for every designated-narrow square,
     |cos|+|sin| <= tau as Fractions; exact wide counts for W = 2289/2000 and M = 5479/5000;
     exact comparison of L with V = 11689/2500. The master verifier is run separately.
Usage: python exact_class.py INPUT.json OUT_PREFIX [--mu 1e-12] [--tau 2289/2000]
"""
import json
import math
import sys
from fractions import Fraction as F

DT = 10**9
DC = 10**12
KDEN = 10**15
W = F(2289, 2000)
M = F(5479, 5000)
V = F(11689, 2500)


def load(path):
    d = json.load(open(path, encoding='utf-8'))
    for key in ('config_slp', 'config'):
        if key in d:
            return d[key]
    return d


def fold(t):
    q = math.pi / 2
    return t - q * math.floor((t + math.pi / 4) / q)


def exact_squares(cfg):
    out = []
    for s in cfg['squares']:
        th = float(s['theta'])
        narrow = bool(s.get('narrow', False))
        if narrow:
            hf = math.tan(th / 2)
            h = F(math.floor(abs(hf) * DT), DT) * (1 if hf >= 0 else -1)
        else:
            h = F(math.tan(fold(th) / 2)).limit_denominator(DT)
        c = (1 - h * h) / (1 + h * h)
        sn = 2 * h / (1 + h * h)
        x = F(s['x']).limit_denominator(DC)
        y = F(s['y']).limit_denominator(DC)
        out.append([x, y, c, sn, h, narrow])
    return out


def verts(q):
    x, y, c, s = q[:4]
    return [(x + (a * c - b * s) / 2, y + (a * s + b * c) / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def residuals(qs, L):
    P = [verts(q) for q in qs]
    m = None
    for Vv in P:
        for (x, y) in Vv:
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
    tau = None
    if '--mu' in args:
        k = args.index('--mu')
        mu = F(args[k + 1])
        del args[k:k + 2]
    if '--tau' in args:
        k = args.index('--tau')
        tau = F(args[k + 1])
        del args[k:k + 2]
    src, prefix = args
    cfg = load(src)
    if tau is None:
        tf = float(cfg['tau'])
        tau = W if abs(tf - float(W)) < 1e-12 else (M if abs(tf - float(M)) < 1e-12 else None)
        if tau is None:
            raise SystemExit('tau not recognised; pass --tau p/q')
    L0 = F(cfg['L'])
    qs = exact_squares(cfg)
    m0, g0, w0 = residuals(qs, L0)
    k = max(F(1), (1 + mu) / (1 + g0), (F(1, 2) + mu) / (F(1, 2) + m0))
    k = ceil_to(k, KDEN)
    qs2 = [[k * q[0], k * q[1]] + q[2:] for q in qs]
    L = ceil_to(k * L0, KDEN)
    m1, g1, w1 = residuals(qs2, L)
    assert m1 > 0 and g1 > 0, ('exact reconstruction not strictly feasible', m1, g1)
    widths = [abs(q[2]) + abs(q[3]) for q in qs2]
    narrow_idx = [i for i, q in enumerate(qs2) if q[5]]
    class_ok = all(widths[i] <= tau for i in narrow_idx)
    assert class_ok, 'designated-narrow width exceeds tau (must not happen with toward-zero rounding)'
    cand = {'L': str(L), 'squares': [{'x': str(q[0]), 'y': str(q[1]), 'cos': str(q[2]), 'sin': str(q[3])} for q in qs2]}
    with open(prefix + '.json', 'w', encoding='utf-8', newline='\n') as f:
        json.dump(cand, f, indent=1)
        f.write('\n')
    meta = {
        'source': src, 'L_decimal_input': cfg['L'], 'DT': DT, 'DC': DC, 'KDEN': KDEN, 'mu': str(mu),
        'tau': str(tau), 'designated_narrow': narrow_idx, 'n_designated': len(narrow_idx),
        'half_angle_t': [str(q[4]) for q in qs2],
        'class_check_exact': {
            'all_designated_width_le_tau': class_ok,
            'max_designated_width_float': float(max((widths[i] for i in narrow_idx), default=F(0))),
            'min_slack_tau_minus_width_float': float(min((tau - widths[i] for i in narrow_idx), default=F(0))),
        },
        'wide_counts_exact': {'width_gt_W_2289_2000': sum(1 for w in widths if w > W),
                              'width_gt_M_5479_5000': sum(1 for w in widths if w > M)},
        'before_dilation': {'L': str(L0), 'min_wall_margin': float(m0), 'min_pair_gap': float(g0), 'worst_pair': w0},
        'dilation_k': str(k), 'dilation_k_float': float(k),
        'after': {'L': str(L), 'L_float': float(L), 'min_wall_margin_exact': str(m1), 'min_pair_gap_exact': str(g1),
                  'min_wall_margin': float(m1), 'min_pair_gap': float(g1), 'worst_pair': w1},
        'L_le_V_exact': L <= V, 'L_minus_V_float': float(L - V),
        'note': 'Exact rational candidate reconstructed from floating DISCOVERY data; strictly feasible by exact recheck; '
                'class membership checked exactly. Master verifier output recorded separately. No lower-bound implication. '
                'This worker is NOT an independent-of-E1 formulation.',
    }
    with open(prefix + '.meta.json', 'w', encoding='utf-8', newline='\n') as f:
        json.dump(meta, f, indent=1)
        f.write('\n')
    print(json.dumps({'L': float(L), 'L_le_V': L <= V, 'k': float(k), 'min_wall': float(m1), 'min_pair': float(g1),
                      'n_designated': len(narrow_idx), 'class_ok': class_ok, 'wide': meta['wide_counts_exact']}))


if __name__ == '__main__':
    main()
