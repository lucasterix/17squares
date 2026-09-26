"""FLOAT probe (not load-bearing): min over box corners of G_pocket / G_chain for larger windows w, as a function of b,
to decide whether a window > 0.1 deg is certifiable and where the handover should be.  Usage: probe_window.py w"""
import os, sys, math, itertools
w = float(sys.argv[1])
os.environ['S42_KAPPA_BB'] = str(math.sin(w*math.pi/180)*1.0001)
os.environ['S42_KAPPA_FF'] = str(math.sin(2*w*math.pi/180)*1.0001)
sys.path.insert(0, '.')
import geom, flp
D2R = math.pi/180
U = 4.675530093604550951634
def cmin(sub, b):
    params = geom.SUB[sub]['params']; best = math.inf
    for signs in itertools.product((-1, 1), repeat=len(params) - 1):
        p = dict(zip(params, [b] + [s*w for s in signs]))
        for bi in range(2**len(geom.SUB[sub]['pp'])):
            r = flp.lp_at(sub, geom.branch_of_index(sub, bi), {k: v*D2R for k, v in p.items()})
            if r['value'] is not None: best = min(best, r['value'])
    return best
for b in [float(x) for x in sys.argv[2:]]:
    print('w=%.3f b=%.2f  pocket %+.2e  chain %+.2e' % (w, b, cmin('pocket', b) - U, cmin('chain', b) - U), flush=True)
