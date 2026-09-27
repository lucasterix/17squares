"""FLOAT: extent of the feasible set F_m in the 14 stiff tree coordinates (relative block angles, frame tilts) and in
theta, phi7: maximise +-p_k over the exact branched word model, absolute deviations <= eps, L <= U + m."""
import sys, json, time
import numpy as np
import nlp, word, e1data
SQ = list(word.SQUARES)
def tree_obj(name):
    """p_k as a linear form of the absolute deviations (dev indexed like SQ)."""
    g = np.zeros(nlp.NP + nlp.NA)
    def a(q, c): g[nlp.NP + SQ.index(q)] += c
    if name == 'th': a(8, 1)
    elif name == 'p7': a(7, 1)
    elif name == 'r38': a(8, 1); a(3, -1)
    elif name == 'r80': a(0, 1); a(8, -1)
    elif name == 'r313': a(13, 1); a(3, -1)
    elif name == 'r48': a(8, 1); a(4, -1)
    elif name == 'r05': a(5, 1); a(0, -1)
    else: a(int(name[1:]), 1)
    return g
def run(eps, m, names, branches, starts=2, seed=1):
    rng = np.random.default_rng(seed)
    v0 = nlp.e1_start(); out = {}
    for nm in names:
        g = tree_obj(nm)
        for sgn in (1, -1):
            best = -9; barg = None
            for br in branches:
                for s in range(starts):
                    x0 = v0.copy()
                    if s > 0: x0[nlp.NP:] = rng.uniform(-eps/3, eps/3, nlp.NA)
                    res, viol = nlp.solve(-sgn*g, br, eps, x0, Lmax=e1data.U + m, merge=())
                    if viol > 1e-9 or res.status != 0: continue
                    val = -res.fun
                    if val > best: best = val; barg = [float(t) for t in res.x[nlp.NP:]]
            out[nm + ('+' if sgn == 1 else '-')] = (best, barg)
    return out
if __name__ == '__main__':
    eps = float(sys.argv[1]); m = float(sys.argv[2]); nb = int(sys.argv[3])
    names = ['th', 'p7', 'r38', 'r80', 'r313', 'r48', 'r05', 'd1', 'd2', 'd6', 'd10', 'd11', 'd12', 'd14', 'd15', 'd16']
    brs = word.branches(word.PP)
    rng = np.random.default_rng(5)
    sel = [brs[0]] + [brs[i] for i in rng.choice(len(brs), nb - 1, replace=False)] if nb < len(brs) else brs
    t0 = time.time()
    out = run(eps, m, names, sel)
    print('eps', eps, 'm', m, 'nbr', len(sel), 'time %.0f' % (time.time() - t0))
    for k, (v, a) in out.items(): print('  %-6s %.5f rad = %.4f deg' % (k, v, np.degrees(v)))
    json.dump({k: v for k, v in out.items()}, open('../data/nstiff_%g_%g_%d.json' % (eps, m, nb), 'w'))
