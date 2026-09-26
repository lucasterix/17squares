"""b4-forcing: grammar C3+k = multi-angle layered chains with corner turns (b2 grammar C3) plus AT MOST k
off-corner (exact-mixing) turns (b2 grammar C4 uses unboundedly many).  FLOAT census tool.

For a square i and direction d: a_i(d) = min_{p in i} d.p, w_i(d) = support width; container m(d) = min(0,d_x)+min(0,d_y).
Potential pi^b_i(d) = certified lower bound on a_i(d) - L m(d) using at most b off-corner turns; affine in L.
Rules (valid for every packing having the used separations; proofs in tex/forcing.tex, Theorem "grammar validity"):
  (base)   pi^b_i(d) >= 0
  (prop)   pi^b_i(d) >= pi^b_j(d) + w_j(d) - max(0, b_j(d) - a_i(d))   if b_j(d) <= a_i(d) + tol
  (corner) pi^{b1+b2}_i(d) >= al pi^{b1}_i(d1) + be pi^{b2}_i(d2) + L(al m(d1) + be m(d2) - m(d)),  d = al d1 + be d2
  (exact)  pi^{b1+b2+1}_i(d) >= [corner rule] + (al w_i(d1) + be w_i(d2) - w_i(d))/2        (off-corner turn)
  (mono)   pi^{b+1} >= pi^b
Bound: L (|d_x|+|d_y|) >= pi^{b1}_i(d) + w_i(d) + pi^{b2}_i(-d),  b1 + b2 <= k.
k = 0 reproduces C3 (up to the slop-free propagation), k = infinity is C4 (with the same turn-pair restriction).
"""
import math
import numpy as np
import numba
import sys
import os
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/src')
from cclib import verts  # noqa: E402
from multichain import direction_set  # noqa: E402


@numba.njit(cache=True)
def _tb_solve(a, w, Lval, mfac, mixk, mixk1, mixk2, mixa, mixb, mixok, tol, maxsweep, B, exfac, subov):
    K, n = a.shape
    p0 = np.zeros((B + 1, K, n)); p1 = np.zeros((B + 1, K, n))
    ptype = np.zeros((B + 1, K, n), np.int64)
    parg = np.full((B + 1, K, n), -1, np.int64)
    pb1 = np.full((B + 1, K, n), -1, np.int64)
    bb = a + w
    nm = mixk.shape[0]
    nsweep = 0
    for sweep in range(maxsweep):
        nsweep += 1
        changed = False
        for lay in range(B + 1):
            for k in range(K):
                order = np.argsort(a[k])
                for ii in range(n):
                    i = order[ii]
                    cur = p0[lay, k, i] + p1[lay, k, i] * Lval
                    for j in range(n):
                        if j != i and bb[k, j] <= a[k, i] + tol:
                            ov = bb[k, j] - a[k, i]
                            if ov < 0.0 or subov == 0:
                                ov = 0.0
                            v0 = p0[lay, k, j] + w[k, j] - ov; v1 = p1[lay, k, j]
                            if v0 + v1 * Lval > cur + 1e-10:
                                p0[lay, k, i] = v0; p1[lay, k, i] = v1; cur = v0 + v1 * Lval
                                ptype[lay, k, i] = 1; parg[lay, k, i] = j; changed = True
        for q in range(nm):
            k = mixk[q]; k1 = mixk1[q]; k2 = mixk2[q]; al = mixa[q]; be = mixb[q]
            for i in range(n):
                ex = exfac * 0.5 * (al * w[k1, i] + be * w[k2, i] - w[k, i])
                for b1 in range(B + 1):
                    for b2 in range(B + 1 - b1):
                        v0 = al * p0[b1, k1, i] + be * p0[b2, k2, i]
                        v1 = al * p1[b1, k1, i] + be * p1[b2, k2, i] + al * mfac[k1] + be * mfac[k2] - mfac[k]
                        lay = b1 + b2
                        if v0 + v1 * Lval > p0[lay, k, i] + p1[lay, k, i] * Lval + 1e-10:
                            p0[lay, k, i] = v0; p1[lay, k, i] = v1; ptype[lay, k, i] = 2; parg[lay, k, i] = q
                            pb1[lay, k, i] = b1; changed = True
                        if mixok[q] and lay + 1 <= B:
                            v0e = v0 + ex
                            if v0e + v1 * Lval > p0[lay + 1, k, i] + p1[lay + 1, k, i] * Lval + 1e-10:
                                p0[lay + 1, k, i] = v0e; p1[lay + 1, k, i] = v1; ptype[lay + 1, k, i] = 3
                                parg[lay + 1, k, i] = q; pb1[lay + 1, k, i] = b1; changed = True
        for lay in range(1, B + 1):
            for k in range(K):
                for i in range(n):
                    if p0[lay - 1, k, i] + p1[lay - 1, k, i] * Lval > p0[lay, k, i] + p1[lay, k, i] * Lval + 1e-10:
                        p0[lay, k, i] = p0[lay - 1, k, i]; p1[lay, k, i] = p1[lay - 1, k, i]
                        ptype[lay, k, i] = 4; changed = True
        if not changed:
            break
    return p0, p1, ptype, parg, pb1, nsweep


def budget_chain(P, L, B, tol=1e-7, extra_deg=(), maxsweep=200, exact_angle_deg=30.0, exfac=1.0, subov=1):
    """exfac != 1 or subov = 0 (with tol >> 0) are INVALID rules, used only as negative controls."""
    P = np.asarray(P, float)
    V = verts(P)
    degs = direction_set(P, extra_deg=extra_deg)
    K = len(degs)
    D = np.stack([np.cos(np.radians(degs)), np.sin(np.radians(degs))], 1)
    D[np.abs(D) < 1e-15] = 0.0
    pr = np.einsum('ikx,dx->dik', V, D)
    a = pr.min(2); b = pr.max(2); w = b - a
    mfac = np.minimum(0, D[:, 0]) + np.minimum(0, D[:, 1])
    wfac = np.abs(D[:, 0]) + np.abs(D[:, 1])
    negk = np.array([int(np.argmin(np.abs(((degs - (x + 180.0)) + 180.0) % 360.0 - 180.0))) for x in degs])
    mk, m1, m2, ma, mb, ok = [], [], [], [], [], []
    for k in range(K):
        for k1 in range(K):
            for k2 in range(k1 + 1, K):
                if k in (k1, k2) or k1 == negk[k2]:
                    continue
                M = np.array([D[k1], D[k2]]).T
                if abs(np.linalg.det(M)) < 1e-9:
                    continue
                al, be = np.linalg.solve(M, D[k])
                if al > 1e-9 and be > 1e-9:
                    cg = float(D[k1] @ D[k2])
                    mk.append(k); m1.append(k1); m2.append(k2); ma.append(al); mb.append(be)
                    ok.append(abs(cg) <= math.cos(math.radians(exact_angle_deg)) + 1e-12)
    mk = np.array(mk, np.int64); m1 = np.array(m1, np.int64); m2 = np.array(m2, np.int64)
    ma = np.array(ma); mb = np.array(mb); ok = np.array(ok, np.bool_)
    p0, p1, ptype, parg, pb1, nsweep = _tb_solve(a, w, float(L), mfac, mk, m1, m2, ma, mb, ok, tol, maxsweep, int(B), float(exfac), int(subov))
    best = (-1.0, None)
    for k in range(K):
        kn = negk[k]
        for b1 in range(B + 1):
            for b2 in range(B + 1 - b1):
                P0 = p0[b1, k] + w[k] + p0[b2, kn]
                P1 = p1[b1, k] + p1[b2, kn]
                den = wfac[k] - P1
                for i in range(len(P)):
                    if den[i] > 1e-3:
                        bd = P0[i] / den[i]
                        if bd > best[0]:
                            best = (bd, (k, i, b1, b2))
    bd, (k0, i0, b10, b20) = best
    # back-trace with memoisation (the certificate is a DAG; its tree unfolding can be exponential in loose packings).
    # n_exact counts off-corner turns with tree multiplicity (capped at 99); 'turns' lists distinct turn nodes.
    used_sq, turns, memo = set(), [], {}

    def back(lay, k, i, depth=0):
        key = (lay, k, i)
        if key in memo:
            return memo[key]
        memo[key] = 0
        if depth > 400:
            return 0
        used_sq.add(int(i))
        t = ptype[lay, k, i]
        cnt = 0
        if t == 1:
            cnt = back(lay, k, int(parg[lay, k, i]), depth + 1)
        elif t in (2, 3):
            q = int(parg[lay, k, i]); b1 = int(pb1[lay, k, i])
            b2 = lay - b1 - (1 if t == 3 else 0)
            turns.append((int(i), float(degs[m1[q]]), float(degs[m2[q]]), float(degs[k]), 'exact' if t == 3 else 'corner'))
            cnt = (1 if t == 3 else 0) + back(b1, int(m1[q]), i, depth + 1) + back(b2, int(m2[q]), i, depth + 1)
        elif t == 4:
            cnt = back(lay - 1, k, i, depth + 1)
        cnt = min(cnt, 99)
        memo[key] = cnt
        return cnt
    n_exact = min(99, back(b10, k0, i0) + back(b20, int(negk[k0]), i0))
    return dict(bound=float(bd), slack=float(L - bd), dir=float(degs[k0] % 180.0), center=int(i0), budget=int(B),
                squares=sorted(used_sq), n_turn=len(turns), n_exact=n_exact,
                turns=[(i, round(x, 3), round(y, 3), round(z, 3), s) for i, x, y, z, s in turns],
                converged=bool(nsweep < maxsweep))
