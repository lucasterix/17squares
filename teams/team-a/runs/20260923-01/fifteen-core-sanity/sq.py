"""Float DISCOVERY engine (not a certificate): penalty optimisation of ACTUAL
packings of 17 unit squares in [0,L]^2.

Overlap measure (exact for two unit squares, by the separating-axis theorem):
  for squares i,j with centres c_i,c_j, angles th_i,th_j, d = c_i - c_j,
  Delta = th_i - th_j,
      depth_ij = H(Delta) - max(|u_i.d|,|v_i.d|,|u_j.d|,|v_j.d|),
      H(Delta) = (1 + |cos Delta| + |sin Delta|)/2,
  where u=(cos th, sin th), v=(-sin th, cos th).  The four candidate axes are the
  edge normals; for convex polygons the interiors are disjoint iff some edge
  normal weakly separates, i.e. iff depth_ij <= 0.
Containment: w_k = (|cos th_k|+|sin th_k|)/2 is the half-extent in x and in y;
  violations w-cx, cx+w-L, w-cy, cy+w-L (positive part).
Energy E = sum depth_+^2 + sum containment_+^2.

Variables: per square (cx, cy, phi).  Core squares (index < NCORE) have
th = TMAX*sin(phi), so |th| <= TMAX = 1/64 rad EXACTLY in the parametrisation
(unsigned tilt <= 1/64 because the distance of th to the nearest multiple of
pi/2 is <= |th|).  Free squares have th = phi.
"""
import math

TMAX = 1.0 / 64.0
N = 17
# Optional forced-range free squares: FORCED[k] = (a, b) means th_k = a + b*sin(phi_k)
# (used only by the 'forced' search family to probe the F <= D regime).
FORCED = {}


def angles(x, ncore):
    th = []
    for k in range(N):
        p = x[3 * k + 2]
        if k < ncore:
            th.append(TMAX * math.sin(p))
        elif k in FORCED:
            a, b = FORCED[k]
            th.append(a + b * math.sin(p))
        else:
            th.append(p)
    return th


def dth_dphi(k, p, ncore):
    if k < ncore:
        return TMAX * math.cos(p)
    if k in FORCED:
        return FORCED[k][1] * math.cos(p)
    return 1.0


def energy_grad(x, L, ncore, want_grad=True, detail=False):
    """Return (E, grad_x, dE/dL[, detail list])."""
    th = angles(x, ncore)
    cs = [math.cos(t) for t in th]
    sn = [math.sin(t) for t in th]
    g = [0.0] * (3 * N) if want_grad else None
    gth = [0.0] * N
    gL = 0.0
    E = 0.0
    det = []
    # containment
    for k in range(N):
        c, s = cs[k], sn[k]
        ac, as_ = abs(c), abs(s)
        w = 0.5 * (ac + as_)
        dw = 0.5 * ((-s if c >= 0 else s) + (c if s >= 0 else -c))
        cx, cy = x[3 * k], x[3 * k + 1]
        for idx, viol, sgn, isL in (
            (0, w - cx, -1.0, False), (0, cx + w - L, 1.0, True),
            (1, w - cy, -1.0, False), (1, cy + w - L, 1.0, True)):
            if viol > 0:
                E += viol * viol
                if detail:
                    det.append(("wall", k, idx, isL, viol))
                if want_grad:
                    g[3 * k + idx] += 2 * viol * sgn
                    gth[k] += 2 * viol * dw
                    if isL:
                        gL -= 2 * viol
    # pairs
    for i in range(N):
        xi, yi = x[3 * i], x[3 * i + 1]
        ci, si = cs[i], sn[i]
        for j in range(i + 1, N):
            dx = xi - x[3 * j]
            dy = yi - x[3 * j + 1]
            if dx * dx + dy * dy >= 2.0:
                continue
            cj, sj = cs[j], sn[j]
            D = th[i] - th[j]
            cD, sD = math.cos(D), math.sin(D)
            H = 0.5 * (1.0 + abs(cD) + abs(sD))
            p1 = ci * dx + si * dy      # u_i.d
            p2 = -si * dx + ci * dy     # v_i.d
            p3 = cj * dx + sj * dy      # u_j.d
            p4 = -sj * dx + cj * dy     # v_j.d
            a = (abs(p1), abs(p2), abs(p3), abs(p4))
            m = max(a)
            dep = H - m
            if dep <= 0:
                continue
            E += dep * dep
            if detail:
                det.append(("pair", i, j, dep))
            if not want_grad:
                continue
            f = 2 * dep
            dH = 0.5 * ((-sD if cD >= 0 else sD) + (cD if sD >= 0 else -cD))
            gth[i] += f * dH
            gth[j] -= f * dH
            k = a.index(m)
            if k == 0:
                s = 1.0 if p1 >= 0 else -1.0
                ax, ay = ci, si
                gth[i] -= f * s * p2          # d(u_i.d)/dth_i = v_i.d
            elif k == 1:
                s = 1.0 if p2 >= 0 else -1.0
                ax, ay = -si, ci
                gth[i] -= f * s * (-p1)       # d(v_i.d)/dth_i = -u_i.d
            elif k == 2:
                s = 1.0 if p3 >= 0 else -1.0
                ax, ay = cj, sj
                gth[j] -= f * s * p4
            else:
                s = 1.0 if p4 >= 0 else -1.0
                ax, ay = -sj, cj
                gth[j] -= f * s * (-p3)
            # d(-m)/dd = -s*axis ; d/dc_i = +, d/dc_j = -
            g[3 * i] -= f * s * ax
            g[3 * i + 1] -= f * s * ay
            g[3 * j] += f * s * ax
            g[3 * j + 1] += f * s * ay
    if want_grad:
        for k in range(N):
            p = x[3 * k + 2]
            g[3 * k + 2] = gth[k] * dth_dphi(k, p, ncore)
    if detail:
        return E, g, gL, det
    return E, g, gL


def lbfgs(fun, x0, maxit=3000, m=12, gtol=1e-12, ftol=1e-16):
    """Minimal L-BFGS with Armijo backtracking. fun(x)->(f, grad)."""
    x = list(x0)
    f, g = fun(x)
    S, Y, R = [], [], []
    n = len(x)
    for it in range(maxit):
        gn = math.sqrt(sum(v * v for v in g))
        if gn < gtol:
            break
        q = list(g)
        al = []
        for s, y, r in reversed(list(zip(S, Y, R))):
            a = r * sum(s[k] * q[k] for k in range(n))
            al.append(a)
            for k in range(n):
                q[k] -= a * y[k]
        if S:
            s, y = S[-1], Y[-1]
            gam = sum(s[k] * y[k] for k in range(n)) / sum(y[k] * y[k] for k in range(n))
        else:
            gam = 1e-3 / max(gn, 1e-300)
        z = [gam * v for v in q]
        for (s, y, r), a in zip(zip(S, Y, R), reversed(al)):
            b = r * sum(y[k] * z[k] for k in range(n))
            for k in range(n):
                z[k] += s[k] * (a - b)
        d = [-v for v in z]
        slope = sum(d[k] * g[k] for k in range(n))
        if slope >= 0:
            d = [-v for v in g]
            slope = -gn * gn
            S, Y, R = [], [], []
        t = 1.0
        ok = False
        for _ in range(40):
            xn = [x[k] + t * d[k] for k in range(n)]
            fn, gnw = fun(xn)
            if fn <= f + 1e-4 * t * slope:
                ok = True
                break
            t *= 0.5
        if not ok:
            break
        s = [xn[k] - x[k] for k in range(n)]
        y = [gnw[k] - g[k] for k in range(n)]
        sy = sum(s[k] * y[k] for k in range(n))
        df = f - fn
        x, f, g = xn, fn, gnw
        if sy > 1e-18:
            S.append(s); Y.append(y); R.append(1.0 / sy)
            if len(S) > m:
                S.pop(0); Y.pop(0); R.pop(0)
        if df < ftol * max(1.0, abs(f)) and it > 20:
            break
    return x, f


def minimize_L(x0, L0, ncore, mus=(1e1, 1e2, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8), maxit=2500):
    """Joint penalty: minimise L + mu*E over (x, L) for increasing mu."""
    z = list(x0) + [L0]

    def fun_mu(mu):
        def f(z):
            E, g, gL = energy_grad(z[:-1], z[-1], ncore)
            return z[-1] + mu * E, [mu * v for v in g] + [1.0 + mu * gL]
        return f

    for mu in mus:
        z, _ = lbfgs(fun_mu(mu), z, maxit=maxit)
    return z[:-1], z[-1]


def feasibilize(x, L, ncore, maxit=4000):
    """Minimise E alone at fixed L."""
    def f(z):
        E, g, _ = energy_grad(z, L, ncore)
        return E, g
    z, E = lbfgs(f, x, maxit=maxit, gtol=1e-18, ftol=0.0)
    return z, E


def max_viol(x, L, ncore):
    E, _, _, det = energy_grad(x, L, ncore, want_grad=False, detail=True)
    mv = max([d[-1] for d in det], default=0.0)
    return E, mv, det


def tight_profile(x, L, ncore, tol=1e-4):
    """Near-tight atoms: pairs with depth > -tol, walls with slack < tol."""
    th = angles(x, ncore)
    out = []
    for k in range(N):
        w = 0.5 * (abs(math.cos(th[k])) + abs(math.sin(th[k])))
        cx, cy = x[3 * k], x[3 * k + 1]
        for name, sl in (("W", cx - w), ("E", L - cx - w), ("S", cy - w), ("N", L - cy - w)):
            if sl < tol:
                out.append(("wall", k, name, sl))
    for i in range(N):
        for j in range(i + 1, N):
            dx = x[3 * i] - x[3 * j]; dy = x[3 * i + 1] - x[3 * j + 1]
            if dx * dx + dy * dy >= 2.0:
                continue
            D = th[i] - th[j]
            H = 0.5 * (1 + abs(math.cos(D)) + abs(math.sin(D)))
            ci, si, cj, sj = math.cos(th[i]), math.sin(th[i]), math.cos(th[j]), math.sin(th[j])
            m = max(abs(ci * dx + si * dy), abs(-si * dx + ci * dy),
                    abs(cj * dx + sj * dy), abs(-sj * dx + cj * dy))
            if H - m > -tol:
                out.append(("pair", i, j, -(H - m)))
    return out


def compress(x, L, ncore, delta=1e-3, dmin=1e-8, etol=1e-22, maxsteps=200):
    """Fixed-L feasibility descent: repeatedly shrink L (scaling centres),
    re-minimise E at the new L; accept when E < etol.  Returns the smallest
    accepted (x, L).  Input (x, L) should be (near-)feasible."""
    x, E = feasibilize(x, L, ncore)
    if E >= etol:
        # grow until feasible
        for _ in range(60):
            L *= 1.0005
            x, E = feasibilize([v * (1.0005 if k % 3 != 2 else 1.0) for k, v in enumerate(x)], L, ncore)
            if E < etol:
                break
        if E >= etol:
            return x, L, False
    best = (list(x), L)
    steps = 0
    while delta > dmin and steps < maxsteps:
        steps += 1
        Lt = best[1] - delta
        r = Lt / best[1]
        xt = [v * r if k % 3 != 2 else v for k, v in enumerate(best[0])]
        xt, E = feasibilize(xt, Lt, ncore, maxit=3000)
        if E < etol:
            best = (xt, Lt)
            delta *= 1.5
        else:
            delta *= 0.4
    return best[0], best[1], True
