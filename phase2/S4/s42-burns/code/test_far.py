import sys, time
from fractions import Fraction as F
sys.path.insert(0, '.')
import geom, bb
W = F(1, 10)
for sub, blo, bhi in [('pocket', 44, 45), ('pocket', 40, 42), ('pocket', 30, 34), ('pocket', 10, 14), ('chain', 58, 59), ('chain', 60, 62), ('chain', 70, 74), ('chain', 80, 84)]:
    params = geom.SUB[sub]['params']
    lo = {'b': F(blo)}; hi = {'b': F(bhi)}
    for nm in params[1:]:
        lo[nm], hi[nm] = -W, W
    t0 = time.process_time()
    st, tree, stats = bb.certify_root(sub, lo, hi, bb.U_HI + bb.MU_P, max_nodes=3000)
    print(sub, blo, bhi, st, {k: stats[k] for k in ('nodes', 'leaves', 'tests', 'lps', 'max_depth', 'min_tot')}, 'cpu %.1f' % (time.process_time() - t0), flush=True)
