"""FLOAT: per-direction loss rates of G (min over the branches of the perturbed parallel pair) at base points."""
import math, json, sys, time
import word, flp, e1data
U = e1data.U; T0 = e1data.TH0; P0 = e1data.PHI7
DEV = [k for k in word.PARAMS if k not in ('th', 'p7')]
# which parallel pairs a parameter touches
def touched_pp(k):
    ang0 = word.angles_from_params({q: 0.0 for q in word.PARAMS})
    p = {q: 0.0 for q in word.PARAMS}; p[k] = 1.0
    ang1 = word.angles_from_params(p)
    out = []
    for j in word.PP:
        A, B = word.LINKS[j][:2]
        if (ang1[B]-ang1[A]) != 0: out.append(j)
    return out
def Gmin(p, pps):
    best = math.inf
    for br in word.branches(tuple(pps)) if pps else [dict()]:
        res = flp.lp_at(br, p)
        if res['status'] == 'optimal': best = min(best, res['value'])
    return best
H = math.radians(float(sys.argv[1]) if len(sys.argv) > 1 else 0.1)
pts = [('th0-5', -5, -0.571), ('th0-2', -2, -0.334), ('th0-1', -1, -0.186), ('th0-0.5', -0.5, -0.098),
       ('th0,p7+1.72', 0, 1.72), ('th0,p7+3', 0, 3.0), ('th0,p7-1.72', 0, -1.72), ('th0+0.5', 0.5, 0.0), ('th0+1', 1, 0.0)]
out = {}
t0 = time.process_time()
for name, dth, dp in pts:
    p = e1data.base_params(); p['th'] = T0 + math.radians(dth); p['p7'] = P0 + math.radians(dp)
    g0 = Gmin(p, [])
    rates = {}
    for k in DEV:
        pps = touched_pp(k)
        r = []
        for sgn in (1, -1):
            q = dict(p); q[k] = sgn*H
            r.append(-(Gmin(q, pps) - g0)/H)
        rates[k] = r
    out[name] = dict(margin=g0-U, rates=rates)
    tot = sum(max(0, max(v)) for v in rates.values())
    print('%-12s margin %.6f  sum(max loss rate) %.4f/rad  -> uniform window ~ %.4f deg' % (name, g0-U, tot, math.degrees((g0-U)/tot) if tot>0 else float('inf')))
    print('   ' + '  '.join('%s:%+.3f/%+.3f' % (k, v[0], v[1]) for k, v in rates.items()), flush=True)
print('cpu %.1f' % (time.process_time()-t0))
json.dump(out, open('../runs/rates_h%s.json' % (sys.argv[1] if len(sys.argv)>1 else '0.1'), 'w'), indent=1)
