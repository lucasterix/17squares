import time, math, pickle, numpy as np
from fractions import Fraction as F
from kopt import scaled_system
from interval_lp import make_intervals
from interval_class_lp import IntervalClassLP
from anchor_lp import box_lines
from sweep import sweep_multi, add_sentinel
T = float(F(4675530093604551, 10**15))
osys, orbs = scaled_system(T)
d = pickle.load(open('dual_c0f12.pkl', 'rb'))
w = d['w']; W = {o: float(w[o]) for o in range(len(w)) if w[o] > 0}
print('nonzero weights', len(W))
ivs = make_intervals(0, F(20711, 50000), F(1, 6000))
iv = ivs[700]; th = 2 * math.atan(float(iv['t'])); b = float(iv['B']) / 2; r = float(iv['r'])
for box in [(0.8, T - 0.8, 0.8, T - 0.8), (1.2, T - 1.2, 0, 0.8), (0.8, 1.2, 0, 0.8)]:
    t0 = time.time()
    for _ in range(5):
        u0, u1, v0, v1, ww = osys.fs.boxes(th, b, W)
    t1 = time.time()
    ll = box_lines(T, th, r, box)
    lo_a, lo_b, hi_a, hi_b, culo, cuhi = ll
    c, s = math.cos(th), math.sin(th)
    xl, xh, yl, yh = max(r, box[0]), min(T - r, box[1]), max(r, box[2]), min(T - r, box[3])
    cx = np.array([xl, xh, xl, xh]); cy = np.array([yl, yl, yh, yh])
    cu = c * cx + s * cy; cv = -s * cx + c * cy
    keep = (u1 >= cu.min() - 1e-9) & (u0 <= cu.max() + 1e-9) & (v1 >= cv.min() - 1e-9) & (v0 <= cv.max() + 1e-9)
    for tag, sel in (('all', np.ones(len(u0), bool)), ('filtered', keep)):
        a0, a1, b0, b1, wk = add_sentinel(u0[sel], u1[sel], v0[sel], v1[sel], ww[sel], culo, cuhi)
        vc = np.unique(np.concatenate([b0, b1, [-1e9, 1e9]]))
        t2 = time.time()
        for _ in range(5):
            vals, cus, cvs, cb = sweep_multi(a0, a1, b0, b1, wk, vc, culo, cuhi, lo_a, lo_b, hi_a, hi_b, len(lo_a), 1e300, 1, 0.05)
        t3 = time.time()
        print(box, tag, 'rects', int(sel.sum()), 'boxes %.3fs' % ((t1 - t0) / 5), 'sweep %.3fs' % ((t3 - t2) / 5), 'min', min(vals))
