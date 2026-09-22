"""EXACT replay over K = Q[t]/(P_t) of the branchwise multiplier certificates.

Discovery (floating LP/MILP) supplies only a SUPPORT.  Everything below is exact:
  * the linear system on that support is solved by Gaussian elimination in K;
  * ALL 52 component identities are then re-verified exactly (zero polynomial test);
  * every multiplier's sign at t0 is decided by the SOUND interval-Horner bisection
    of exactsign.py (never an endpoint test).
"""
import sys, json, time
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/exactlocal')
import kexact as K
from kexact import Kel, ZERO, ONE, kc, ksign

NV, IL, N = K.NV, K.IL, K.N

def dense_col(gr):
    v = [ZERO]*NV
    for i, e in gr.items(): v[i] = e
    return v

def ksolve(cols, target):
    """Solve sum_c x_c * cols[c] = target exactly over K (cols: list of dense NV-vectors).
    Returns (x, rank, pivrows) or None if inconsistent."""
    n = len(cols)
    M = [[cols[c][i] for c in range(n)] + [target[i]] for i in range(NV)]
    piv = []          # (row, col)
    r = 0
    for c in range(n):
        pr = None
        for i in range(r, NV):
            if not M[i][c].is_zero(): pr = i; break
        if pr is None: continue
        M[r], M[pr] = M[pr], M[r]
        inv = M[r][c].inv()
        M[r] = [e*inv for e in M[r]]
        for i in range(NV):
            if i != r and not M[i][c].is_zero():
                f = M[i][c]
                Mi, Mr = M[i], M[r]
                M[i] = [Mi[k] - f*Mr[k] for k in range(n+1)]
        piv.append((r, c)); r += 1
        if r == NV: break
    for i in range(r, NV):
        if not M[i][n].is_zero(): return None          # inconsistent
    x = [ZERO]*n
    for (ri, ci) in piv: x[ci] = M[ri][n]
    return x, r, [p[1] for p in piv]

def verify(cols, x, target):
    """exact check sum x_c cols[c] == target, componentwise; returns list of bad comps."""
    bad = []
    for i in range(NV):
        acc = ZERO
        for c in range(len(cols)):
            if not x[c].is_zero() and not cols[c][i].is_zero(): acc = acc + x[c]*cols[c][i]
        if not (acc - target[i]).is_zero(): bad.append(i)
    return bad
