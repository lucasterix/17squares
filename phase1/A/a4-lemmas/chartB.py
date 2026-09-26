"""a4-lemmas (FLOAT LP, HiGHS): chart B = 13 rigid core squares C13, strut rows S4,S13, SHELF rows on
square 6's bottom edge at fractions alpha (0 = lower-left vertex v_{6,2}, 1 = lower-right vertex v_{6,3}).
For each derivative-distinct branch: (i) is the first-order cone {A d >= 0, dL <= 0} zero? (ii) sup-norm
sharpness c = min over (j,sign) of min dL s.t. A d >= 0, sign*d_j >= 1.
Usage: python chartB.py a1 a2 [a3 ...]  (shelf fractions)"""
import numpy as np, itertools, sys, json
from scipy.optimize import linprog
from geom import *
walls, pairs, gaps = load_contacts()
z = Z0.copy()
CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]
DROP = {2, 4, 9, 13}
STRUTS = [('strut', 8, 3, 16, 1), ('strut', 3, 3, 12, 1)]
rwalls = [w for w in walls if w[1] not in DROP]
rpairs = [(p, brs) for p, brs in pairs if not (set(p) & DROP)]
VARS = [3*i+c for i in CORE for c in range(3)] + [IL]
NAMES = {3*i+c: "%s%d" % ("xyt"[c], i) for i in range(N) for c in range(3)}; NAMES[IL] = "L"
def shelf_grad(alpha, z=z):
    g = np.zeros(NV); psi = z[3*6+2]
    g[3*6+1] = 1.0; g[3*6+2] = (alpha-0.5)*np.cos(psi) + 0.5*np.sin(psi)
    return g
def shelf_val(alpha, z=z):
    psi = z[3*6+2]; return z[3*6+1] + (alpha-0.5)*np.sin(psi) - 0.5*np.cos(psi) - 1.0
def branches(alphas, struts=STRUTS):
    sizes = [len(brs) for p, brs in rpairs]
    seen = {}; nraw = 0
    for sel in itertools.product(*[range(s) for s in sizes]):
        nraw += 1
        cons = rwalls + list(struts)
        for (p, brs), b in zip(rpairs, sel): cons = cons + brs[b]
        A = np.array([cgrad(z, c) for c in cons] + [shelf_grad(a) for a in alphas])[:, VARS]
        key = tuple(sorted(tuple(np.round(r, 9)) for r in A))
        if key not in seen: seen[key] = (sel, A)
    return nraw, list(seen.values())
def analyse(A, full=True):
    nv = A.shape[1]; iL = VARS.index(IL)
    cL = np.zeros(nv); cL[iL] = 1
    # cone test: maximise |d_j| with dL<=0 inside unit box
    maxflex = 0.0; flexdir = None
    for j in range(nv):
        for sg in (1, -1):
            cc = np.zeros(nv); cc[j] = -sg
            bnds = [(-1, 1)]*nv; bnds[iL] = (-1, 0)
            r = linprog(cc, A_ub=-A, b_ub=np.zeros(len(A)), bounds=bnds, method='highs')
            if r.status == 0 and -r.fun > maxflex: maxflex, flexdir = -r.fun, (NAMES[VARS[j]], sg)
    res = dict(maxflex=maxflex, flexdir=flexdir)
    if full:
        cs = []
        for j in range(nv):
            if j == iL: continue
            for sg in (1, -1):
                row = np.zeros((1, nv)); row[0, j] = -sg
                r = linprog(cL, A_ub=np.vstack([-A, row]), b_ub=np.concatenate([np.zeros(len(A)), [-1.0]]),
                            bounds=[(None, None)]*nv, method='highs')
                cs.append((r.fun if r.status == 0 else np.inf, NAMES[VARS[j]], sg))
        cs.sort(); res['c'] = cs[0][0]; res['weakest'] = cs[:3]
    return res
if __name__ == "__main__":
    alphas = [float(a) for a in sys.argv[1:]] or [0.0, 1.0]
    full = True
    nraw, br = branches(alphas)
    print("shelf fractions", alphas, "raw selections", nraw, "distinct linearisations", len(br), "rows", br[0][1].shape)
    worst_flex = 0; worst_c = np.inf; out = []
    for bi, (sel, A) in enumerate(br):
        r = analyse(A, full)
        worst_flex = max(worst_flex, r['maxflex']); worst_c = min(worst_c, r.get('c', np.inf))
        out.append(dict(sel=sel, **{k: (v if not isinstance(v, np.floating) else float(v)) for k, v in r.items()}))
    print("max first-order flex over branches (0 = zero cone): %.3e" % worst_flex)
    print("min sharpness c over branches: %.12f" % worst_c)
    wk = min(out, key=lambda o: o.get('c', 9)); print("weakest branch", wk['sel'], wk.get('weakest'))
    json.dump(dict(alphas=alphas, nraw=nraw, ndistinct=len(br), max_flex=worst_flex, min_c=worst_c),
              open("chartB_%s.json" % "_".join("%g" % a for a in alphas), "w"), indent=1)
