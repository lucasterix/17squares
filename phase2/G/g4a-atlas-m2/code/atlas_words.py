"""Per level (<= U+0.0205): lean representative, translational minimal structures (MILP), exact-pattern word bounds.
For every structure S and for the full stressed word: G(params) = word LP with the angle pattern (axis squares exactly 0,
each tilted group one parameter); report G at the basin and min G over boxes of +-1 and +-10 deg around the basin
(Nelder-Mead multistart + 1-D scans; a heuristic minimum = an UPPER estimate of the true box minimum).
Output data/atlas_words.jsonl, runs/atlas_words.log.  All FLOAT.
"""
import sys, json, math, time
sys.dont_write_bytecode = True
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/code')
from atlaslib import *
from cclib import dil_weights, minimal_supports, rows_within

ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2'
rng = np.random.default_rng(20260926)


def box_min(W, box, nstart=6, maxev=400):
    p0 = np.array(W.params0(), float)
    d = len(p0)
    if d == 0:
        v = W.G([])
        return v, []
    lo, hi = p0 - box, p0 + box

    def fun(p):
        p = np.clip(p, lo, hi)
        return W.G(list(p))
    best_v, best_p = fun(p0), p0.copy()
    # 1-D scans
    for j in range(d):
        for x in np.linspace(lo[j], hi[j], 21):
            p = p0.copy(); p[j] = x
            v = fun(p)
            if v < best_v:
                best_v, best_p = v, p.copy()
    starts = [p0, best_p] + [lo + (hi - lo) * rng.random(d) for _ in range(nstart)]
    for s in starts:
        r = minimize(fun, s, method='Nelder-Mead', options=dict(maxfev=maxev, xatol=1e-7, fatol=1e-11,
                                                                initial_simplex=None))
        v = fun(r.x)
        if v < best_v:
            best_v, best_p = v, np.clip(r.x, lo, hi)
    return best_v, list(best_p)


def main():
    t0 = time.process_time()
    R = [json.loads(l) for l in open(ME + '/data/atlas_configs.jsonl')]
    byL = {}
    for r in R:
        byL.setdefault('%.6f' % r['L'], []).append(r)
    only_missing = len(sys.argv) > 1 and sys.argv[1] == '--only-missing'
    done = set()
    if only_missing:
        done = set('%.6f' % json.loads(l)['L'] for l in open(ME + '/data/atlas_words.jsonl'))
    out = open(ME + '/data/atlas_words.jsonl', 'a' if only_missing else 'w')
    for Lk in sorted(byL):
        if Lk in done:
            continue
        rs = sorted(byL[Lk], key=lambda r: (r['n_stressed'], -r['count']))
        r = rs[0]
        P = np.array(r['P'], float); L = r['L']; n = len(P)
        rows, lam, pos, tol, vv = analyse_stress(P, L)
        # translational minimal structures
        AT = build_A(rows, n, 'trans'); eT = e_vec(n, 'trans')
        nonvv = np.array([k for k in range(len(rows)) if not rows[k]['vv']], int)
        M = L / np.maximum(dil_weights(P, L, rows), 1e-9)
        lamT, posT = max_support(AT, eT, cols=nonvv)
        cols = np.where(posT)[0] if posT is not None else nonvv
        try:
            sols, st = minimal_supports(AT, eT, rows, n, M, cols, max_sol=6, extra=3, time_limit=10.0)
        except Exception as ex:
            sols, st = [], 'err:%s' % ex
        active = np.array([not rw['vv'] for rw in rows])
        structs = []
        for S, lv in sols:
            mask = np.zeros(len(rows), bool)
            mask[rows_within(rows, S, nonvv)] = True
            W = WordLP(P, L, rows, mask)
            g0 = W.G()
            v1, p1 = box_min(W, 1.0, nstart=3, maxev=250)
            v10, p10 = box_min(W, 10.0, nstart=6, maxev=400)
            structs.append(dict(S=list(S), size=len(S), groups=[[round(g['t'], 4), g['sq']] for g in W.groups],
                                G0=g0, min1=v1, min10=v10, arg10=[round(x, 4) for x in p10]))
        Wf = WordLP(P, L, rows, pos)
        g0 = Wf.G()
        v1, p1 = box_min(Wf, 1.0, nstart=3, maxev=300)
        v10, p10 = box_min(Wf, 10.0, nstart=6, maxev=500)
        rec = dict(L=L, rep=r['ids'][0], srcs=r['srcs'], nvariants=len(rs), n_stressed=r['n_stressed'], frame=r['frame'],
                   groups=[[round(g['t'], 4), g['sq']] for g in Wf.groups], trans_status=st, structs=structs,
                   full=dict(G0=g0, min1=v1, min10=v10, arg10=[round(x, 4) for x in p10]))
        out.write(json.dumps(rec) + '\n'); out.flush()
        best_single = max([s['min10'] for s in structs], default=float('nan'))
        print('%s  var=%d nS=%d  structs=%s  best-single-min10=%.6f  full: G0-L=%.1e min1-L=%.2e min10=%.6f  (%s)' % (
            Lk, len(rs), r['n_stressed'], [s['size'] for s in structs], best_single, g0 - L, v1 - L, v10, st), flush=True)
    print('cpu %.1fs' % (time.process_time() - t0))


if __name__ == '__main__':
    main()
