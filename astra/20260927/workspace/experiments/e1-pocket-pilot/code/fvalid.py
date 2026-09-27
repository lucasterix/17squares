"""FLOAT cross-check: random angle vectors in a certified tile (tree box), word LP (S1.6 full, all 4 branches) with
L <= U_loc; max/min of every core coordinate; compare with the certified bound W (+|ref-E1|).  Never a bound."""
import sys, json, random, math
from fractions import Fraction as F
import numpy as np
import word, flp, e1data, loc
def run(rec, n, seed=1):
    rnd = random.Random(seed)
    W = [F(v) for v in rec['rounds'][-1]] if rec['rounds'][-1] is not None else None
    ref = [F(v) for v in rec['ref']]
    lo = {k: F(v) for k, v in rec['lo'].items()}; hi = {k: F(v) for k, v in rec['hi'].items()}
    worst = 0.0; nfeas = 0; viol = 0
    for s in range(n):
        p = {}
        for k in loc.PARAMS:
            t = rnd.random() if rnd.random() < 0.5 else rnd.choice((0.0, 1.0))
            p[k] = math.radians(float(lo[k]) + t*float(hi[k] - lo[k]))
        ang = word.angles_from_params(p)
        for br in word.branches(('b313', 'b48')):
            rows = flp.float_rows(br, ang, merge=loc.MERGE)
            A, r, names = flp.to_matrix(rows, word.NVARS)
            A2 = np.vstack([A, np.eye(word.NVARS)[-1]]); r2 = np.append(r, float(loc.ULOC_Q))
            res0 = flp.solve_lp(A, r, want_basis=False)
            if res0['status'] != 'optimal' or res0['value'] > float(loc.ULOC_Q): continue
            nfeas += 1
            for q in loc.CORE:
                for c in 'xy':
                    j = loc.VI[(q, c)]
                    for sg in (1, -1):
                        obj = np.zeros(word.NVARS); obj[j] = -sg
                        rr = flp.solve_lp(A2, r2, obj=obj, want_basis=False)
                        if rr['status'] != 'optimal': continue
                        dev = -rr['value'] - sg*float(ref[j])
                        worst = max(worst, dev)
                        if W is not None and dev > float(W[j]) + 1e-9: viol += 1
    return nfeas, worst, viol
if __name__ == '__main__':
    src = sys.argv[1]; n = int(sys.argv[2])
    L = [json.loads(l) for l in open(src)]
    hdr = L[0]; tot_v = 0; tot_f = 0
    for rec in L[1:]:
        if not rec.get('claim') or rec['empty']: continue
        rec['ref'] = hdr['ref']
        nf, wst, v = run(rec, n)
        tot_v += v; tot_f += nf
        print('tile', rec['tile'], 'feasible samples', nf, 'max FLOAT dev %.5f' % wst, 'certified core', rec['core'][:8], 'violations', v, flush=True)
    print('FLOAT validation: feasible (sample,branch) %d, violations %d' % (tot_f, tot_v))
