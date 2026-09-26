"""FLOAT: loss rates for a model (vmode, merge set): per parameter, worst over branches of the touched
non-merged parallel pairs, at +h and -h."""
import math, json, sys, time
import word, flp, e1data
U = e1data.U; T0 = e1data.TH0; P0 = e1data.PHI7
DEV = [k for k in word.PARAMS if k not in ('th', 'p7')]
def touched_pp(k, merge):
    p = {q: 0.0 for q in word.PARAMS}; p[k] = 1.0
    ang1 = word.angles_from_params(p)
    return [j for j in word.PP if j not in merge and ang1[word.LINKS[j][1]] != ang1[word.LINKS[j][0]]]
def val(p, br, vmode, merge):
    res = flp.lp_at(br, p, vmode=vmode, merge=merge)
    return res['value'] if res['status'] == 'optimal' else math.inf
def rates(dth, dp, vmode, merge, H=math.radians(0.1)):
    p = e1data.base_params(); p['th'] = T0 + math.radians(dth); p['p7'] = P0 + math.radians(dp)
    g0 = val(p, {}, vmode, merge)
    out = {}
    for k in DEV:
        pps = touched_pp(k, merge)
        worst = [-math.inf, -math.inf]
        for br in (word.branches(tuple(pps)) if pps else [dict()]):
            for t, sgn in enumerate((1, -1)):
                q = dict(p); q[k] = sgn*H
                worst[t] = max(worst[t], -(val(q, br, vmode, merge) - g0)/H)
        out[k] = worst
    return g0 - U, out
if __name__ == '__main__':
    vmode = sys.argv[1]; merge = tuple(sys.argv[2].split(',')) if sys.argv[2] != '-' else ()
    pts = [(-5, -0.571), (-1, -0.186), (0, 1.72), (0, 3), (0, -1.72), (0.5, 0), (2, 0)]
    for dth, dp in pts:
        m, r = rates(dth, dp, vmode, merge)
        tot = sum(max(0, max(v)) for v in r.values())
        print('(%+.1f,%+.2f) %s merge=%d margin %.6f sum %.4f/rad win %.3f deg | %s' % (dth, dp, vmode, len(merge), m, tot,
              math.degrees(m/tot) if tot > 0 else 99, ' '.join('%s:%+.3f/%+.3f' % (k, v[0], v[1]) for k, v in r.items() if max(v) > 0.003)), flush=True)
