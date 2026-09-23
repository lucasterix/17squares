"""Exact rational export of a numerical configuration (CANDIDATE_FORMAT.md) + exact residuals.

Replay:
  python exact_export.py <numerical.json> <out_candidate.json> [--tden 10**12] [--margin 1e-15]
Input: JSON with "L" and "squares": [{"x","y","theta"}] (decimal strings, radians)
       (the "config" object written by branches.js), or a file containing such an object
       under the key "config".
Output: CANDIDATE_FORMAT JSON (L, 17 x {x,y,cos,sin} as rational strings) plus a sidecar
        <out>.export_log.json with the exact minimum wall/pair residuals and the inflation
        factor used.

Construction (exact): t_i = rational approximation of tan(theta_i/2) (limit_denominator),
c=(1-t^2)/(1+t^2), s=2t/(1+t^2) so c^2+s^2=1 exactly; centres = exact rationals of the
17-digit decimals; L likewise.  Then exact residuals are computed with Fractions (same
formulas as the master verifier).  If min residual < margin, all centres and L are scaled
by a rational kappa>1 about the origin (this increases every wall margin by (kappa-1)*a
and every pair gap along the separating face by (kappa-1)*n.(a_j-a_o) > 0) and the check
is repeated.  The master verifier (inputs/verify_rational_packing.py) is the authority.
"""
import json, math, sys
from fractions import Fraction as F


def rat_angle(theta, tden):
    t = math.tan(theta / 2.0)
    T = F(t).limit_denominator(tden)
    c = (1 - T * T) / (1 + T * T)
    s = 2 * T / (1 + T * T)
    return c, s, T


def verts(q):
    x, y, c, s = q
    return [(x + (a * c - b * s) / 2, y + (a * s + b * c) / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def residuals(L, qs):
    P = [verts(q) for q in qs]
    wmin = None
    for Pi in P:
        for (x, y) in Pi:
            m = min(x, y, L - x, L - y)
            wmin = m if wmin is None else min(wmin, m)
    pmin = None
    worst = None
    for i in range(17):
        for j in range(i + 1, 17):
            best = None
            for owner in (i, j):
                c, s = qs[owner][2:]
                for nx, ny in ((c, s), (-s, c)):
                    a = [nx * x + ny * y for x, y in P[i]]
                    b = [nx * x + ny * y for x, y in P[j]]
                    gap = max(min(b) - max(a), min(a) - max(b))
                    best = gap if best is None else max(best, gap)
            if pmin is None or best < pmin:
                pmin, worst = best, (i, j)
    return wmin, pmin, worst


def export(cfg, tden=10**12, margin=F(1, 10**15)):
    L = F(cfg['L'])
    qs = []
    for sq in cfg['squares']:
        th = float(sq['theta'])
        c, s, T = rat_angle(th, tden)
        qs.append((F(sq['x']), F(sq['y']), c, s))
    kappa = F(1)
    log = []
    for it in range(40):
        w, p, worst = residuals(L, qs)
        log.append({'iter': it, 'L': str(L), 'L_float': float(L), 'min_wall': float(w), 'min_pair': float(p), 'worst_pair': worst})
        v = min(w, p)
        if v >= margin:
            break
        k = 1 + (margin - v) * 3
        k = F(k).limit_denominator(10**18) if k.denominator > 10**18 else k
        if k <= 1:
            k = 1 + margin
        kappa *= k
        qs = [(q[0] * k, q[1] * k, q[2], q[3]) for q in qs]
        L = L * k
    else:
        raise RuntimeError('inflation did not converge')
    cand = {'L': str(L), 'squares': [{'x': str(q[0]), 'y': str(q[1]), 'cos': str(q[2]), 'sin': str(q[3])} for q in qs]}
    return cand, {'kappa': str(kappa), 'kappa_minus_1_float': float(kappa - 1), 'log': log,
                  'final_min_wall': str(w), 'final_min_pair': str(p), 'L_exact': str(L), 'L_float': float(L), 'tan_half_denominator_limit': tden}


def main():
    src, out = sys.argv[1], sys.argv[2]
    tden = 10**12
    margin = F(1, 10**15)
    if '--tden' in sys.argv:
        a = sys.argv[sys.argv.index('--tden') + 1]
        tden = int(a.split('**')[0]) ** int(a.split('**')[1]) if '**' in a else int(a)
    if '--margin' in sys.argv:
        margin = F(sys.argv[sys.argv.index('--margin') + 1])
    d = json.load(open(src))
    cfg = d['config'] if 'config' in d else d
    cand, log = export(cfg, tden, margin)
    log['source'] = src
    with open(out, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(cand, fh, indent=1)
    with open(out + '.export_log.json', 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(log, fh, indent=1)
    print(json.dumps({k: v for k, v in log.items() if k != 'log'}, indent=1))


if __name__ == '__main__':
    main()
