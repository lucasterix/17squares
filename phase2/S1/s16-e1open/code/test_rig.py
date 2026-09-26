import math, time, sys
from fractions import Fraction as F
import word, flp, rig, e1data
U_HI = F(4675530093604551, 10**15)
def fl(x): return float(x)
def test(model, th_deg, p7_deg, w, orth=None, target=U_HI):
    M = rig.MODELS[model]
    lo = {}; hi = {}
    for k in M['params']:
        if k == 'th': lo[k], hi[k] = th_deg[0], th_deg[1]
        elif k == 'p7': lo[k], hi[k] = p7_deg[0], p7_deg[1]
        else:
            s = (orth or {}).get(k, 0)
            lo[k], hi[k] = (-w, w) if s == 0 else ((F(0), w) if s > 0 else (-w, F(0)))
    p0 = {k: math.radians(fl((lo[k]+hi[k])/2)) for k in M['params']}
    pfull = {k: 0.0 for k in word.PARAMS}; pfull.update(p0)
    for bi, br in enumerate(word.branches(rig.model_pp(model))):
        t0 = time.process_time()
        res = flp.lp_at(br, pfull, links=M['links'], squares=M['squares'], merge=M['merge'])
        rows = flp.pick_basis(res['A'], res['r'], res)
        basis = [res['names'][i] for i in rows]
        t1 = time.process_time()
        ok, info = rig.node_test(model, br, basis, lo, hi, target)
        t2 = time.process_time()
        print(model, bi, 'LP %.6f' % (res['value']-e1data.U), 'ok', ok, 'tot-U %.3e gs0-U %.3e loss %.2e vpart %.2e pen %.2e' % (
            info.get('tot_lo', 0)-e1data.U, info.get('gs0',0)-e1data.U, info.get('loss',0), info.get('vpart',0), info.get('pen',0)),
            'neg', [n for n,_ in info.get('negrows',[])][:4], 'lp %.3fs test %.3fs' % (t1-t0, t2-t1), info.get('why',''))
th0 = F(501950410202322, 10**13)   # 50.1950410202322 deg (float approx, test only)
p70 = F(366237863834466, 10**13)
test('full', (th0-F(3), th0-F(2)), (p70-F(1,2), p70), F(1,20))
test('full', (th0-F(3), th0-F(2)), (p70-F(1,2), p70), F(1,20), orth={'r313':1,'r48':1})
test('chain', (th0+F(1), th0+F(2)), None, F(1,20), orth={'r38':1,'r80':1,'d2':1,'d6':1,'d14':1})
print('--- smaller boxes')
for dth, dp in [(F(1,8), F(1,8)), (F(1,32), F(1,32))]:
    test('full', (th0-F(2)-dth, th0-F(2)), (p70-F(1,4), p70-F(1,4)+dp), F(1,20), orth={'r313':1,'r48':1})
