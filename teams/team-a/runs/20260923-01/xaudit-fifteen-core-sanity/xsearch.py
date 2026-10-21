"""Independent FLOAT discovery search (HEURISTIC; proves nothing) for fifteen-core class packings.

Own engine, written without reading or importing the producer's optimiser code paths:
  * fixed-L feasibility: minimise E(X;L) = sum_pairs depth_+^2 + sum_walls viol_+^2 (L-BFGS, Armijo);
    depth = (1+|cos D|+|sin D|)/2 - max(|u_i.d|,|v_i.d|,|u_j.d|,|v_j.d|)  (SAT minimum overlap of two unit squares);
  * L-continuation: from a feasible configuration at L0, shrink L (centres scaled about the origin),
    re-solve, halve the step on failure; the end value is a LOCAL class optimum of that start.
Class constraint: theta_k = (1/64) sin(p_k) for k = 0..14 (|theta_k| <= 1/64 exactly); squares 15, 16 free.
Feasible := E < 1e-20 at that L. Any feasible record with L <= V would be sent to exact rationalisation
(xexact.py); none is expected. Output: one JSON line per start (no configuration unless L <= 4.7071).

Usage: /opt/homebrew/bin/python3 xsearch.py <family> <nstarts> <seed> <out.jsonl> [nproc]
families: sep, same, rowmix, noisy, rand, both45
"""
import json, math, random, sys, time
from multiprocessing import Pool

N = 17
NC = 15
DEL = 1.0 / 64
FIX = None
V = 11689 / 2500


def unpack(X):
    th = []
    for k in range(N):
        p = X[3 * k + 2]
        th.append(DEL * math.sin(p) if k < NC else (FIX[k - NC] if FIX is not None else p))
    return th


def energy(X, L, want_grad=True):
    th = unpack(X)
    cs = [math.cos(t) for t in th]
    sn = [math.sin(t) for t in th]
    G = [0.0] * (3 * N) if want_grad else None
    gth = [0.0] * N
    E = 0.0
    for k in range(N):
        c, s = cs[k], sn[k]
        w = (abs(c) + abs(s)) / 2
        dw = (-math.copysign(1, c) * s + math.copysign(1, s) * c) / 2
        for ax in (0, 1):
            x = X[3 * k + ax]
            v1 = w - x
            if v1 > 0:
                E += v1 * v1
                if want_grad:
                    G[3 * k + ax] -= 2 * v1
                    gth[k] += 2 * v1 * dw
            v2 = x + w - L
            if v2 > 0:
                E += v2 * v2
                if want_grad:
                    G[3 * k + ax] += 2 * v2
                    gth[k] += 2 * v2 * dw
    for i in range(N):
        xi, yi = X[3 * i], X[3 * i + 1]
        for j in range(i + 1, N):
            dx, dy = xi - X[3 * j], yi - X[3 * j + 1]
            if dx * dx + dy * dy >= 2.0:
                continue
            Dl = th[i] - th[j]
            cD, sD = math.cos(Dl), math.sin(Dl)
            S = (1 + abs(cD) + abs(sD)) / 2
            best, bi = -1.0, 0
            projs = (cs[i] * dx + sn[i] * dy, -sn[i] * dx + cs[i] * dy, cs[j] * dx + sn[j] * dy, -sn[j] * dx + cs[j] * dy)
            for q in range(4):
                a = abs(projs[q])
                if a > best:
                    best, bi = a, q
            dep = S - best
            if dep <= 0:
                continue
            E += dep * dep
            if not want_grad:
                continue
            g = 2 * dep
            dS = (-math.copysign(1, cD) * sD + math.copysign(1, sD) * cD) / 2
            gth[i] += g * dS
            gth[j] -= g * dS
            sg = math.copysign(1, projs[bi])
            if bi == 0:
                nx, ny, t, dt = cs[i], sn[i], i, (-sn[i] * dx + cs[i] * dy)
            elif bi == 1:
                nx, ny, t, dt = -sn[i], cs[i], i, -(cs[i] * dx + sn[i] * dy)
            elif bi == 2:
                nx, ny, t, dt = cs[j], sn[j], j, (-sn[j] * dx + cs[j] * dy)
            else:
                nx, ny, t, dt = -sn[j], cs[j], j, -(cs[j] * dx + sn[j] * dy)
            # dep = S - sg*proj ; d(proj)/d(c_i) = n, d(proj)/d(c_j) = -n, d(proj)/d(theta_t) = dt
            G[3 * i] -= g * sg * nx
            G[3 * i + 1] -= g * sg * ny
            G[3 * j] += g * sg * nx
            G[3 * j + 1] += g * sg * ny
            gth[t] -= g * sg * dt
    if want_grad:
        for k in range(N):
            p = X[3 * k + 2]
            G[3 * k + 2] += gth[k] * (DEL * math.cos(p) if k < NC else (0.0 if FIX is not None else 1.0))
    return E, G


def lbfgs(X, L, iters=3000, m=12, tol=1e-24):
    X = list(X)
    E, G = energy(X, L)
    S, Y = [], []
    Eref = E
    for it in range(iters):
        if E < tol:
            break
        if it and it % 150 == 0:          # stagnation at a positive local minimum: give up early
            if E > 0.95 * Eref and E > 1e-16:
                break
            Eref = E
        q = list(G)
        al = []
        for (s, y) in reversed(list(zip(S, Y))):
            rho = 1.0 / sum(a * b for a, b in zip(y, s))
            a = rho * sum(u * v for u, v in zip(s, q))
            al.append((rho, a, s, y))
            q = [qq - a * yy for qq, yy in zip(q, y)]
        if S:
            s, y = S[-1], Y[-1]
            gam = sum(a * b for a, b in zip(s, y)) / sum(b * b for b in y)
        else:
            gam = 1e-2 / max(1e-12, math.sqrt(sum(g * g for g in G)))
        r = [gam * v for v in q]
        for (rho, a, s, y) in reversed(al):
            b = rho * sum(u * v for u, v in zip(y, r))
            r = [rr + ss * (a - b) for rr, ss in zip(r, s)]
        d = [-v for v in r]
        gd = sum(a * b for a, b in zip(G, d))
        if gd >= 0:
            d = [-g for g in G]
            gd = -sum(g * g for g in G)
            S, Y = [], []
        step = 1.0
        while True:
            Xn = [a + step * b for a, b in zip(X, d)]
            En, Gn = energy(Xn, L)
            if En <= E + 1e-4 * step * gd or step < 1e-12:
                break
            step *= 0.5
        if step < 1e-12:
            break
        s = [a - b for a, b in zip(Xn, X)]
        y = [a - b for a, b in zip(Gn, G)]
        if sum(a * b for a, b in zip(s, y)) > 1e-30:
            S.append(s); Y.append(y)
            if len(S) > m:
                S.pop(0); Y.pop(0)
        X, E, G = Xn, En, Gn
    return X, E


def continuation(X, L0, Lmin=4.60, feas=1e-20, step0=0.02, minstep=2e-6, kicks=2, rng=None):
    rng = rng or random.Random(0)
    X, E = lbfgs(X, L0, iters=6000)
    tries = 0
    while E >= feas and tries < 6:
        tries += 1
        X = [v + rng.gauss(0, 0.05) for v in X]
        X, E = lbfgs(X, L0, iters=6000)
    if E >= feas:
        return None, L0, E, X
    L, step, best = L0, step0, (L0, list(X))
    while step >= minstep and L - step > Lmin:
        Lt = L - step
        f = Lt / L
        Xs = list(X)
        for k in range(N):
            Xs[3 * k] *= f
            Xs[3 * k + 1] *= f
        Xt, Et = lbfgs(Xs, Lt, iters=3000)
        kk = 0
        while Et >= feas and kk < kicks and step > 1e-4:
            kk += 1
            Xk = [v + rng.gauss(0, 0.01) for v in Xs]
            Xt, Et = lbfgs(Xk, Lt, iters=3000)
        if Et < feas:
            L, X = Lt, Xt
            best = (L, list(X))
            step *= 1.3
        else:
            step *= 0.5
    return best[0], L0, 0.0, best[1]


def wall_gL(X, L):
    """dE/dL (only the upper walls depend on L)."""
    th = unpack(X)
    g = 0.0
    for k in range(N):
        w = (abs(math.cos(th[k])) + abs(math.sin(th[k]))) / 2
        for ax in (0, 1):
            v2 = X[3 * k + ax] + w - L
            if v2 > 0:
                g -= 2 * v2
    return g


def lbfgs_f(fun, Z, iters=400, m=12):
    """Generic L-BFGS with Armijo backtracking on fun(Z) -> (value, gradient)."""
    Z = list(Z)
    F, G = fun(Z)
    S, Y = [], []
    for it in range(iters):
        q = list(G)
        al = []
        for (s, y) in reversed(list(zip(S, Y))):
            rho = 1.0 / sum(a * b for a, b in zip(y, s))
            a = rho * sum(u * v for u, v in zip(s, q))
            al.append((rho, a, s, y))
            q = [qq - a * yy for qq, yy in zip(q, y)]
        if S:
            s, y = S[-1], Y[-1]
            gam = sum(a * b for a, b in zip(s, y)) / sum(b * b for b in y)
        else:
            gam = 1e-3 / max(1e-12, math.sqrt(sum(g * g for g in G)))
        r = [gam * v for v in q]
        for (rho, a, s, y) in reversed(al):
            b = rho * sum(u * v for u, v in zip(y, r))
            r = [rr + ss * (a - b) for rr, ss in zip(r, s)]
        d = [-v for v in r]
        gd = sum(a * b for a, b in zip(G, d))
        if gd >= 0:
            S, Y = [], []
            continue
        step = 1.0
        while True:
            Zn = [a + step * b for a, b in zip(Z, d)]
            Fn, Gn = fun(Zn)
            if Fn <= F + 1e-4 * step * gd or step < 1e-14:
                break
            step *= 0.5
        if step < 1e-14 or F - Fn < 1e-17:
            break
        s = [a - b for a, b in zip(Zn, Z)]
        y = [a - b for a, b in zip(Gn, G)]
        if sum(a * b for a, b in zip(s, y)) > 1e-30:
            S.append(s); Y.append(y)
            if len(S) > m:
                S.pop(0); Y.pop(0)
        Z, F, G = Zn, Fn, Gn
    return Z, F


MUS = [30, 100, 300, 1e3, 3e3, 1e4, 3e4, 1e5, 1e6, 1e7, 1e8]


def penalty_then_polish(X, L0, rng):
    Z = list(X) + [L0]
    for mu in MUS:
        def fun(Z, mu=mu):
            Xz, L = Z[:-1], Z[-1]
            E, G = energy(Xz, L)
            cap = max(0.0, L - L0)          # soft cap L <= L0: forbids escaping to 5x5-type states
            return L + mu * (E + cap * cap), [mu * g for g in G] + [1.0 + mu * (wall_gL(Xz, L) + 2 * cap)]
        Z, _ = lbfgs_f(fun, Z, iters=500)
    X, Lp = Z[:-1], Z[-1]
    for rel in (1e-6, 1e-5, 1e-4, 1e-3, 1e-2):
        Lf = Lp * (1 + rel)
        Xf, Ef = lbfgs(X, Lf, iters=4000)
        if Ef < 1e-20:
            Lb, _, _, Xb = continuation(Xf, Lf, Lmin=4.5, step0=min(1e-3, Lf * rel), minstep=2e-7, kicks=0, rng=rng)
            return Lp, Lb, Xb
    return Lp, None, X



def grid_start(rng, L0, missing, jitter=0.02):
    """Fifteen cores on a 4x4 grid minus cell `missing`; random slack splits per row and per column."""
    g = L0 - 4
    X = []
    ygap = [rng.random() for _ in range(5)]
    sy = sum(ygap)
    ygap = [g * v / sy for v in ygap]
    yb = []
    acc = ygap[0]
    for r in range(4):
        yb.append(acc)
        acc += 1 + ygap[r + 1]
    for r in range(4):
        xg = [rng.random() for _ in range(5)]
        sx = sum(xg)
        xg = [g * v / sx for v in xg]
        acc = xg[0]
        for k in range(4):
            if (r, k) != missing:
                X += [acc + 0.5 + rng.gauss(0, jitter), yb[r] + 0.5 + rng.gauss(0, jitter), rng.uniform(-1.5, 1.5)]
            acc += 1 + xg[k + 1]
    return X, yb


def channel_grid(rng, L0, missing):
    """Cores on a 4x4 grid minus `missing`, with one wide row channel and one wide column channel."""
    g = L0 - 4
    def split():
        big = rng.randrange(5)
        u = rng.uniform(0.6, 1.0)
        rest = [rng.random() for _ in range(4)]
        sr = sum(rest)
        gaps, it = [], iter(rest)
        for i in range(5):
            gaps.append(g * u if i == big else g * (1 - u) * next(it) / sr)
        return gaps, big
    yg, ybig = split()
    xg, xbig = split()
    X, yb, xb = [], [], []
    acc = yg[0]
    for r in range(4):
        yb.append(acc); acc += 1 + yg[r + 1]
    acc = xg[0]
    for k in range(4):
        xb.append(acc); acc += 1 + xg[k + 1]
    for r in range(4):
        for k in range(4):
            if (r, k) != missing:
                X += [xb[k] + 0.5 + rng.gauss(0, 0.01), yb[r] + 0.5 + rng.gauss(0, 0.01), rng.uniform(-1.5, 1.5)]
    cy = (yb[ybig - 1] + 1 if ybig > 0 else 0) + yg[ybig] / 2
    cx = (xb[xbig - 1] + 1 if xbig > 0 else 0) + xg[xbig] / 2
    cell = (xb[missing[1]] + 0.5, yb[missing[0]] + 0.5)
    return X, cell, (cx, cy)


def make_start(fam, rng, L0):
    missing = (rng.randrange(4), rng.randrange(4))
    if fam.startswith("ch"):   # ch:<lo1>:<hi1>:<lo2>:<hi2>  A in the missing cell, B at the channel crossing
        _, a1, b1, a2, b2 = fam.split(":")
        X, cell, cross = channel_grid(rng, L0, missing)
        deg = math.pi / 180
        X += [cell[0] + rng.gauss(0, 0.05), cell[1] + rng.gauss(0, 0.05), rng.choice((-1, 1)) * rng.uniform(float(a1), float(b1)) * deg]
        X += [cross[0] + rng.gauss(0, 0.05), cross[1] + rng.gauss(0, 0.05), rng.choice((-1, 1)) * rng.uniform(float(a2), float(b2)) * deg]
        return X
    X, yb = grid_start(rng, L0, missing, jitter=0.25 if fam == "noisy" else 0.02)
    mr, mk = missing
    cell = (mk * L0 / 4 + L0 / 8, yb[mr] + 0.5)
    deg = math.pi / 180
    if fam == "sep":      # A in the missing cell (18-45 deg), B at a random channel crossing elsewhere (5-30 deg)
        ex = [(cell[0] + rng.gauss(0, 0.1), cell[1] + rng.gauss(0, 0.1), rng.choice((-1, 1)) * rng.uniform(18, 45) * deg),
              (rng.uniform(0.6, L0 - 0.6), rng.uniform(0.6, L0 - 0.6), rng.choice((-1, 1)) * rng.uniform(5, 30) * deg)]
    elif fam == "same":   # both around the missing cell, (18-45, 2.4-30) deg
        ex = [(cell[0] + rng.gauss(0, 0.25), cell[1] + rng.gauss(0, 0.25), rng.choice((-1, 1)) * rng.uniform(18, 45) * deg),
              (cell[0] + rng.gauss(0, 0.4), cell[1] + rng.gauss(0, 0.4), rng.choice((-1, 1)) * rng.uniform(2.4, 30) * deg)]
    elif fam == "rowmix": # both in the missing row band, spread in x, 5-45 deg
        ex = [(rng.uniform(0.6, L0 - 0.6), cell[1] + rng.gauss(0, 0.2), rng.choice((-1, 1)) * rng.uniform(5, 45) * deg)
              for _ in range(2)]
    elif fam.startswith("fix"):  # fixed exceptional tilts, placed around the missing cell / a random crossing
        ex = [(cell[0] + rng.gauss(0, 0.2), cell[1] + rng.gauss(0, 0.2), 0.0),
              (rng.uniform(0.6, L0 - 0.6), rng.uniform(0.6, L0 - 0.6), 0.0)]
    elif fam == "both45": # two near-45 squares anywhere
        ex = [(rng.uniform(0.7, L0 - 0.7), rng.uniform(0.7, L0 - 0.7), rng.uniform(40, 50) * deg) for _ in range(2)]
    else:                 # noisy / rand: anywhere, any tilt
        ex = [(rng.uniform(0.6, L0 - 0.6), rng.uniform(0.6, L0 - 0.6), rng.uniform(0, 90) * deg) for _ in range(2)]
    for e in ex:
        X += list(e)
    return X


def one(args):
    global FIX
    fam, seed, L0 = args
    rng = random.Random(seed)
    if fam.startswith("fix"):          # fam = fix:<deg1>:<deg2>
        _, a, b = fam.split(":")
        FIX = [float(a) * math.pi / 180, float(b) * math.pi / 180]
    X = make_start(fam, rng, L0)
    t0 = time.time()
    Lpen, Lbest, Xb = penalty_then_polish(X, L0, rng)
    rec = {"fam": fam, "seed": seed, "L0": L0, "L_pen": Lpen, "sec": round(time.time() - t0, 1)}
    if Lbest is None:
        rec.update({"feasible_at_L0": False})
        return rec
    th = unpack(Xb)
    tl = sorted((min(abs(t) % (math.pi / 2), math.pi / 2 - abs(t) % (math.pi / 2)) * 180 / math.pi for t in th[NC:]), reverse=True)
    rec.update({"feasible_at_L0": True, "L": Lbest, "exc_tilts_deg": [round(v, 3) for v in tl],
                "le_V": Lbest <= V, "below_4h": Lbest < 4 + 2 ** -0.5 - 1e-7})
    if Lbest <= 4.7071:
        rec["X"] = Xb
    return rec


if __name__ == "__main__":
    fam, n, seed, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    nproc = int(sys.argv[5]) if len(sys.argv) > 5 else 4
    import os
    L0 = float(os.environ.get("L0", "4.76"))
    tasks = [(fam, seed + i, L0) for i in range(n)]
    with Pool(nproc) as P, open(out, "a") as fo:
        for rec in P.imap_unordered(one, tasks):
            fo.write(json.dumps(rec) + "\n")
            fo.flush()
            print(fam, rec["seed"], rec.get("L"), rec.get("exc_tilts_deg"), rec["sec"], flush=True)
