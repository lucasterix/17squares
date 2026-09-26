import sys, math, time
from fractions import Fraction as F
sys.path.insert(0, '.')
import geom, flp, rig
D2R = math.pi/180
U_HI = F(4675530093604551, 10**15)
MU = F(2, 10**5)
T = U_HI + MU
W = F(1, 10)

def test(sub, blo, bhi, signs, verbose=True):
    params = geom.SUB[sub]['params']
    lo = {'b': F(blo)}; hi = {'b': F(bhi)}
    for nm, s in zip(params[1:], signs):
        lo[nm], hi[nm] = (F(0), W) if s > 0 else (-W, F(0))
    p0 = {nm: float((lo[nm]+hi[nm])/2)*D2R for nm in params}
    out = []
    for bi in range(2**len(geom.SUB[sub]['pp'])):
        br = geom.branch_of_index(sub, bi)
        t0 = time.process_time()
        res = flp.lp_at(sub, br, p0)
        rows = flp.pick_basis(res['A'], res['r'], res)
        basis = [res['names'][i] for i in rows]
        t1 = time.process_time()
        ok, info = rig.node_test(sub, br, basis, lo, hi, T)
        t2 = time.process_time()
        out.append((bi, ok, res['value'], info['g0'], info['loss'], info['pen'], info['tot_lo'], t1-t0, t2-t1))
        if verbose:
            print('%s b=[%s,%s] br=%d ok=%s lp=%.8f g0=%.8f loss=%.2e pen=%.2e tot-U=%+.2e  tLP %.1fms tRIG %.1fms' % (
                sub, blo, bhi, bi, ok, res['value'], info['g0'], info['loss'], info['pen'], info['tot_lo'] - float(U_HI), 1e3*(t1-t0), 1e3*(t2-t1)))
            if not ok: print('    loss_k', ['%.1e' % x for x in info['loss_k']], 'neg', info['negrows'][:5])
    return out

test('pocket', 48, F(4825,100), [1]*7)
test('pocket', F(5025,100), F(505,10), [1]*7)
test('pocket', F(5025,100), F(505,10), [-1]*7)
test('chain', F(505,10), F(5075,100), [1]*5)
test('chain', F(505,10), F(5075,100), [-1]*5)
