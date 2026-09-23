# DISCOVERY ONLY (floating point). Penalty minimisation for R_off witnesses with fixed signed tilts.
# Variables: the 17 centres.  L fixed inside `solve`; continuation in L in `descend`.
import math, json, sys, random, os
import dgeom as G

SQ2 = math.sqrt(2.0)
DIRS = [(1.0, 0.0), (0.0, 1.0), (1 / SQ2, 1 / SQ2), (1 / SQ2, -1 / SQ2)]


class Model:
    def __init__(self, tilts, L, piece_keys=('O', 'Z', 'D'), margin=2e-5, lmargin=2e-5, use_lines=True):
        self.tilts = tilts
        self.n = len(tilts)
        self.L = L
        self.m = margin
        self.lm = lmargin
        self.use_lines = use_lines
        axes = set()
        for d in DIRS:
            axes.add((round(d[0], 15), round(d[1], 15)))
        for (c, s) in tilts:
            for a in ((c, s), (-s, c), (c, -s), (s, c)):
                nrm = math.hypot(*a)
                a = (a[0] / nrm, a[1] / nrm)
                if a[0] < 0 or (a[0] == 0 and a[1] < 0):
                    a = (-a[0], -a[1])
                axes.add((round(a[0], 15), round(a[1], 15)))
        self.axes = sorted(axes)
        # pieces per square
        self.pcs = []
        for (c, s) in tilts:
            P = G.pieces(c, s)
            if 'O' in P:
                keys = [k for k in piece_keys if k in P]
            else:
                keys = ['Q']
            prj = []
            for k in keys:
                poly = P[k]
                prj.append([(min(v[0] * a[0] + v[1] * a[1] for v in poly), max(v[0] * a[0] + v[1] * a[1] for v in poly)) for a in self.axes])
            self.pcs.append(prj)
        self.w = [abs(c) + abs(s) for (c, s) in tilts]
        # line profiles per square per direction: (k1, k2, H)
        self.prof = []
        for (c, s) in tilts:
            V = G.sq_vertices(c, s)
            row = []
            for u in DIRS:
                vals = sorted(v[0] * u[0] + v[1] * u[1] for v in V)
                k2 = max(abs(vals[0]), abs(vals[3]))
                k1 = max(abs(vals[1]), abs(vals[2]))
                d = (-u[1], u[0])
                dx = c * d[0] + s * d[1]
                dy = -s * d[0] + c * d[1]
                H = 1.0 / max(abs(dx), abs(dy))
                if k2 - k1 < 1e-12:
                    k1 = k2
                row.append((k1, k2, H))
            self.prof.append(row)

    # ---------- penalty and gradient ----------
    def pen(self, X, want_grad=True, report=False):
        n = self.n
        g = [[0.0, 0.0] for _ in range(n)]
        F = 0.0
        worst = {'cont': -1e9, 'pair': -1e9, 'line': -1e9}
        L, m = self.L, self.m
        # containment
        for i in range(n):
            h = self.w[i] / 2
            for k in range(2):
                z = X[i][k]
                v = h - z + m
                if v > 0:
                    F += v * v
                    g[i][k] -= 2 * v
                v2 = z - (L - h) + m
                if v2 > 0:
                    F += v2 * v2
                    g[i][k] += 2 * v2
                worst['cont'] = max(worst['cont'], h - z, z - (L - h))
        # pairs
        A = self.axes
        na = len(A)
        D = [[X[i][0] * a[0] + X[i][1] * a[1] for a in A] for i in range(n)]
        for i in range(n):
            xi, yi = X[i]
            for j in range(i + 1, n):
                dx, dy = X[j][0] - xi, X[j][1] - yi
                if dx * dx + dy * dy > 2.1:
                    continue
                Di, Dj = D[i], D[j]
                for Pi in self.pcs[i]:
                    for Pj in self.pcs[j]:
                        best = 1e9
                        bk = -1
                        for k in range(na):
                            a0 = Pi[k][0] + Di[k]
                            a1 = Pi[k][1] + Di[k]
                            b0 = Pj[k][0] + Dj[k]
                            b1 = Pj[k][1] + Dj[k]
                            ov = (a1 if a1 < b1 else b1) - (a0 if a0 > b0 else b0)
                            if ov < best:
                                best = ov
                                bk = k
                        worst['pair'] = max(worst['pair'], best)
                        v = best + m
                        if v > 0:
                            F += v * v
                            if want_grad:
                                k = bk
                                a0 = Pi[k][0] + Di[k]
                                a1 = Pi[k][1] + Di[k]
                                b0 = Pj[k][0] + Dj[k]
                                b1 = Pj[k][1] + Dj[k]
                                ci = (1.0 if a1 < b1 else 0.0) - (1.0 if a0 > b0 else 0.0)
                                cj = (1.0 if b1 <= a1 else 0.0) - (1.0 if b0 >= a0 else 0.0)
                                ax = A[k]
                                g[i][0] += 2 * v * ci * ax[0]
                                g[i][1] += 2 * v * ci * ax[1]
                                g[j][0] += 2 * v * cj * ax[0]
                                g[j][1] += 2 * v * cj * ax[1]
        # line budgets
        if self.use_lines:
            eps = 1e-9
            for di, u in enumerate(DIRS):
                cen = [X[i][0] * u[0] + X[i][1] * u[1] for i in range(n)]
                knots = []
                for o in range(n):
                    k1, k2, H = self.prof[o][di]
                    for kk in (-k2, -k1, k1, k2):
                        knots.append((cen[o] + kk, o))
                for t, o in knots:
                    for side in (-eps, eps):
                        tt = t + side
                        S, dS = self.section(di, tt)
                        if S <= 0:
                            continue
                        tot = 0.0
                        derivs = []
                        for i in range(n):
                            k1, k2, H = self.prof[i][di]
                            r = tt - cen[i]
                            ar = abs(r)
                            if ar >= k2:
                                continue
                            if ar <= k1:
                                tot += H
                                continue
                            tot += H * (k2 - ar) / (k2 - k1)
                            sl = -H / (k2 - k1) * (1 if r > 0 else -1)  # d chi / d t
                            derivs.append((i, sl))
                        val = tot - S
                        worst['line'] = max(worst['line'], val)
                        v = val + self.lm
                        if v > 0:
                            F += v * v
                            if want_grad:
                                # t moves with owner o: d/dc_o = (sum_{i != o} sl_i - dS) u ; d/dc_i = -sl_i u
                                tot_sl = 0.0
                                for i, sl in derivs:
                                    if i == o:
                                        continue
                                    g[i][0] -= 2 * v * sl * u[0]
                                    g[i][1] -= 2 * v * sl * u[1]
                                    tot_sl += sl
                                g[o][0] += 2 * v * (tot_sl - dS) * u[0]
                                g[o][1] += 2 * v * (tot_sl - dS) * u[1]
        if report:
            return F, g, worst
        return F, g

    def section(self, di, t):
        L = self.L
        if di < 2:
            return (L, 0.0) if 0 < t < L else (0.0, 0.0)
        if di == 2:
            T = SQ2 * L
            if t <= 0 or t >= T:
                return 0.0, 0.0
            if t <= T / 2:
                return 2 * t, 2.0
            return 2 * (T - t), -2.0
        T = L / SQ2
        if t <= -T or t >= T:
            return 0.0, 0.0
        return SQ2 * L - 2 * abs(t), (-2.0 if t > 0 else 2.0)


def lbfgs(model, X, iters=400, mem=8, tol=1e-18):
    n = model.n
    flat = lambda Y: [c for p in Y for c in p]
    unflat = lambda v: [[v[2 * i], v[2 * i + 1]] for i in range(n)]
    x = flat(X)
    F, g = model.pen(unflat(x))
    gv = flat(g)
    S, Y = [], []
    for it in range(iters):
        if F <= tol:
            break
        # two-loop recursion
        q = gv[:]
        al = []
        for s_, y_ in reversed(list(zip(S, Y))):
            rho = 1.0 / sum(a * b for a, b in zip(y_, s_))
            a = rho * sum(a * b for a, b in zip(s_, q))
            al.append((a, rho, s_, y_))
            q = [qi - a * yi for qi, yi in zip(q, y_)]
        if S:
            gam = sum(a * b for a, b in zip(S[-1], Y[-1])) / sum(b * b for b in Y[-1])
        else:
            gam = 1e-3 / max(1e-12, math.sqrt(sum(v * v for v in gv)))
        r = [gam * qi for qi in q]
        for a, rho, s_, y_ in reversed(al):
            b = rho * sum(p * qq for p, qq in zip(y_, r))
            r = [ri + s_i * (a - b) for ri, s_i in zip(r, s_)]
        d = [-ri for ri in r]
        gd = sum(a * b for a, b in zip(gv, d))
        if gd >= 0:
            d = [-v for v in gv]
            gd = -sum(v * v for v in gv)
            S, Y = [], []
        step = 1.0
        ok = False
        for _ in range(30):
            xn = [a + step * b for a, b in zip(x, d)]
            Fn, gn = model.pen(unflat(xn))
            if Fn <= F + 1e-4 * step * gd:
                ok = True
                break
            step *= 0.5
        if not ok:
            S, Y = [], []
            # small gradient step fallback
            xn = [a - 1e-4 * b for a, b in zip(x, gv)]
            Fn, gn = model.pen(unflat(xn))
            if Fn >= F:
                break
        gnv = flat(gn)
        s_ = [a - b for a, b in zip(xn, x)]
        y_ = [a - b for a, b in zip(gnv, gv)]
        if sum(a * b for a, b in zip(s_, y_)) > 1e-16:
            S.append(s_)
            Y.append(y_)
            if len(S) > mem:
                S.pop(0)
                Y.pop(0)
        x, F, gv = xn, Fn, gnv
    return unflat(x), F


def scale_to(X, L0, L1):
    c0, c1 = L0 / 2, L1 / 2
    f = L1 / L0
    return [[c1 + (p[0] - c0) * f, c1 + (p[1] - c0) * f] for p in X]


def descend(tilts, X, L, Lmin, dL=0.004, iters=600, seed=0, log=None, restarts=3, jit=0.01, dLmin=2.5e-4, **kw):
    random.seed(seed)
    best = (L, [p[:] for p in X])
    cur = L
    while dL > dLmin and cur - dL >= Lmin:
        Lt = cur - dL
        M = Model(tilts, Lt, **kw)
        Y = scale_to(best[1], cur, Lt)
        Y, F = lbfgs(M, Y, iters=iters)
        if F > 1e-18:
            # random restarts from jittered copies
            for r in range(restarts):
                jj = jit * (0.3 + random.random())
                Yj = [[p[0] + random.gauss(0, jj), p[1] + random.gauss(0, jj)] for p in scale_to(best[1], cur, Lt)]
                Yj, Fj = lbfgs(M, Yj, iters=iters)
                if Fj < F:
                    Y, F = Yj, Fj
                if F <= 1e-18:
                    break
        msg = 'L=%.5f F=%.3e dL=%.5f' % (Lt, F, dL)
        if log:
            log(msg)
        else:
            print(msg, flush=True)
        if F <= 1e-18:
            cur = Lt
            best = (Lt, Y)
        else:
            dL /= 2
    return best


def tilts_E1class():
    B = (2436 / 3805, 2923 / 3805)
    Cc = (15051 / 18749, 11180 / 18749)
    A = (1.0, 0.0)
    # E1 index order: tilted squares 0,3,4,5,8,13 (theta_B), 7 (theta_C)
    t = []
    for i in range(17):
        if i in (0, 3, 4, 5, 8, 13):
            t.append(B)
        elif i == 7:
            t.append(Cc)
        else:
            t.append(A)
    return t


if __name__ == '__main__':
    U, e1 = G.load_e1()
    tilts = tilts_E1class()
    keys = tuple(sys.argv[1]) if len(sys.argv) > 1 else ('O', 'Z', 'D')
    Lmin = float(sys.argv[2]) if len(sys.argv) > 2 else 4.55
    X = [[q[0], q[1]] for q in e1]
    M = Model(tilts, U, piece_keys=keys)
    F, g, w = M.pen(X, report=True)
    print('E1 at U with Pythagorean tilts: F', F, w)
    L0 = 4.6756
    X0 = scale_to(X, U, L0)
    M = Model(tilts, L0, piece_keys=keys)
    X0, F = lbfgs(M, X0, iters=800)
    print('start at', L0, 'F', F)
    best = descend(tilts, X0, L0, Lmin, piece_keys=keys)
    print('BEST', best[0])
    out = os.path.join(G.HERE, 'best_%s.json' % ''.join(keys))
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'L': best[0], 'X': best[1], 'keys': list(keys)}, f)
