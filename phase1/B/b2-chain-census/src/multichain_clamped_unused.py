"""Multi-angle layered chains (FLOAT census tool).

Directions D = {+-e_x, +-e_y} u {+-n_g, +-n_g^perp : g a tilt group of the configuration} (optionally extra).
For a square i and direction d let a_i(d) = min_{p in i} d.p, b_i(d) = max, w_i(d) = b - a, and for the container
cmin(d) = L*m(d), m(d) = min(0,d_x)+min(0,d_y); cwidth(d) = L*(|d_x|+|d_y|).
Potential pi_i(d) = certified lower bound on a_i(d) - cmin(d), kept as an affine function p0 + p1*L of L.
Rules (all valid for every packing in which the used separations hold):
  (base)  pi_i(d) >= 0                                 [container]
  (prop)  pi_i(d) >= pi_j(d) + w_j(d)   if b_j(d) <= a_i(d)   [j and i separated by a line normal to d]
  (mix)   pi_i(d) >= alpha pi_i(d1) + beta pi_i(d2) + (alpha w_i(d1) + beta w_i(d2) - w_i(d))/2
                     + L*(alpha m(d1) + beta m(d2) - m(d))     if d = alpha d1 + beta d2, alpha, beta >= 0
          [exact: a_i(d) = d.c_i - w_i(d)/2 is affine in the centre c_i, so no loss at the square itself]
Chain bound: for every d, i:  pi_i(d) + w_i(d) + pi_i(-d) <= cwidth(d)  ->  L >= (P0 + w)/(|d_x|+|d_y| - P1).
The straight layered chain of cclib is the special case D = {e_x, e_y, u}, mixing only e_x,e_y -> u.
"""
import math
import numpy as np
import numba
from cclib import verts, signed_tilt_deg


@numba.njit(cache=True)
def _mc_solve(a, w, Lval, mfac, negk, mixk, mixk1, mixk2, mixa, mixb, tol, maxsweep, trueval):
    """Values evaluated at L = Lval, clamped at the true values (removes float/tolerance drift; FLOAT tool)."""
    K, n = a.shape
    val = np.zeros((K, n))
    ptype = np.zeros((K, n), np.int64)   # 0 base, 1 prop, 2 mix
    parg = np.full((K, n), -1, np.int64)
    b = a + w
    nm = mixk.shape[0]
    for sweep in range(maxsweep):
        changed = False
        for k in range(K):
            order = np.argsort(a[k])
            for ii in range(n):
                i = order[ii]
                for j in range(n):
                    if j != i and b[k, j] <= a[k, i] + tol:
                        v = val[k, j] + w[k, j]
                        if v > trueval[k, i]:
                            v = trueval[k, i]
                        if v > val[k, i] + 1e-10:
                            val[k, i] = v; ptype[k, i] = 1; parg[k, i] = j; changed = True
        for q in range(nm):
            k = mixk[q]; k1 = mixk1[q]; k2 = mixk2[q]; al = mixa[q]; be = mixb[q]
            for i in range(n):
                v = al * val[k1, i] + be * val[k2, i] + 0.5 * (al * w[k1, i] + be * w[k2, i] - w[k, i]) \
                    + Lval * (al * mfac[k1] + be * mfac[k2] - mfac[k])
                if v > trueval[k, i]:
                    v = trueval[k, i]
                if v > val[k, i] + 1e-10:
                    val[k, i] = v; ptype[k, i] = 2; parg[k, i] = q; changed = True
        if not changed:
            break
    return val, ptype, parg


def direction_set(P, group_tol=0.01, extra_deg=()):
    tl = [signed_tilt_deg(t) for t in P[:, 2]]
    angs = sorted({round(x % 90.0, 6) for x in tl if abs(x) > 0.05})
    groups = []
    for a in angs:
        if groups and abs(a - groups[-1][-1]) < group_tol:
            groups[-1].append(a)
        else:
            groups.append([a])
    base = [0.0, 90.0]
    for g in groups:
        th = float(np.mean(g))
        base += [th, th + 90.0]
    base += list(extra_deg)
    uniq = []
    for x in base:
        x = x % 180.0
        if not any(min(abs(x - y), 180 - abs(x - y)) < 1e-9 for y in uniq):
            uniq.append(x)
    dirs = []
    for x in uniq:
        dirs.append(x)
        dirs.append(x + 180.0)
    return np.array(dirs)


def multichain(P, L, tol=1e-7, extra_deg=(), maxsweep=80, maxpair=120.0):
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
    mk, m1, m2, ma, mb = [], [], [], [], []
    for k in range(K):
        for k1 in range(K):
            for k2 in range(k1 + 1, K):
                if k in (k1, k2) or k1 == negk[k2]:
                    continue
                M = np.array([D[k1], D[k2]]).T
                if abs(np.linalg.det(M)) < 1e-9:
                    continue
                al, be = np.linalg.solve(M, D[k])
                if al > 1e-9 and be > 1e-9 and float(D[k1] @ D[k2]) >= math.cos(math.radians(maxpair)) - 1e-12:
                    mk.append(k); m1.append(k1); m2.append(k2); ma.append(al); mb.append(be)
    mk = np.array(mk, np.int64); m1 = np.array(m1, np.int64); m2 = np.array(m2, np.int64)
    ma = np.array(ma); mb = np.array(mb)
    trueval = a - float(L) * mfac[:, None]
    val, ptype, parg = _mc_solve(a, w, float(L), mfac, negk, mk, m1, m2, ma, mb, tol, maxsweep, trueval)
    tight = (np.inf, None)
    for k in range(K):
        kn = negk[k]
        tot = val[k] + w[k] + val[kn]
        for i in range(len(P)):
            gap = (wfac[k] * L - tot[i]) / wfac[k]
            if gap < tight[0] - 1e-12:
                tight = (gap, (k, i))
    gap0, (k0, i0) = tight

    # L-coefficient and constant of the derivation (recomputed along pointers, unclamped)
    memo = {}

    def coef(k, i, stack):
        if (k, i) in memo:
            return memo[(k, i)]
        if (k, i) in stack:
            return (0.0, 0.0)
        stack = stack | {(k, i)}
        t = ptype[k, i]
        if t == 0:
            r = (0.0, 0.0)
        elif t == 1:
            j = int(parg[k, i]); c0, c1 = coef(k, j, stack); r = (c0 + w[k, j], c1)
        else:
            q = int(parg[k, i]); k1, k2, al, be = int(mk[q]), int(m2[q]), ma[q], mb[q]
            k1 = int(m1[q])
            a0, a1 = coef(k1, i, stack); b0, b1 = coef(k2, i, stack)
            r = (al * a0 + be * b0 + 0.5 * (al * w[k1, i] + be * w[k2, i] - w[k, i]),
                 al * a1 + be * b1 + al * mfac[k1] + be * mfac[k2] - mfac[k])
        memo[(k, i)] = r
        return r
    c0a, c1a = coef(k0, i0, frozenset()); c0b, c1b = coef(int(negk[k0]), i0, frozenset())
    P0 = c0a + w[k0, i0] + c0b; P1 = c1a + c1b
    den = wfac[k0] - P1
    bd = P0 / den if den > 1e-9 else float('nan')
    # backtrack derivation: collect squares, directions and mixing events
    used_sq, used_dirs, mixes, props = set(), set(), [], []
    seen = set()

    def back(k, i, depth=0):
        if (k, i) in seen or depth > 400:
            return
        seen.add((k, i))
        used_dirs.add(round(float(degs[k] % 180.0), 3))
        used_sq.add(int(i))
        t = ptype[k, i]
        if t == 1:
            j = int(parg[k, i]); props.append((float(degs[k]), int(j), int(i)))
            back(k, j, depth + 1)
        elif t == 2:
            q = int(parg[k, i])
            mixes.append((int(i), float(degs[m1[q]]), float(degs[m2[q]]), float(degs[k])))
            back(int(m1[q]), i, depth + 1); back(int(m2[q]), i, depth + 1)
    back(k0, i0); back(int(negk[k0]), i0)
    nonaxis = sorted({d for d in used_dirs if min(abs(d), abs(d - 90), abs(d - 180)) > 0.01})
    return dict(bound=float(bd), slack=float(L - bd), tight_gap=float(gap0), P1=float(P1), wfac=float(wfac[k0]),
                dir=float(degs[k0] % 180.0), center=int(i0),
                squares=sorted(used_sq), dirs=sorted(used_dirs), nonaxis=nonaxis, n_mix=len(mixes),
                mixes=[(i, round(x, 3), round(y, 3), round(z, 3)) for i, x, y, z in mixes],
                n_dirs_available=int(K))
