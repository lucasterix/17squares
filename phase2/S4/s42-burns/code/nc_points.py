"""FLOAT: sub-LP values (branch-minimised) at candidate negative-control points."""
import sys, math
sys.path.insert(0, '.')
import geom, flp
D2R = math.pi/180
BB = 50.3681187724468378772369089402
U = 4.675530093604550951634
def G(sub, p):
    best = (math.inf, None)
    for bi in range(2**len(geom.SUB[sub]['pp'])):
        res = flp.lp_at(sub, geom.branch_of_index(sub, bi), {k: v*D2R for k, v in p.items()})
        if res['value'] is not None and res['value'] < best[0]:
            best = (res['value'], bi)
    return best
for sub, pts in [('pocket', [dict(b=BB, r6=0.6), dict(b=BB, r6=-0.6), dict(b=BB, r6=0.45), dict(b=BB, r6=0.3),
                             dict(b=50.45, r6=0.6), dict(b=50.5, r6=0.5), dict(b=BB)]),
                 ('chain', [dict(b=BB), dict(b=50.5), dict(b=50.5, r2=0.6), dict(b=50.5, r2=-0.6)])]:
    for p in pts:
        full = {k: 0.0 for k in geom.SUB[sub]['params']}; full.update(p)
        v, bi = G(sub, full)
        print(sub, p, 'G=%.9f  G-U=%+.3e  branch %s' % (v, v - U, bi))
