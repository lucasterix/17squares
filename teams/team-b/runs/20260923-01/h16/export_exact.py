"""Export a float discovery configuration (campaign JSON 'best') to exact rational data and
check it with h16_exact.py (exact Fraction arithmetic).

Rotation: rational half-angle tangent tau ~ tan(theta/2) (limit_denominator), so that
cos = (1-tau^2)/(1+tau^2), sin = 2 tau/(1+tau^2) satisfy cos^2 + sin^2 = 1 exactly.
Centres: rational approximations, then all centres (squares and disk/box) scaled by (1+eps)
and L := ceil-rational of (1+eps) * L_float + eps; eps doubled until the exact check passes.
Narrow squares keep |tau| <= 1/13 < tan(t_W/2) (so width <= W exactly; checked).

usage: python export_exact.py <campaign.json> <out_exact.json>
"""
import json
import math
import sys
import os
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h16_exact as HX  # noqa: E402


def export(campaign_path, out_path, eps0=F(1, 10**7)):
    d = json.load(open(campaign_path, encoding='utf-8'))
    b = d['best']
    Lf = F(b['L'])
    sqs = []
    for q in b['squares']:
        th = float(q['theta'])
        tau = F(math.tan(th / 2)).limit_denominator(10**7)
        sqs.append((F(q['x']).limit_denominator(10**9), F(q['y']).limit_denominator(10**9), tau, q.get('wide', False)))
    extra = None
    if 'disk' in b:
        extra = (F(b['disk']['x']).limit_denominator(10**9), F(b['disk']['y']).limit_denominator(10**9))
    eps = eps0
    for _ in range(30):
        f = 1 + eps
        L = (f * Lf + eps).limit_denominator(10**6)
        if L < f * Lf + eps / 2:
            L = f * Lf + eps
        S = [HX.from_tau(tau, x * f, y * f) for x, y, tau, wd in sqs]
        if extra is not None:
            r = HX.check_disk_config(L, S, (extra[0] * f, extra[1] * f))
            ok = r['ok']
        else:
            r = HX.check_packing(L, S)
            ok = r['ok']
        if ok:
            out = {'note': 'exact rational export of ' + os.path.basename(campaign_path) +
                   ' (float discovery, scaled by 1+eps); verified by h16_exact.py',
                   'L': str(L), 'eps': str(eps),
                   'squares': [{'x': str(x * f), 'y': str(y * f), 'tau': str(tau)} for x, y, tau, wd in sqs]}
            if extra is not None:
                out['disk'] = {'x': str(extra[0] * f), 'y': str(extra[1] * f), 'r': '1/2'}
            with open(out_path, 'w', encoding='utf-8', newline='\n') as fh:
                json.dump(out, fh, indent=1)
            return L, eps, r
        eps *= 2
    raise SystemExit('export failed')


if __name__ == '__main__':
    L, eps, r = export(sys.argv[1], sys.argv[2])
    print('exported L =', L, '~', float(L), 'eps =', eps)
    print({k: v for k, v in r.items() if k != 'overlapping_pairs'})
    print('EXPORT OK')
