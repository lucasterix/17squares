"""G3 constrained core: S6 energy (exact octagon penetration depth, walls) plus general CLASS terms.

Pose vector X = [x_0..x_{n-1}, y_0..y_{n-1}, t_0..t_{n-1}] (+ container side L at index 3n in penalty mode).
Container is [0,L]^2 (class conditions refer to the CONTAINER walls, not the bounding box).

Class terms (all penalties are squared violations, FLOAT):
  tle[i]  : unsigned tilt |fold(t_i)| <= tle[i]           (radians; >= pi/4 means inactive)
  tge[i]  : unsigned tilt |fold(t_i)| >= tge[i]           (radians; 0 means inactive)
  disjunctive exclusion for squares with dj[i]=1: square i must satisfy at least one escape condition
      E_tilt : |fold(t_i)| >= djtau[i]
      E_wall : (mode 0) some flagged wall w has gap_w(i) >= djdel[i]
               (mode 1) every flagged wall w has gap_w(i) >= djdel[i]
    penalty = max(0, min(djtau-tilt, v_wall))^2 where v_wall = min_w (del-gap_w) (mode 0) / max_w (mode 1).
    Walls: 0=W (x=0), 1=E (x=L), 2=S (y=0), 3=N (y=L); gap_W = x-h(t), gap_E = L-x-h(t), ...
  cemp[c] (c=0..3 corners SW,SE,NW,NE), crad: every square keeps Euclidean distance >= crad from corner c.
  cen[i]=1, crho: centre of square i within Euclidean distance crho of the container centre (L/2,L/2).
  cp[i]=1 (cptau, cpr): square i has tilt <= cptau OR signed distance from the container centre point >= cpr.
  nearw[i,w]=1 (neardel): gap of square i to wall w is <= neardel.
"""
import numpy as np
from numba import njit
import math

HALFPI = math.pi / 2


@njit(cache=True)
def _fold(t):
    return t - HALFPI * math.floor(t / HALFPI + 0.5)


@njit(cache=True, fastmath=False)
def efg3(X, n, L, withL, mu, G, tle, tge, dj, djtau, djdel, djw, djmode, cemp, crad, cen, crho, cp, cptau, cpr, nearw, neardel):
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
        tf = _fold(t)
        atf = abs(tf)
        sgt = 1.0 if tf >= 0.0 else -1.0
        if tle[i] < HALFPI / 2:
            v = atf - tle[i]
            if v > 0.0:
                E += v * v
                G[n2 + i] += 2.0 * v * sgt
        if tge[i] > 0.0:
            v = tge[i] - atf
            if v > 0.0:
                E += v * v
                G[n2 + i] -= 2.0 * v * sgt
        if dj[i] == 1:
            # escape violations; choose the smallest (the easiest escape)
            vt = djtau[i] - atf            # >0 means tilt escape violated
            gaps0 = X[i] - h
            gaps1 = L - X[i] - h
            gaps2 = X[n + i] - h
            gaps3 = L - X[n + i] - h
            vw = 1e300 if djmode[i] == 0 else -1e300
            wbest = -1
            for w in range(4):
                if djw[i, w] == 1:
                    if w == 0:
                        gw = gaps0
                    elif w == 1:
                        gw = gaps1
                    elif w == 2:
                        gw = gaps2
                    else:
                        gw = gaps3
                    vv = djdel[i] - gw
                    if djmode[i] == 0:
                        if vv < vw:
                            vw = vv
                            wbest = w
                    else:
                        if vv > vw:
                            vw = vv
                            wbest = w
            if wbest < 0:
                vw = 1e300
            if vt <= vw:
                if vt > 0.0:
                    E += vt * vt
                    G[n2 + i] -= 2.0 * vt * sgt
            else:
                if vw > 0.0:
                    E += vw * vw
                    g2 = 2.0 * vw
                    # d(del - gap)/d(.) = -d gap
                    if wbest == 0:
                        G[i] -= g2
                        G[n2 + i] += g2 * dh
                    elif wbest == 1:
                        G[i] += g2
                        G[n2 + i] += g2 * dh
                        dEdL -= g2
                    elif wbest == 2:
                        G[n + i] -= g2
                        G[n2 + i] += g2 * dh
                    else:
                        G[n + i] += g2
                        G[n2 + i] += g2 * dh
                        dEdL -= g2
        if cen[i] == 1:
            ddx = X[i] - 0.5 * L
            ddy = X[n + i] - 0.5 * L
            dd = math.sqrt(ddx * ddx + ddy * ddy)
            v = dd - crho
            if v > 0.0 and dd > 1e-14:
                E += v * v
                G[i] += 2.0 * v * ddx / dd
                G[n + i] += 2.0 * v * ddy / dd
                dEdL -= v * (ddx + ddy) / dd
        for w in range(4):
            if nearw[i, w] == 1:
                if w == 0:
                    gw = X[i] - h
                elif w == 1:
                    gw = L - X[i] - h
                elif w == 2:
                    gw = X[n + i] - h
                else:
                    gw = L - X[n + i] - h
                v = gw - neardel
                if v > 0.0:
                    E += v * v
                    g2 = 2.0 * v
                    if w == 0:
                        G[i] += g2
                        G[n2 + i] -= g2 * dh
                    elif w == 1:
                        G[i] -= g2
                        G[n2 + i] -= g2 * dh
                        dEdL += g2
                    elif w == 2:
                        G[n + i] += g2
                        G[n2 + i] -= g2 * dh
                    else:
                        G[n + i] -= g2
                        G[n2 + i] -= g2 * dh
                        dEdL += g2
        if cp[i] == 1:
            # signed distance from the container centre (L/2,L/2) to square i
            px = 0.5 * L
            py = 0.5 * L
            dx = px - X[i]
            dy = py - X[n + i]
            u = c * dx + s * dy
            w_ = -s * dx + c * dy
            au = abs(u)
            aw = abs(w_)
            su = 1.0 if u >= 0.0 else -1.0
            sw = 1.0 if w_ >= 0.0 else -1.0
            if au <= 0.5 and aw <= 0.5:
                if au >= aw:
                    dist = au - 0.5
                    ddu = su
                    ddw = 0.0
                else:
                    dist = aw - 0.5
                    ddu = 0.0
                    ddw = sw
            else:
                eu = au - 0.5
                ew = aw - 0.5
                if eu < 0.0:
                    eu = 0.0
                if ew < 0.0:
                    ew = 0.0
                dist = math.sqrt(eu * eu + ew * ew)
                ddu = eu / dist * su
                ddw = ew / dist * sw
            dd_dx = ddu * c - ddw * s
            dd_dy = ddu * s + ddw * c
            dd_dt = ddu * w_ + ddw * (-u)
            vt = atf - cptau          # >0: tilt escape violated (square too steep)
            vd = cpr - dist           # >0: distance escape violated (square covers / is near the centre)
            if vt <= vd:
                if vt > 0.0:
                    E += vt * vt
                    G[n2 + i] += 2.0 * vt * sgt
            else:
                if vd > 0.0:
                    E += vd * vd
                    g2 = -2.0 * vd      # dE/d(dist)
                    G[i] += g2 * (-dd_dx)
                    G[n + i] += g2 * (-dd_dy)
                    G[n2 + i] += g2 * dd_dt
                    dEdL += g2 * 0.5 * (dd_dx + dd_dy)
        for cc in range(4):
            if cemp[cc] == 1:
                px = 0.0 if (cc == 0 or cc == 2) else L
                py = 0.0 if (cc == 0 or cc == 1) else L
                dx = px - X[i]
                dy = py - X[n + i]
                u = c * dx + s * dy
                w_ = -s * dx + c * dy
                eu = abs(u) - 0.5
                ew = abs(w_) - 0.5
                if eu < 0.0:
                    eu = 0.0
                if ew < 0.0:
                    ew = 0.0
                dist = math.sqrt(eu * eu + ew * ew)
                v = crad - dist
                if v > 0.0 and dist > 1e-14:
                    E += v * v
                    # d dist / d(point-rel) ; point relative p = corner - centre, rotated
                    su = 1.0 if u >= 0.0 else -1.0
                    sw = 1.0 if w_ >= 0.0 else -1.0
                    ddu = eu / dist * su
                    ddw = ew / dist * sw
                    # u = c dx + s dy ; w = -s dx + c dy ; dx = px - x
                    dd_dx = ddu * c - ddw * s        # d dist / d dx
                    dd_dy = ddu * s + ddw * c
                    dd_dt = ddu * w_ + ddw * (-u)     # du/dt = -s dx + c dy = w ; dw/dt = -c dx - s dy = -u
                    g2 = -2.0 * v
                    G[i] += g2 * (-dd_dx)
                    G[n + i] += g2 * (-dd_dy)
                    G[n2 + i] += g2 * dd_dt
                    if px > 0.0:
                        dEdL += g2 * dd_dx
                    if py > 0.0:
                        dEdL += g2 * dd_dy
                elif v > 0.0:
                    E += v * v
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
def lbfgs3(X, n, L, withL, mu, maxiter, ftarget, m, tle, tge, dj, djtau, djdel, djw, djmode, cemp, crad, cen, crho, cp, cptau, cpr, nearw, neardel):
    dim = X.shape[0]
    S = np.zeros((m, dim))
    Yv = np.zeros((m, dim))
    rho = np.zeros(m)
    al = np.zeros(m)
    G = np.empty(dim)
    Gn = np.empty(dim)
    Xn = np.empty(dim)
    q = np.empty(dim)
    f = efg3(X, n, L, withL, mu, G, tle, tge, dj, djtau, djdel, djw, djmode, cemp, crad, cen, crho, cp, cptau, cpr, nearw, neardel)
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
            fn = efg3(Xn, n, L, withL, mu, Gn, tle, tge, dj, djtau, djdel, djw, djmode, cemp, crad, cen, crho, cp, cptau, cpr, nearw, neardel)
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
        it += 1
        if nstall > 25:
            break
    return f, it
