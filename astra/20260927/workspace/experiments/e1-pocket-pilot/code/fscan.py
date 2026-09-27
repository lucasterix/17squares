"""FLOAT scan: position localisation of E1's 13 core squares when all 16 word angles deviate by <= eps (absolute,
fixed frame) and L <= U + 1/1600.  Word LP of S1.6 (merged pairs as in S1.6 localize.py, branches b313, b48)."""
import math, sys, random, json
import numpy as np
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/experiments/e1-pocket-pilot/code')
import word, flp, e1data
CORE = (0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16)
U = e1data.U
ULOC = U + 1/1600
M_MERGE = ('b38', 'b80', 'b05', 'f26', 'f1112', 'f1116')
ABS0 = {q: (e1data.TH0 if q in word.BLOCK else (e1data.PHI7 if q == 7 else 0.0)) for q in word.SQUARES}
def params_from_abs(dev):
    phi = {q: ABS0[q] + dev.get(q, 0.0) for q in word.SQUARES}
    p = {'th': phi[8], 'r38': phi[8]-phi[3], 'r80': phi[0]-phi[8], 'r313': phi[13]-phi[3], 'r48': phi[8]-phi[4],
         'r05': phi[5]-phi[0], 'p7': phi[7]}
    for q in word.FRAME: p['d%d' % q] = phi[q]
    return p
def extremes(p, br, Lmax=ULOC, coords=None):
    ang = word.angles_from_params(p)
    rows = flp.float_rows(br, ang, merge=M_MERGE)
    A, r, names = flp.to_matrix(rows, word.NVARS)
    A2 = np.vstack([A, np.eye(word.NVARS)[-1]]); r2 = np.append(r, Lmax)
    vi = word.var_index()
    res0 = flp.solve_lp(A, r, want_basis=False)
    if res0['status'] != 'optimal' or res0['value'] > Lmax: return None, (res0['value'] if res0['value'] is not None else math.inf)
    out = {}
    for q in CORE:
        for c in ('x', 'y'):
            key = '%s%d' % (c, q)
            if coords is not None and key not in coords: continue
            idx = vi[(q, c)]; ref = e1data.SQ[q][0 if c == 'x' else 1]
            for sgn in (1, -1):
                obj = np.zeros(word.NVARS); obj[idx] = -sgn
                res = flp.solve_lp(A2, r2, obj=obj, want_basis=False)
                if res['status'] != 'optimal': out[key + ('+' if sgn == 1 else '-')] = math.inf; continue
                out[key + ('+' if sgn == 1 else '-')] = -res['value'] - sgn*ref
    return out, res0['value']
def worst_at(dev, coords=None):
    p = params_from_abs(dev)
    best = {}; Lmin = math.inf
    for br in word.branches(('b313', 'b48')):
        ex, Lv = extremes(p, br, coords=coords)
        Lmin = min(Lmin, Lv)
        if ex is None: continue
        for k, v in ex.items(): best[k] = max(best.get(k, -9), v)
    return best, Lmin
if __name__ == '__main__':
    eps = float(sys.argv[1]); n = int(sys.argv[2]); seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    rnd = random.Random(seed)
    W = {}; nfeas = 0; arg = {}
    for s in range(n):
        dev = {q: rnd.choice((-eps, eps)) if rnd.random() < 0.8 else rnd.uniform(-eps, eps) for q in word.SQUARES}
        b, Lmin = worst_at(dev)
        if not b: continue
        nfeas += 1
        for k, v in b.items():
            if v > W.get(k, -9): W[k] = v; arg[k] = dev
    top = sorted(W.items(), key=lambda t: -t[1])[:10]
    print('eps', eps, 'feasible', nfeas, '/', n, 'top', [(k, round(v, 5)) for k, v in top], flush=True)
    json.dump({'eps': eps, 'W': W, 'arg': {k: arg[k] for k, _ in top}}, open('../data/fscan_%g_%d.json' % (eps, seed), 'w'))
