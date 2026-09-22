"""Discovery: certificates whose support touches as FEW multi-branch pairs as possible.
A certificate whose support uses branch b_p on the pairs in T (and no other free-pair
row) is legitimate for EVERY assignment B with B(p)=b_p for p in T -- i.e. it covers
prod_{p not in T} n_p assignments.  Pure discovery; every certificate is replayed
exactly afterwards.
"""
import numpy as np, sys, itertools, json, time
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/exactlocal')
from scipy.optimize import milp, linprog, LinearConstraint, Bounds
from setup import (A, NV, IL, N, FIXED_ROWS, FREE_PAIRS, MULTI, BRANCH_ROWS, angles_of)

ALLROWS = sorted(set(FIXED_ROWS + [k for p in FREE_PAIRS for om in MULTI[p] for k in BRANCH_ROWS[(p, om)]]))
IDX = {k: i for i, k in enumerate(ALLROWS)}
BR = []                      # list of (pair, om, [row indices])
for p in FREE_PAIRS:
    for om in MULTI[p]: BR.append((p, om, BRANCH_ROWS[(p, om)]))
NB = len(BR)
PAIRPOS = {p: i for i, p in enumerate(FREE_PAIRS)}
NP = len(FREE_PAIRS)
COST = [np.log2(len(MULTI[p])) for p in FREE_PAIRS]
BIGM = 1000.0

def find_cert(target, forced=None, extra_var_rho=False):
    """target: ('I1',) or ('I2', j, s).  forced: dict pair->om forcing that branch
    (rows of other branches of that pair are removed).  Minimises sum_p cost_p*y_p."""
    nl = len(ALLROWS)
    nvar = nl + (1 if extra_var_rho else 0) + NB + NP
    off_rho = nl
    off_z = nl + (1 if extra_var_rho else 0)
    off_y = off_z + NB
    # equality block
    Aeq = np.zeros((NV, nvar))
    Aeq[:, :nl] = A[:, ALLROWS]
    if extra_var_rho: Aeq[IL, off_rho] = -1.0
    beq = np.zeros(NV)
    if target[0] == 'I1': beq[IL] = 1.0
    else: beq[3*target[1]+2] = -target[2]
    rows, lo, up = [], [], []
    for i in range(NV):
        rows.append(Aeq[i]); lo.append(beq[i]); up.append(beq[i])
    banned = set()
    if forced:
        for p, om in forced.items():
            for om2 in MULTI[p]:
                if om2 != om: banned.update(BRANCH_ROWS[(p, om2)])
    for bi, (p, om, rws) in enumerate(BR):
        for k in rws:
            r = np.zeros(nvar); r[IDX[k]] = 1.0; r[off_z+bi] = -BIGM
            rows.append(r); lo.append(-np.inf); up.append(0.0)      # lam_k - M z_b <= 0
        r = np.zeros(nvar); r[off_z+bi] = 1.0; r[off_y+PAIRPOS[p]] = -1.0
        rows.append(r); lo.append(-np.inf); up.append(0.0)          # z_b <= y_p
    for p in FREE_PAIRS:
        r = np.zeros(nvar)
        for bi, (p2, om, _) in enumerate(BR):
            if p2 == p: r[off_z+bi] = 1.0
        rows.append(r); lo.append(-np.inf); up.append(1.0)          # at most one branch per pair
    lb = np.zeros(nvar); ub = np.full(nvar, np.inf)
    ub[:nl] = BIGM
    if extra_var_rho: ub[off_rho] = BIGM
    ub[off_z:] = 1.0
    for k in banned: ub[IDX[k]] = 0.0
    integ = np.zeros(nvar); integ[off_z:] = 1
    c = np.zeros(nvar)
    for p in FREE_PAIRS: c[off_y+PAIRPOS[p]] = COST[PAIRPOS[p]]
    c[:nl] += 1e-6                                   # tie-break toward small multipliers
    res = milp(c=c, constraints=LinearConstraint(np.array(rows), np.array(lo), np.array(up)),
               integrality=integ, bounds=Bounds(lb, ub))
    if not res.success: return None
    x = res.x
    lam = {ALLROWS[i]: x[i] for i in range(nl) if x[i] > 1e-9}
    rho = x[off_rho] if extra_var_rho else None
    used = {}
    for bi, (p, om, rws) in enumerate(BR):
        if any(k in lam for k in rws): used[p] = om
    return dict(lam=lam, rho=rho, used=used, maxlam=max(lam.values()) if lam else 0.0)
