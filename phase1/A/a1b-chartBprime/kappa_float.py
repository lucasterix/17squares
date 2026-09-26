"""FLOAT reconciliation: BC-240-style face-LP modulus of chart B' (fixed side; adapted from A1),
kappa_b = min over the 2n faces {w_i = +-1, |w|_inf <= 1} of min_w max_j -(A_b w)_j,
for all 32 derivative-distinct branches (HiGHS). Literature (arch-computer-assisted, lost script): kappa_u = 2.77e-3."""
import numpy as np, json, sys, time
from scipy.optimize import linprog
from kfield import *
from chart import *
import cones as CN
name = sys.argv[1] if len(sys.argv) > 1 else "Bp"
ch = chart_def(name); VAR = ch["var"]; VIDX = {v: n for n, v in enumerate(VAR)}; n = len(VAR)
CN.VAR, CN.VIDX, CN.NVAR = VAR, VIDX, n
groups = {}
for sel, rows in selections(ch):
    groups.setdefault(CN.key_of(rows), []).append(rows)
res = []
t0 = time.time()
for bi, (k, mem) in enumerate(groups.items()):
    rows = mem[0]
    A = np.zeros((len(rows), n))
    for a, r in enumerate(rows):
        g, dL = row_grad(r)
        for kk, v in g.items():
            A[a, VIDX[kk]] = fl(v)
    m = len(rows)
    best = (np.inf, None)
    for i in range(n):
        for sg in (1, -1):
            # vars (w, s): min s  s.t. -A w - s <= 0 ; w_i = sg ; |w| <= 1
            c = np.zeros(n + 1); c[-1] = 1
            Aub = np.hstack([-A, -np.ones((m, 1))])
            bnds = [(-1, 1)] * n + [(None, None)]; bnds[i] = (sg, sg)
            r_ = linprog(c, A_ub=Aub, b_ub=np.zeros(m), bounds=bnds, method="highs")
            if r_.status == 0 and r_.fun < best[0]:
                best = (r_.fun, "%s%d%s" % (VAR[i][1], VAR[i][0], "+" if sg > 0 else "-"))
    res.append(dict(branch=bi, kappa=float(best[0]), face=best[1]))
    print("branch %2d kappa_b = %.6e at face %s" % (bi, best[0], best[1]), flush=True)
kmin = min(r["kappa"] for r in res)
print("chart", name, "min kappa over branches = %.6e ; time %.1fs" % (kmin, time.time() - t0))
json.dump(dict(chart=name, per_branch=res, kappa_min=kmin, status="FLOAT"), open("kappa_float_%s.json" % name, "w"), indent=1)
