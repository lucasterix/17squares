"""AUDIT of Section 7 (T4/T4b/T5/T6/T7).  Rebuilds the point LP and checks everything the target
never checked:  solver status, dual nonnegativity, DUAL FEASIBILITY (= mu is really a fractional
packing of depth <= 1 at every grid point), the primal-dual gap, and -- the real attack -- whether
the "collapse" is an artefact of the one 30x30 point grid / 14-angle placement grid used.

Also re-derives T5's point count.
"""
import numpy as np, sys, time
from scipy.sparse import csr_matrix, hstack
from scipy.optimize import linprog

SQ2 = np.sqrt(2.0)

def build(L, M, K):
    h = L/M
    xs = (np.arange(M)+0.5)*h
    P = np.array([(x, y) for x in xs for y in xs])
    rows = []; cols = []; nrow = 0
    for t in (np.arange(K)+0.5)*(np.pi/2)/K:
        w = np.cos(t)+np.sin(t); lo = w/2; hi = L-w/2
        n = max(2, int(np.ceil((hi-lo)/h))+1)
        g = np.linspace(lo, hi, n)
        C = np.array([(x, y) for x in g for y in g])
        u = np.array([np.cos(t), np.sin(t)]); v = np.array([-np.sin(t), np.cos(t)])
        for c in C:
            d = P-c
            idx = np.flatnonzero((np.abs(d@u) < 0.5) & (np.abs(d@v) < 0.5))
            rows.append(np.full(len(idx), nrow)); cols.append(idx); nrow += 1
    A = csr_matrix((np.ones(sum(len(r) for r in rows)),
                    (np.concatenate(rows), np.concatenate(cols))), shape=(nrow, len(P)))
    return P, A

def solve_and_audit(L, M, K, tag):
    P, A = build(L, M, K)
    nP = A.shape[1]; m = A.shape[0]
    res = linprog(c=np.ones(nP), A_ub=-A, b_ub=-np.ones(m), bounds=[(0, None)]*nP, method='highs')
    assert res.status == 0, f"SOLVER FAILED status={res.status} {res.message}"
    y = res.x
    lam = -res.ineqlin.marginals
    # --- audits the target omitted -------------------------------------------------------------
    prim_viol = float(np.maximum(0.0, 1.0 - A@y).max())          # A y >= 1 ?
    y_neg     = float(np.minimum(0.0, y).min())
    lam_neg   = float(np.minimum(0.0, lam).min())
    depth     = A.T@lam                                          # dual feasibility A^T lam <= 1
    dual_viol = float(np.maximum(0.0, depth-1.0).max())
    gap       = float(res.fun - lam.sum())
    print(f"[{tag}] L={L} M={M} K={K} pts={nP} placements={m} nnz={A.nnz}")
    print(f"   status={res.status} ({res.message.strip()[:40]})")
    print(f"   LP value = {res.fun:.6f}   sum(dual) = {lam.sum():.6f}   primal-dual gap = {gap:.2e}")
    print(f"   primal violation max(1-Ay)+ = {prim_viol:.2e}   min(y) = {y_neg:.2e}")
    print(f"   dual: min(lam) = {lam_neg:.2e}   max depth A^T lam = {depth.max():.9f}"
          f"   dual violation = {dual_viol:.2e}")
    return P, A, res, lam

def cut_slacks(P, A, lam, L, rcorner=0.85):
    out = {}
    corners = [(0, 0), (0, L), (L, 0), (L, L)]
    for q in corners:
        sel = np.flatnonzero(np.hypot(P[:, 0]-q[0], P[:, 1]-q[1]) <= rcorner)
        if len(sel) == 0:
            continue
        hit = np.asarray((A[:, sel].sum(axis=1) > 0)).ravel()
        out[q] = float(lam[hit].sum())
    return out

def add_cuts_and_resolve(P, A, L, rcorner, redge, rint):
    nP = A.shape[1]; m = A.shape[0]
    cols = []; costs = []
    for q in [(0, 0), (0, L), (L, 0), (L, L)]:
        sel = np.flatnonzero(np.hypot(P[:, 0]-q[0], P[:, 1]-q[1]) <= rcorner)
        if len(sel):
            cols.append(csr_matrix(np.asarray((A[:, sel].sum(axis=1) > 0).astype(float)))); costs.append(1.0)
    step = 0.25
    ec = []
    for x in np.arange(step, L, step):
        ec += [(x, 0.0), (x, L), (0.0, x), (L, x)]
    for q in ec:
        sel = np.flatnonzero(np.hypot(P[:, 0]-q[0], P[:, 1]-q[1]) <= redge)
        if len(sel):
            cols.append(csr_matrix(np.asarray((A[:, sel].sum(axis=1) > 0).astype(float)))); costs.append(2.0)
    for x in np.arange(step, L, step):
        for yq in np.arange(step, L, step):
            sel = np.flatnonzero(np.hypot(P[:, 0]-x, P[:, 1]-yq) <= rint)
            if len(sel):
                cols.append(csr_matrix(np.asarray((A[:, sel].sum(axis=1) > 0).astype(float)))); costs.append(4.0)
    A2 = hstack([A]+cols).tocsr()
    c2 = np.concatenate([np.ones(nP), np.array(costs)])
    r = linprog(c=c2, A_ub=-A2, b_ub=-np.ones(m), bounds=[(0, None)]*A2.shape[1], method='highs')
    assert r.status == 0, f"CUT LP FAILED status={r.status}"
    return r.fun, len(cols)

if __name__ == '__main__':
    L = 4.6
    redge = 1-SQ2/2; rint = 1/(2*np.sin(np.pi/5))-SQ2/2
    print("T5 point count check: |{(i/8,j/8): i,j>=0, dist<=0.86}| =",
          sum(1 for i in range(30) for j in range(30) if (i/8)**2+(j/8)**2 <= 0.86**2),
          " (REPORT claims 33)")
    print()
    for (M, K) in [(30, 14), (34, 14), (30, 24), (40, 18)]:
        t0 = time.time()
        P, A, res, lam = solve_and_audit(L, M, K, f"grid {M}x{M}, {K} angles")
        sl = cut_slacks(P, A, lam, L)
        print("   corner-cut mu(hit D(v,0.85)) per corner:",
              {k: round(v, 5) for k, v in sl.items()}, " kappa=1")
        print("   best corner slack mu-kappa =", round(max(sl.values())-1, 6))
        v2, ncut = add_cuts_and_resolve(P, A, L, 0.85, redge, rint)
        print(f"   LP with {ncut} capacity cuts = {v2:.6f}   drop = {res.fun-v2:+.6f}"
              f"   [{time.time()-t0:.1f}s]")
        print()
