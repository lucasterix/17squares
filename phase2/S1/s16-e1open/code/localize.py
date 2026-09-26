"""FLOAT: position localisation for the handover.  For parameter points p in N0 x W (random corners and
centre), and every branch, max/min of each core coordinate over the word LP feasible set with L <= U.
Reports max |xi - xi^E1| over the samples (upper bound only in the FLOAT sense)."""
import math, sys, random, json
import numpy as np
import word, flp, e1data
from fractions import Fraction as F
CORE = (0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16)
U = e1data.U
M_MERGE = ('b38', 'b80', 'b05', 'f26', 'f1112', 'f1116')
def box_extremes(p, br):
    ang = word.angles_from_params(p)
    rows = flp.float_rows(br, ang, merge=M_MERGE)
    A, r, names = flp.to_matrix(rows, word.NVARS)
    # add L <= U
    A2 = np.vstack([A, np.eye(word.NVARS)[-1]]); r2 = np.append(r, U)
    vi = word.var_index()
    out = {}
    for q in CORE:
        for c, idx in (('x', vi[(q, 'x')]), ('y', vi[(q, 'y')])):
            ref = e1data.SQ[q][0 if c == 'x' else 1]
            vals = []
            for sgn in (1, -1):
                obj = np.zeros(word.NVARS); obj[idx] = -sgn   # minimise -sgn*xi  -> max sgn*xi
                res = flp.solve_lp(A2, r2, obj=obj, want_basis=False)
                if res['status'] != 'optimal':
                    return None
                vals.append(-res['value'] - sgn*ref)
            out['%s%d' % (c, q)] = max(vals)
    return out
def run(th_lo, th_hi, p_lo, p_hi, w, nsamp, seed=1):
    rnd = random.Random(seed)
    worst = {}; nfeas = 0
    for s in range(nsamp):
        p = {k: 0.0 for k in word.PARAMS}
        p['th'] = math.radians(rnd.uniform(th_lo, th_hi)); p['p7'] = math.radians(rnd.uniform(p_lo, p_hi))
        for k in word.PARAMS:
            if k not in ('th', 'p7'):
                p[k] = math.radians(rnd.choice((-w, 0, w)))
        for br in word.branches(('b313', 'b48')):
            ex = box_extremes(p, br)
            if ex is None: continue
            nfeas += 1
            for k, v in ex.items():
                worst[k] = max(worst.get(k, -1), v)
    return nfeas, worst
if __name__ == '__main__':
    th0 = math.degrees(e1data.TH0); p70 = math.degrees(e1data.PHI7)
    for name, (a, b, c, d) in {'N0b': (49.84375, 50.546875, 36.078125, 37.171875),
                                'N0a': (48.796875, 50.546875, 35.03125, 38.21875)}.items():
        nf, worst = run(a, b, c, d, 0.1, int(sys.argv[1]) if len(sys.argv) > 1 else 40)
        top = sorted(worst.items(), key=lambda t: -t[1])[:6]
        print(name, 'feasible (point,branch) samples', nf, 'max |dxi| %.5f' % (max(worst.values()) if worst else -1), top, flush=True)
def run_near(dth, dp, w, nsamp, seed=2):
    rnd = random.Random(seed)
    worst = {}; nfeas = 0
    for s in range(nsamp):
        p = {k: 0.0 for k in word.PARAMS}
        p['th'] = e1data.TH0 + math.radians(rnd.uniform(-dth, dth)); p['p7'] = e1data.PHI7 + math.radians(rnd.uniform(-dp/4, dp))
        for k in word.PARAMS:
            if k not in ('th', 'p7'):
                p[k] = math.radians(rnd.uniform(-w, w))
        for br in word.branches(('b313', 'b48')):
            ex = box_extremes(p, br)
            if ex is None: continue
            nfeas += 1
            for k, v in ex.items():
                worst[k] = max(worst.get(k, -1), v)
    return nfeas, worst
