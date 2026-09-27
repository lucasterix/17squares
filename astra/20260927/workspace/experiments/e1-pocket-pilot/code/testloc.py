import loc, word, numpy as np, time, math
from fractions import Fraction as F
def mkbox(eth, e7, w, c_th=None, c_p7=None):
    cth = F(round(loc.TH0_DEG*2**24), 2**24) if c_th is None else c_th
    cp7 = F(round(loc.P70_DEG*2**24), 2**24) if c_p7 is None else c_p7
    lo = {}; hi = {}
    for k in loc.PARAMS:
        if k == 'th': lo[k], hi[k] = cth - eth, cth + eth
        elif k == 'p7': lo[k], hi[k] = cp7 - e7, cp7 + e7
        else: lo[k], hi[k] = -w, w
    return lo, hi
def refvec():
    ref = [F(0)]*loc.NV
    for q in loc.SQ:
        ref[loc.VI[(q, 'x')]] = F(round(loc.e1data.SQ[q][0]*2**30), 2**30)
        ref[loc.VI[(q, 'y')]] = F(round(loc.e1data.SQ[q][1]*2**30), 2**30)
    ref[loc.IL] = F(round(loc.U*2**30), 2**30)
    # slider midpoints (float ranges at E1 angles)
    mid = {(2, 'x'): F(1, 2), (4, 'x'): F(3, 16), (4, 'y'): F(15, 64), (13, 'x'): F(-1, 16), (13, 'y'): F(-1, 16)}
    for (q, c), d in mid.items(): ref[loc.VI[(q, c)]] += d
    return ref
if __name__ == '__main__':
    ref = refvec()
    W = [F(3, 100)]*loc.NV
    for (q, c), v in {(2, 'x'): F(52, 100), (4, 'x'): F(34, 100), (4, 'y'): F(40, 100), (13, 'x'): F(34, 100), (13, 'y'): F(40, 100)}.items():
        W[loc.VI[(q, c)]] = v
    W[loc.IL] = F(0)
    for deg in (F(1, 10), F(1, 5)):
        lo, hi = mkbox(deg, deg, deg)
        for br in ({'b313': 1, 'b48': 0}, {'b313': 0, 'b48': 1}):
            for (q, c, s) in ((1, 'x', 1), (12, 'y', 1), (6, 'x', 1)):
                t0 = time.time()
                val, lam = loc.design(br, lo, hi, (loc.VI[(q, c)], s), np.array([float(v) for v in W]), np.array([float(v) for v in ref]))
                t1 = time.time()
                b, info = loc.rig_bound(br, lo, hi, (loc.VI[(q, c)], s), lam, W, ref)
                t2 = time.time()
                print(float(deg), br, q, c, s, 'design %.5f' % val, 'rig %.5f' % float(b.mid()), {k: round(v, 5) for k, v in info.items()}, 'nλ', len(lam), 't %.2f/%.2f' % (t1 - t0, t2 - t1))
