"""C4: multi-angle layered chains with OFF-CORNER turns (exact mixing rule), FLOAT census tool.
Derived from multichain.py (C3).  Differences: (i) turn rule with the exact support-function term
  pi_i(d) >= alpha pi_i(d1) + beta pi_i(d2) + (alpha w_i(d1) + beta w_i(d2) - w_i(d))/2 + L*(alpha m(d1)+beta m(d2)-m(d)),
  valid at every point of the square (a_i(d) = d.c_i - w_i(d)/2 is affine in the centre);
(ii) propagation without tolerance slop: pi_i(d) >= pi_j(d) + w_j(d) - max(0, b_j(d) - a_i(d)) (exactly valid for the
  given float configuration); (iii) turn pairs restricted to angle(d1,d2) in [30,150] deg (alpha+beta <= 2) for stability.

Original C3 docstring:

Directions D = {+-e_x, +-e_y} u {+-n_g, +-n_g^perp : g a tilt group (|tilt| > 0.05 deg) of the configuration}.
For a square i and direction d let a_i(d) = min_{p in i} d.p, b_i(d) = max, w_i(d) = b - a, and for the container
cmin(d) = L*m(d), m(d) = min(0,d_x)+min(0,d_y); cwidth(d) = L*(|d_x|+|d_y|).
Potential pi_i(d) = certified lower bound on a_i(d) - cmin(d), kept as an affine function p0 + p1*L of L.
Rules (all valid for every packing in which the used separations hold):
  (base)  pi_i(d) >= 0                                 [container]
  (prop)  pi_i(d) >= pi_j(d) + w_j(d)   if b_j(d) <= a_i(d) (+tol)  [j, i separated by a line normal to d]
  (turn)  pi_i(d) >= alpha pi_i(d1) + beta pi_i(d2) + L*(alpha m(d1) + beta m(d2) - m(d))
          if d = alpha d1 + beta d2 with alpha, beta > 0   [min is superadditive; the rule is TIGHT iff d1 and d2
          are minimised at a common point of square i, i.e. both incoming chains arrive at the same corner: the
          chain "turns at a corner" of square i]
Chain bound: for every d, i:  pi_i(d) + w_i(d) + pi_i(-d) <= cwidth(d)  ->  L >= (P0 + w)/(|d_x|+|d_y| - P1).
The straight layered chain (cclib) is the special case where the only turns are e_x, e_y -> u (anchor blocks).
Note: the stronger exact rule (adding (alpha w_i(d1)+beta w_i(d2)-w_i(d))/2) is also valid but creates zero-gain
cycles that are numerically unstable in floating point (see multichain_clamped_unused.py); it is NOT used here.
"""
import math
import numpy as np
import numba
from cclib import verts, signed_tilt_deg


@numba.njit(cache=True)
def _mc_solve(a, w, Lval, mfac, mixk, mixk1, mixk2, mixa, mixb, tol, maxsweep):
    K, n = a.shape
    p0 = np.zeros((K, n)); p1 = np.zeros((K, n))
    ptype = np.zeros((K, n), np.int64)   # 0 base, 1 prop, 2 turn
    parg = np.full((K, n), -1, np.int64)
    b = a + w
    nm = mixk.shape[0]
    nsweep = 0
    for sweep in range(maxsweep):
        nsweep += 1
        changed = False
        for k in range(K):
            order = np.argsort(a[k])
            for ii in range(n):
                i = order[ii]
                cur = p0[k, i] + p1[k, i] * Lval
                for j in range(n):
                    if j != i and b[k, j] <= a[k, i] + tol:
                        ov = b[k, j] - a[k, i]
                        if ov < 0.0:
                            ov = 0.0
                        v0 = p0[k, j] + w[k, j] - ov; v1 = p1[k, j]
                        if v0 + v1 * Lval > cur + 1e-10:
                            p0[k, i] = v0; p1[k, i] = v1; cur = v0 + v1 * Lval
                            ptype[k, i] = 1; parg[k, i] = j; changed = True
        for q in range(nm):
            k = mixk[q]; k1 = mixk1[q]; k2 = mixk2[q]; al = mixa[q]; be = mixb[q]
            for i in range(n):
                v0 = al * p0[k1, i] + be * p0[k2, i] + 0.5 * (al * w[k1, i] + be * w[k2, i] - w[k, i])
                v1 = al * p1[k1, i] + be * p1[k2, i] + al * mfac[k1] + be * mfac[k2] - mfac[k]
                if v0 + v1 * Lval > p0[k, i] + p1[k, i] * Lval + 1e-10:
                    p0[k, i] = v0; p1[k, i] = v1; ptype[k, i] = 2; parg[k, i] = q; changed = True
        if not changed:
            break
    return p0, p1, ptype, parg, nsweep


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


def multichain(P, L, tol=1e-7, extra_deg=(), maxsweep=200):  # C4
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
                cg = float(D[k1] @ D[k2])
                if al > 1e-9 and be > 1e-9 and abs(cg) <= math.cos(math.radians(30.0)) + 1e-12:
                    mk.append(k); m1.append(k1); m2.append(k2); ma.append(al); mb.append(be)
    mk = np.array(mk, np.int64); m1 = np.array(m1, np.int64); m2 = np.array(m2, np.int64)
    ma = np.array(ma); mb = np.array(mb)
    p0, p1, ptype, parg, nsweep = _mc_solve(a, w, float(L), mfac, mk, m1, m2, ma, mb, tol, maxsweep)
    best = (-1.0, None)
    for k in range(K):
        kn = negk[k]
        P0 = p0[k] + w[k] + p0[kn]
        P1 = p1[k] + p1[kn]
        den = wfac[k] - P1
        for i in range(len(P)):
            if den[i] > 1e-3:
                bd = P0[i] / den[i]
                if bd > best[0]:
                    best = (bd, (k, i))
    bd, (k0, i0) = best
    used_sq, used_dirs, turns = set(), set(), []
    seen = set()

    def back(k, i, depth=0):
        if (k, i) in seen or depth > 400:
            return
        seen.add((k, i))
        used_dirs.add(round(float(degs[k] % 180.0), 3))
        used_sq.add(int(i))
        t = ptype[k, i]
        if t == 1:
            back(k, int(parg[k, i]), depth + 1)
        elif t == 2:
            q = int(parg[k, i])
            turns.append((int(i), float(degs[m1[q]]), float(degs[m2[q]]), float(degs[k])))
            back(int(m1[q]), i, depth + 1); back(int(m2[q]), i, depth + 1)
    back(k0, i0); back(int(negk[k0]), i0)
    nonaxis = sorted({d for d in used_dirs if min(abs(d), abs(d - 90), abs(d - 180)) > 0.01})
    return dict(bound=float(bd), slack=float(L - bd), dir=float(degs[k0] % 180.0), center=int(i0),
                squares=sorted(used_sq), dirs=sorted(used_dirs), nonaxis=nonaxis, n_turn=len(turns),
                turns=[(i, round(x, 3), round(y, 3), round(z, 3)) for i, x, y, z in turns],
                n_dirs_available=int(K), nsweep=int(nsweep), converged=bool(nsweep < maxsweep))
