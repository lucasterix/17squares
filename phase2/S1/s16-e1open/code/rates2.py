"""FLOAT: per-direction, per-branch rates of the branch LP value, exact vs relaxed (V parts dropped).
Reports for each parameter k: worst (over branches of the touched parallel pairs) loss rate on +h and -h."""
import math, json, sys, time
import word, flp, e1data
U = e1data.U; T0 = e1data.TH0; P0 = e1data.PHI7
DEV = [k for k in word.PARAMS if k not in ('th', 'p7')]
def touched_pp(k):
    p = {q: 0.0 for q in word.PARAMS}; p[k] = 1.0
    ang1 = word.angles_from_params(p)
    return [j for j in word.PP if ang1[word.LINKS[j][1]] != ang1[word.LINKS[j][0]]]
def val(p, br, vmode):
    res = flp.lp_at(br, p, vmode=vmode)
    return res['value'] if res['status'] == 'optimal' else math.inf
H = math.radians(0.1)
vmode = sys.argv[1] if len(sys.argv) > 1 else 'relaxed'
pts = [('th0-5', -5, -0.571), ('th0-1', -1, -0.186), ('th0-0.5', -0.5, -0.098), ('th0,p7+1.72', 0, 1.72),
       ('th0,p7-1.72', 0, -1.72), ('th0+0.5', 0.5, 0.0), ('th0+2', 2, 0.0)]
out = {}
for name, dth, dp in pts:
    p = e1data.base_params(); p['th'] = T0 + math.radians(dth); p['p7'] = P0 + math.radians(dp)
    g0 = val(p, {}, vmode)
    rates = {}
    for k in DEV:
        pps = touched_pp(k)
        worst = [-math.inf, -math.inf]
        for br in (word.branches(tuple(pps)) if pps else [dict()]):
            for t, sgn in enumerate((1, -1)):
                q = dict(p); q[k] = sgn*H
                worst[t] = max(worst[t], -(val(q, br, vmode) - g0)/H)
        rates[k] = worst
    out[name] = dict(margin=g0-U, rates=rates)
    tot = sum(max(0, max(v)) for v in rates.values())
    print('%-12s [%s] margin %.6f  sum(max loss) %.4f/rad -> first-order window %.3f deg' % (name, vmode, g0-U, tot, math.degrees((g0-U)/tot) if tot > 0 else float('inf')))
    print('   ' + '  '.join('%s:%+.3f/%+.3f' % (k, v[0], v[1]) for k, v in rates.items() if max(abs(v[0]),abs(v[1]))>0.002), flush=True)
json.dump(out, open('../runs/rates2_%s.json' % vmode, 'w'), indent=1)
