"""S6 constrained core (copied from phase1/C/code/core.py; added tilt penalty for squares with cm=1 and wall pins).\nOriginal doc: exact unit squares, octagon (SAT) penetration-depth energy, numba L-BFGS.

Pose vector X = [x_0..x_{n-1}, y_0..y_{n-1}, t_0..t_{n-1}] (+ L at index 3n in penalty mode).
Square i = centre (x_i,y_i) + R(t_i)[-1/2,1/2]^2.  Container [0,L]^2.

Pair penetration depth (exact for two unit squares, Minkowski sum is a tangential octagon):
    depth_ij = 1/2 + h(t_j - t_i) - max(|u_i.d|, |w_i.d|, |u_j.d|, |w_j.d|),   d = c_j - c_i,
    h(D) = (|cos D| + |sin D|)/2,  u = (cos t, sin t), w = (-sin t, cos t).
    depth <= 0  <=>  closed squares have disjoint interiors (contact allowed).
Wall: square i occupies [x_i - h(t_i), x_i + h(t_i)] in x (same in y).
Energy E = sum_pairs max(0,depth)^2 + sum_walls max(0,violation)^2.
"""
import numpy as np
from numba import njit
import math
HALFPI = math.pi / 2


@njit(cache=True, fastmath=False)
def efg(X, n, L, withL, mu, G, cm, tau, pins, sm):
    """fixed-L energy (withL=0) or penalty F = L + mu*E with L = X[3n] (withL=1). Fills gradient G."""
    for q in range(G.shape[0]):
        G[q] = 0.0
    if withL == 1:
        L = X[3 * n]
    E = 0.0
    dEdL = 0.0
    n2 = 2 * n
    for i in range(n):
        t = X[n2 + i]
        c = math.cos(t)
        s = math.sin(t)
        sc = 1.0 if c >= 0.0 else -1.0
        ss = 1.0 if s >= 0.0 else -1.0
        h = 0.5 * (abs(c) + abs(s))
        dh = 0.5 * (-sc * s + ss * c)
        for ax in range(2):
            p = X[ax * n + i]
            v = h - p
            if v > 0.0:
                E += v * v
                G[ax * n + i] -= 2.0 * v
                G[n2 + i] += 2.0 * v * dh
            v = p + h - L
            if v > 0.0:
                E += v * v
                G[ax * n + i] += 2.0 * v
                G[n2 + i] += 2.0 * v * dh
                dEdL -= 2.0 * v
            # wall pins (equality: contact with low wall / high wall)
            if pins[i, 2 * ax] == 1:
                v = p - h
                E += v * v
                G[ax * n + i] += 2.0 * v
                G[n2 + i] -= 2.0 * v * dh
            if pins[i, 2 * ax + 1] == 1:
                v = p + h - L
                E += v * v
                G[ax * n + i] += 2.0 * v
                G[n2 + i] += 2.0 * v * dh
                dEdL -= 2.0 * v
        if sm[i] == 1:
            # R0 slot relaxation: depth of the square beyond the ring strip boundary (distance 1 from a wall)
            # must be <= (g/2)|sin 2t| with g = L - 4 (widest possible slot).
            s2 = math.sin(2.0 * t)
            c2 = math.cos(2.0 * t)
            as2 = abs(s2)
            sg2 = 1.0 if s2 >= 0.0 else -1.0
            g = L - 4.0
            allow = 0.5 * g * as2
            dallow_dt = g * sg2 * c2
            for ax in range(2):
                p = X[ax * n + i]
                dep = 1.0 - (p - h)
                if dep > 0.0:
                    v = dep - allow
                    if v > 0.0:
                        E += v * v
                        G[ax * n + i] -= 2.0 * v
                        G[n2 + i] += 2.0 * v * (dh - dallow_dt)
                        dEdL -= 2.0 * v * 0.5 * as2
                dep = (p + h) - (L - 1.0)
                if dep > 0.0:
                    v = dep - allow
                    if v > 0.0:
                        E += v * v
                        G[ax * n + i] += 2.0 * v
                        G[n2 + i] += 2.0 * v * (dh - dallow_dt)
                        dEdL += 2.0 * v * (-1.0 - 0.5 * as2)
        if cm[i] == 1:
            q = t / HALFPI
            tf = t - HALFPI * math.floor(q + 0.5)
            atf = abs(tf)
            v = atf - tau
            if v > 0.0:
                E += v * v
                G[n2 + i] += 2.0 * v * (1.0 if tf >= 0.0 else -1.0)
    for i in range(n):
        xi = X[i]
        yi = X[n + i]
        ti = X[n2 + i]
        ci = math.cos(ti)
        si = math.sin(ti)
        for j in range(i + 1, n):
            dx = X[j] - xi
            dy = X[n + j] - yi
            if dx * dx + dy * dy >= 2.0:
                continue
            tj = X[n2 + j]
            cj = math.cos(tj)
            sj = math.sin(tj)
            D = tj - ti
            cD = math.cos(D)
            sD = math.sin(D)
            scD = 1.0 if cD >= 0.0 else -1.0
            ssD = 1.0 if sD >= 0.0 else -1.0
            h = 0.5 * (abs(cD) + abs(sD))
            p1 = ci * dx + si * dy
            p2 = -si * dx + ci * dy
            p3 = cj * dx + sj * dy
            p4 = -sj * dx + cj * dy
            a = 1
            pm = abs(p1)
            if abs(p2) > pm:
                a = 2
                pm = abs(p2)
            if abs(p3) > pm:
                a = 3
                pm = abs(p3)
            if abs(p4) > pm:
                a = 4
                pm = abs(p4)
            depth = 0.5 + h - pm
            if depth <= 0.0:
                continue
            E += depth * depth
            g = 2.0 * depth
            dh = 0.5 * (-scD * sD + ssD * cD)
            G[n2 + j] += g * dh
            G[n2 + i] -= g * dh
            if a == 1:
                sg = 1.0 if p1 >= 0.0 else -1.0
                axx = ci
                axy = si
                G[n2 + i] -= g * sg * p2
            elif a == 2:
                sg = 1.0 if p2 >= 0.0 else -1.0
                axx = -si
                axy = ci
                G[n2 + i] += g * sg * p1
            elif a == 3:
                sg = 1.0 if p3 >= 0.0 else -1.0
                axx = cj
                axy = sj
                G[n2 + j] -= g * sg * p4
            else:
                sg = 1.0 if p4 >= 0.0 else -1.0
                axx = -sj
                axy = cj
                G[n2 + j] += g * sg * p3
            G[j] -= g * sg * axx
            G[n + j] -= g * sg * axy
            G[i] += g * sg * axx
            G[n + i] += g * sg * axy
    if withL == 1:
        for q in range(3 * n):
            G[q] *= mu
        G[3 * n] = 1.0 + mu * dEdL
        return L + mu * E
    return E


@njit(cache=True)
def lbfgs(X, n, L, withL, mu, maxiter, ftarget, m, cm, tau, pins, sm, relwin=0.0):
    """in-place L-BFGS with Armijo backtracking. returns (f, iterations)."""
    dim = X.shape[0]
    S = np.zeros((m, dim))
    Yv = np.zeros((m, dim))
    rho = np.zeros(m)
    al = np.zeros(m)
    G = np.empty(dim)
    Gn = np.empty(dim)
    Xn = np.empty(dim)
    q = np.empty(dim)
    f = efg(X, n, L, withL, mu, G, cm, tau, pins, sm)
    fh = np.empty(64)
    cnt = 0
    head = 0
    nstall = 0
    it = 0
    resets = 0
    while it < maxiter:
        if f <= ftarget:
            break
        gmax = 0.0
        for k in range(dim):
            if abs(G[k]) > gmax:
                gmax = abs(G[k])
        if gmax < 1e-300:
            break
        for k in range(dim):
            q[k] = G[k]
        for kk in range(cnt):
            idx = (head - 1 - kk) % m
            sq = 0.0
            for k in range(dim):
                sq += S[idx, k] * q[k]
            al[idx] = rho[idx] * sq
            for k in range(dim):
                q[k] -= al[idx] * Yv[idx, k]
        if cnt > 0:
            idx = (head - 1) % m
            sy = 0.0
            yy = 0.0
            for k in range(dim):
                sy += S[idx, k] * Yv[idx, k]
                yy += Yv[idx, k] * Yv[idx, k]
            gamma = sy / yy
        else:
            gamma = 0.05 / gmax
        for k in range(dim):
            q[k] *= gamma
        for kk in range(cnt - 1, -1, -1):
            idx = (head - 1 - kk) % m
            b = 0.0
            for k in range(dim):
                b += Yv[idx, k] * q[k]
            b *= rho[idx]
            for k in range(dim):
                q[k] += S[idx, k] * (al[idx] - b)
        gd = 0.0
        for k in range(dim):
            gd -= G[k] * q[k]
        if gd >= 0.0:
            cnt = 0
            for k in range(dim):
                q[k] = G[k] * 0.05 / gmax
            gd = 0.0
            for k in range(dim):
                gd -= G[k] * q[k]
        a = 1.0
        ok = False
        fn = f
        for ls in range(50):
            for k in range(dim):
                Xn[k] = X[k] - a * q[k]
            fn = efg(Xn, n, L, withL, mu, Gn, cm, tau, pins, sm)
            if fn <= f + 1e-4 * a * gd:
                ok = True
                break
            a *= 0.5
        if not ok:
            if cnt == 0 or resets > 5:
                break
            cnt = 0
            resets += 1
            continue
        sy = 0.0
        ss_ = 0.0
        yy = 0.0
        for k in range(dim):
            sk = Xn[k] - X[k]
            yk = Gn[k] - G[k]
            sy += sk * yk
            ss_ += sk * sk
            yy += yk * yk
        if sy > 1e-12 * math.sqrt(ss_ * yy) and sy > 0.0:
            for k in range(dim):
                S[head, k] = Xn[k] - X[k]
                Yv[head, k] = Gn[k] - G[k]
            rho[head] = 1.0 / sy
            head = (head + 1) % m
            if cnt < m:
                cnt += 1
        if f - fn <= 1e-13 * abs(f) + 1e-300:
            nstall += 1
        else:
            nstall = 0
        for k in range(dim):
            X[k] = Xn[k]
            G[k] = Gn[k]
        f = fn
        fh[it % 64] = f
        it += 1
        if nstall > 25:
            break
        if relwin > 0.0 and it >= 64 and f > 0.0:
            fold = fh[it % 64]
            if fold - f < relwin * fold:
                break
    return f, it


@njit(cache=True)
def sep_min(X, n, L):
    """min over pairs of -depth (>=0 feasible) and min wall slack; float SAT."""
    n2 = 2 * n
    worst = 1e9
    for i in range(n):
        t = X[n2 + i]
        h = 0.5 * (abs(math.cos(t)) + abs(math.sin(t)))
        for ax in range(2):
            p = X[ax * n + i]
            v = p - h
            if v < worst:
                worst = v
            v = L - p - h
            if v < worst:
                worst = v
    for i in range(n):
        ti = X[n2 + i]
        ci = math.cos(ti)
        si = math.sin(ti)
        for j in range(i + 1, n):
            dx = X[j] - X[i]
            dy = X[n + j] - X[n + i]
            if dx * dx + dy * dy >= 2.25:
                continue
            tj = X[n2 + j]
            cj = math.cos(tj)
            sj = math.sin(tj)
            D = tj - ti
            h = 0.5 * (abs(math.cos(D)) + abs(math.sin(D)))
            pm = max(abs(ci * dx + si * dy), abs(-si * dx + ci * dy), abs(cj * dx + sj * dy), abs(-sj * dx + cj * dy))
            v = pm - 0.5 - h
            if v < worst:
                worst = v
    return worst


@njit(cache=True)
def pair_gaps(X, n):
    """full matrix of SAT gaps (-depth); +inf on diagonal."""
    n2 = 2 * n
    M = np.full((n, n), np.inf)
    for i in range(n):
        ti = X[n2 + i]
        ci = math.cos(ti)
        si = math.sin(ti)
        for j in range(i + 1, n):
            dx = X[j] - X[i]
            dy = X[n + j] - X[n + i]
            tj = X[n2 + j]
            cj = math.cos(tj)
            sj = math.sin(tj)
            D = tj - ti
            h = 0.5 * (abs(math.cos(D)) + abs(math.sin(D)))
            pm = max(abs(ci * dx + si * dy), abs(-si * dx + ci * dy), abs(cj * dx + sj * dy), abs(-sj * dx + cj * dy))
            M[i, j] = pm - 0.5 - h
            M[j, i] = M[i, j]
    return M


def bbox_side(X, n):
    t = X[2 * n:3 * n]
    h = 0.5 * (np.abs(np.cos(t)) + np.abs(np.sin(t)))
    x, y = X[:n], X[n:2 * n]
    return max((x + h).max() - (x - h).min(), (y + h).max() - (y - h).min())


def normalize(X, n):
    """translate so the bbox touches 0 on both axes; returns (X', side)."""
    X = X.copy()
    t = X[2 * n:3 * n]
    h = 0.5 * (np.abs(np.cos(t)) + np.abs(np.sin(t)))
    X[:n] -= (X[:n] - h).min()
    X[n:2 * n] -= (X[n:2 * n] - h).min()
    return X, bbox_side(X, n)
