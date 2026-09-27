"""FLOAT: max core position deviation over the exact branched word model (all 8 parallel pairs branched), angles in
the eps-box (absolute deviations), L <= U + m.  SLSQP from E1 and from E1 + soft-direction starts."""
import sys, json, math, time
import numpy as np
import nlp, word, fscan, e1data
def run(eps, m, branches=None, starts=('e1', 'soft'), out=None):
    v0 = nlp.e1_start(); vi = word.var_index(); k7 = list(word.SQUARES).index(7)
    brs = branches if branches is not None else word.branches(word.PP)
    best = {}; arg = {}
    t0 = time.time()
    for bi, br in enumerate(brs):
        for q in fscan.CORE:
            for c in 'xy':
                idx = vi[(q, c)]; ref = e1data.SQ[q][0 if c == 'x' else 1]
                for sgn in (1, -1):
                    key = '%s%d%s' % (c, q, '+' if sgn == 1 else '-')
                    obj = np.zeros(nlp.NP + nlp.NA); obj[idx] = -sgn
                    for st in starts:
                        x0 = v0.copy()
                        if st == 'soft': x0[nlp.NP + k7] = min(eps, 0.02)
                        res, viol = nlp.solve(obj, br, eps, x0, Lmax=e1data.U + m, merge=())
                        if viol > 1e-9 or res.status != 0: continue
                        val = -res.fun - sgn*ref
                        if val > best.get(key, -9):
                            best[key] = val; arg[key] = (bi, [float(t) for t in res.x[nlp.NP:]])
    top = sorted(best.items(), key=lambda t: -t[1])[:8]
    print('eps', eps, 'm', m, 'nbr', len(brs), 'time %.0f' % (time.time() - t0), 'top', [(k, round(v, 5)) for k, v in top], flush=True)
    if out: json.dump({'eps': eps, 'm': m, 'best': best, 'arg': arg}, open(out, 'w'))
    return best, arg
if __name__ == '__main__':
    eps = float(sys.argv[1]); m = float(sys.argv[2]); nb = int(sys.argv[3]) if len(sys.argv) > 3 else 256
    brs = word.branches(word.PP)[:nb]
    run(eps, m, brs, out='../data/nloc_%g_%g_%d.json' % (eps, m, nb))
