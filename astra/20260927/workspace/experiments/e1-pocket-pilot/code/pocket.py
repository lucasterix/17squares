"""Pocket band test (second target): main certificates L > T := U_HI + 5e-6 on tiles of (theta, phi7) with stiff
window w, via the same pipeline (a tile is 'EMPTY' iff no packing of the type in it has L <= T)."""
import sys, json, time
from fractions import Fraction as F
import loc, rig
T = F(4675530093604551, 10**15) + F(5, 10**6)
loc.ULOC_Q = T; rig.LU_Q = T
from testloc import refvec
from prod import run_tile, ser
def box_abs(th_c, p7_c, a_th, a_p7, w):
    lo, hi = {}, {}
    for k in loc.PARAMS:
        if k == 'th': lo[k], hi[k] = th_c - a_th, th_c + a_th
        elif k == 'p7': lo[k], hi[k] = p7_c - a_p7, p7_c + a_p7
        else: lo[k], hi[k] = -w, w
    return lo, hi
import math
import numpy as np
import word, flp
def centre_ref(lo, hi):
    p = {k: math.radians(float((lo[k] + hi[k])/2)) for k in loc.PARAMS}
    ang = word.angles_from_params(p)
    best = None
    for br in word.branches(('b313', 'b48')):
        rows = flp.float_rows(br, ang, merge=loc.MERGE)
        A, r, names = flp.to_matrix(rows, word.NVARS)
        res = flp.solve_lp(A, r, want_basis=False)
        if res['status'] == 'optimal' and (best is None or res['value'] < best['value']): best = res
    x = best['x']
    return [F(round(float(v)*2**30), 2**30) for v in x], best['value']
if __name__ == '__main__':
    out = sys.argv[1]; specs = json.loads(sys.argv[2])   # [[th_c, p7_c, a_th, a_p7, w], ...] degrees (strings)
    fo = open(out, 'a')
    for sp in specs:
        th_c, p7_c, ath, ap7, w = [F(x) for x in sp]
        lo, hi = box_abs(th_c, p7_c, ath, ap7, w)
        t0 = time.time()
        ref, Lc = centre_ref(lo, hi)
        res = run_tile(lo, hi, ref, nr=8, ndesign=3)
        rec = ser(res, lo, hi, [str(th_c), str(p7_c), str(ath), str(ap7)], w); rec['ref'] = [str(v) for v in ref]
        rec['core_semantics'] = 'radius around the LP reference in ref; not the distance to E1'
        fo.write(json.dumps(rec) + '\n'); fo.flush()
        st = 'EMPTY' if res['empty'] else 'open radius_about_lp_ref %.4f (not E1 distance)' % float(res['core'])
        print('pocket', sp, 'LPcentre-U %.5f' % (Lc - loc.U), st, '%.0f s' % (time.time() - t0), flush=True)
