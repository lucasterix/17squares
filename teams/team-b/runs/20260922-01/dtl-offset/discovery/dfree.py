# DISCOVERY ONLY (floats): joint minimisation over (centres, L) of  L + mu * penalty.
import math, json, sys, random, os
import dgeom as G, dopt

SQ2 = math.sqrt(2.0)


def dSdL(di, t, L):
    if di < 2:
        return 1.0 if 0 < t < L else 0.0
    if di == 2:
        T = SQ2 * L
        return 2 * SQ2 if T / 2 < t < T else 0.0
    return SQ2 if abs(t) < L / SQ2 else 0.0


def pen_with_L(M, X, L):
    """penalty and gradient wrt centres and L (finite difference in L is avoided: analytic)."""
    M.L = L
    F, g = M.pen(X)
    # dF/dL: recompute the L-dependent terms
    gL = 0.0
    m = M.m
    for i in range(M.n):
        h = M.w[i] / 2
        for k in range(2):
            v2 = X[i][k] - (L - h) + m
            if v2 > 0:
                gL -= 2 * v2
    eps = 1e-9
    n = M.n
    for di, u in enumerate(dopt.DIRS):
        cen = [X[i][0] * u[0] + X[i][1] * u[1] for i in range(n)]
        for o in range(n):
            k1, k2, H = M.prof[o][di]
            for kk in (-k2, -k1, k1, k2):
                for side in (-eps, eps):
                    tt = cen[o] + kk + side
                    S, _ = M.section(di, tt)
                    if S <= 0:
                        continue
                    tot = 0.0
                    for i in range(n):
                        a1, a2, Hh = M.prof[i][di]
                        ar = abs(tt - cen[i])
                        if ar >= a2:
                            continue
                        tot += Hh if ar <= a1 else Hh * (a2 - ar) / (a2 - a1)
                    v = tot - S + M.lm
                    if v > 0:
                        gL -= 2 * v * dSdL(di, tt, L)
    return F, g, gL


def free_opt(tilts, X, L, mu, iters=300, keys=('O', 'Z', 'D'), step0=1e-3):
    M = dopt.Model(tilts, L, piece_keys=keys)
    n = len(X)
    x = [c for p in X for c in p] + [L]

    def ev(x):
        Y = [[x[2 * i], x[2 * i + 1]] for i in range(n)]
        F, g, gL = pen_with_L(M, Y, x[-1])
        return x[-1] + mu * F, [mu * c for p in g for c in p] + [1 + mu * gL], F

    phi, gr, F = ev(x)
    S, Yl = [], []
    for it in range(iters):
        q = gr[:]
        al = []
        for s_, y_ in reversed(list(zip(S, Yl))):
            rho = 1.0 / sum(a * b for a, b in zip(y_, s_))
            a = rho * sum(a * b for a, b in zip(s_, q))
            al.append((a, rho, s_, y_))
            q = [qi - a * yi for qi, yi in zip(q, y_)]
        if S:
            gam = sum(a * b for a, b in zip(S[-1], Yl[-1])) / sum(b * b for b in Yl[-1])
        else:
            gam = step0 / max(1e-12, math.sqrt(sum(v * v for v in gr)))
        r = [gam * qi for qi in q]
        for a, rho, s_, y_ in reversed(al):
            b = rho * sum(p * qq for p, qq in zip(y_, r))
            r = [ri + s_i * (a - b) for ri, s_i in zip(r, s_)]
        d = [-ri for ri in r]
        gd = sum(a * b for a, b in zip(gr, d))
        if gd >= 0:
            d = [-v * step0 for v in gr]
            gd = sum(a * b for a, b in zip(gr, d))
            S, Yl = [], []
        step = 1.0
        ok = False
        for _ in range(40):
            xn = [a + step * b for a, b in zip(x, d)]
            pn, gn, Fn = ev(xn)
            if pn <= phi + 1e-4 * step * gd:
                ok = True
                break
            step *= 0.5
        if not ok:
            break
        s_ = [a - b for a, b in zip(xn, x)]
        y_ = [a - b for a, b in zip(gn, gr)]
        if sum(a * b for a, b in zip(s_, y_)) > 1e-18:
            S.append(s_)
            Yl.append(y_)
            if len(S) > 10:
                S.pop(0)
                Yl.pop(0)
        x, phi, gr, F = xn, pn, gn, Fn
    return [[x[2 * i], x[2 * i + 1]] for i in range(n)], x[-1], F


def polish_feasible(tilts, X, L, keys=('O', 'Z', 'D')):
    """find the smallest L' >= L (in steps) at which the fixed-L solver reaches F = 0"""
    Lt = L
    for k in range(60):
        M = dopt.Model(tilts, Lt, piece_keys=keys)
        Y = dopt.scale_to(X, L, Lt)
        Y, F = dopt.lbfgs(M, Y, iters=1500)
        if F <= 1e-18:
            return Lt, Y
        Lt += 2e-5
    return None, None


def run(start, seed=0, jitter=0.0, keys=('O', 'Z', 'D')):
    random.seed(seed)
    d = json.load(open(start))
    tilts = dopt.tilts_E1class()
    X, L = d['X'], d['L']
    X = [[p[0] + random.gauss(0, jitter), p[1] + random.gauss(0, jitter)] for p in X]
    best = None
    for mu in (1e2, 1e3, 1e4, 1e5, 1e6):
        X, L, F = free_opt(tilts, X, L, mu, iters=400, keys=keys)
        print('mu %.0e  L %.6f  F %.3e' % (mu, L, F), flush=True)
    Lf, Y = polish_feasible(tilts, X, L, keys=keys)
    print('feasible at', Lf, flush=True)
    return Lf, Y


if __name__ == '__main__':
    start = sys.argv[1]
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    jitter = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    keys = tuple(sys.argv[4]) if len(sys.argv) > 4 else ('O', 'Z', 'D')
    Lf, Y = run(start, seed, jitter, keys)
    if Lf is not None:
        out = os.path.join(G.HERE, 'runs', 'free_%s_%d.json' % (''.join(keys), seed))
        with open(out, 'w', encoding='utf-8', newline='\n') as f:
            json.dump({'L': Lf, 'X': Y, 'keys': list(keys)}, f)
        print('saved', out)
