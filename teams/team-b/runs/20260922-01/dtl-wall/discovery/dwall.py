# DISCOVERY ONLY (floating point).  Nothing here is part of a certificate; every witness must be
# certified by ../check_wall.py in exact arithmetic.
#
# Penalty minimisation for R_wall configurations with FIXED signed tilts (E1 class):
#   containment, line budgets on the four directions (sampled at chord-profile knots),
#   pairwise interior-disjointness of the pieces {O_i} u Cert_i, where Cert_i (container-aware
#   two-line certified set, wall_core.wall_pieces in float mode) depends on square i's wall gaps.
# Pieces are recomputed at every penalty evaluation (cached on rounded gaps); the gradient treats
# them as rigid (moving with the centre).  Continuation in L as in dtl-offset/discovery (ideas only).
import math, json, sys, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import wall_core as W

SQ2 = math.sqrt(2.0)
DIRS = [(1.0, 0.0), (0.0, 1.0), (1 / SQ2, 1 / SQ2), (1 / SQ2, -1 / SQ2)]
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..', '..'))


def load_cfg(path):
    from fractions import Fraction as F
    D = json.load(open(path, encoding='utf-8'))
    L = float(F(D['L']))
    sq = [(float(F(q['x'])), float(F(q['y'])), float(F(q['cos'])), float(F(q['sin']))) for q in D['squares']]
    return L, sq


def load_e1():
    d = json.load(open(os.path.join(ROOT, 'archive', 'legacy_workspace', 'candidate_data.json')))
    L = float(d['L'])
    sq = [(float(q['x']), float(q['y']), float(q['cos']), float(q['sin'])) for q in d['squares']]
    return L, sq


def tilts_sharp():
    """theta# of dtl-offset (E1 index order and signs): exact rationals as strings."""
    D = json.load(open(os.path.join(HERE, '..', '..', 'dtl-offset', 'witness_roff_tight_L467085.json')))
    return [(q['cos'], q['sin']) for q in D['squares']]


class Model:
    def __init__(self, tilts, L, margin=5e-6, lmargin=5e-6, wall=True, gap_round=2e-4, types=None, solid=()):
        self.tf = [(float(__import__('fractions').Fraction(c)), float(__import__('fractions').Fraction(s)))
                   if isinstance(c, str) else (c, s) for (c, s) in tilts]
        self.n = len(self.tf)
        self.L = L
        self.m = margin
        self.lm = lmargin
        self.wall = wall
        self.gr = gap_round
        self.cache = {}
        self.types = types
        self.solid = set(solid)
        self.w = [abs(c) + abs(s) for (c, s) in self.tf]
        self.prof = []
        for (c, s) in self.tf:
            V = [(c * u - s * v, s * u + c * v) for (u, v) in ((.5, .5), (-.5, .5), (-.5, -.5), (.5, -.5))]
            row = []
            for u in DIRS:
                vals = sorted(p[0] * u[0] + p[1] * u[1] for p in V)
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
        self.Opc = []
        for (c, s) in self.tf:
            sq = W.Sq(0.0, 0.0, c, s)
            self.Opc.append(W.piece_O(sq) if sq.sa > 0 else sq.rel_vertices())

    def pieces(self, i, X):
        """relative polygons of square i at centre X[i] (O first)."""
        c, s = self.tf[i]
        cx, cy = X[i]
        h = self.w[i] / 2
        if abs(s) < 1e-15 or abs(c) < 1e-15:
            return [self.Opc[i]]
        if i in self.solid:
            return [W.Sq(0.0, 0.0, c, s).rel_vertices()]
        if not self.wall:
            sq = W.Sq(0.0, 0.0, c, s)
            return [self.Opc[i], W.piece_Z(sq), W.piece_D(sq)]
        g = [cx - h, self.L - h - cx, cy - h, self.L - h - cy]
        # gaps rounded DOWN to the grid: by monotonicity (WALL.tex Cor. 4) the cached pieces are a superset
        key = (i,) + tuple(int(math.floor(max(x, 0.0) / self.gr)) if x < 1.5 else -1 for x in g)
        if key not in self.cache:
            if len(self.cache) > 20000:
                self.cache.clear()
            gg = [(k * self.gr if k >= 0 else 3.0) for k in key[1:]]
            sqv = W.Sq(0.0, 0.0, c, s)
            # only the four gaps enter wall_pieces (generators, segment_in_cont): pass them directly
            sqv.gaps = lambda L_, g0=gg: dict(L=g0[0], R=g0[1], B=g0[2], T=g0[3])
            pcs = [P for (lab, P) in W.wall_pieces(sqv, 10.0, types=self.types, prune=True)]
            if self.types is not None:
                pcs = [W.piece_Z(sqv), W.piece_D(sqv)] + pcs
            self.cache[key] = [self.Opc[i]] + pcs
        return self.cache[key]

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

    def pen(self, X, want_grad=True, report=False):
        n = self.n
        g = [[0.0, 0.0] for _ in range(n)]
        Fv = 0.0
        worst = {'cont': -1e9, 'pair': -1e9, 'line': -1e9, 'pairwho': None}
        L, m = self.L, self.m
        for i in range(n):
            h = self.w[i] / 2
            for k in range(2):
                z = X[i][k]
                v = h - z + m
                if v > 0:
                    Fv += v * v
                    g[i][k] -= 2 * v
                v2 = z - (L - h) + m
                if v2 > 0:
                    Fv += v2 * v2
                    g[i][k] += 2 * v2
                worst['cont'] = max(worst['cont'], h - z, z - (L - h))
        PC = [self.pieces(i, X) for i in range(n)]
        for i in range(n):
            xi, yi = X[i]
            for j in range(i + 1, n):
                dx, dy = X[j][0] - xi, X[j][1] - yi
                if dx * dx + dy * dy > 2.0:
                    continue
                for Pa in PC[i]:
                    for Pb in PC[j]:
                        best, bax = sat_overlap(Pa, (xi, yi), Pb, (X[j][0], X[j][1]))
                        if best > worst['pair']:
                            worst['pair'] = best
                            worst['pairwho'] = (i, j)
                        v = best + m
                        if v > 0 and bax is not None:
                            Fv += v * v
                            if want_grad:
                                ax, ci, cj = bax
                                g[i][0] += 2 * v * ci * ax[0]
                                g[i][1] += 2 * v * ci * ax[1]
                                g[j][0] += 2 * v * cj * ax[0]
                                g[j][1] += 2 * v * cj * ax[1]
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
                        derivs.append((i, -H / (k2 - k1) * (1 if r > 0 else -1)))
                    val = tot - S
                    worst['line'] = max(worst['line'], val)
                    v = val + self.lm
                    if v > 0:
                        Fv += v * v
                        if want_grad:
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
            return Fv, g, worst
        return Fv, g


def sat_overlap(Pa, ca, Pb, cb):
    """penetration measure of two convex polygons (relative vertex lists + centres): min over the
    unit edge normals of both of the 1-D overlap of projections (<= 0 means separated)."""
    best = 1e9
    bax = None
    for P in (Pa, Pb):
        k = len(P)
        for e in range(k):
            A, B = P[e], P[(e + 1) % k]
            nx, ny = B[1] - A[1], A[0] - B[0]
            ln = math.hypot(nx, ny)
            if ln < 1e-14:
                continue
            nx /= ln
            ny /= ln
            oa = ca[0] * nx + ca[1] * ny
            ob = cb[0] * nx + cb[1] * ny
            a0 = min(v[0] * nx + v[1] * ny for v in Pa) + oa
            a1 = max(v[0] * nx + v[1] * ny for v in Pa) + oa
            b0 = min(v[0] * nx + v[1] * ny for v in Pb) + ob
            b1 = max(v[0] * nx + v[1] * ny for v in Pb) + ob
            ov = min(a1, b1) - max(a0, b0)
            if ov < best:
                best = ov
                ci = (1.0 if a1 < b1 else 0.0) - (1.0 if a0 > b0 else 0.0)
                cj = (1.0 if b1 <= a1 else 0.0) - (1.0 if b0 >= a0 else 0.0)
                bax = ((nx, ny), ci, cj)
                if best <= 0:
                    return best, bax
    return best, bax


def lbfgs(model, X, iters=400, mem=8, tol=1e-18):
    n = model.n
    flat = lambda Y: [c for p in Y for c in p]
    unflat = lambda v: [[v[2 * i], v[2 * i + 1]] for i in range(n)]
    x = flat(X)
    Fv, g = model.pen(unflat(x))
    gv = flat(g)
    S, Y = [], []
    for it in range(iters):
        if Fv <= tol:
            break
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
            if Fn <= Fv + 1e-4 * step * gd:
                ok = True
                break
            step *= 0.5
        if not ok:
            S, Y = [], []
            xn = [a - 1e-4 * b for a, b in zip(x, gv)]
            Fn, gn = model.pen(unflat(xn))
            if Fn >= Fv:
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
        x, Fv, gv = xn, Fn, gnv
    return unflat(x), Fv


def scale_to(X, L0, L1):
    c0, c1 = L0 / 2, L1 / 2
    f = L1 / L0
    return [[c1 + (p[0] - c0) * f, c1 + (p[1] - c0) * f] for p in X]


def descend(tilts, X, L, Lmin, dL=0.002, iters=300, seed=0, restarts=2, jit=0.005, dLmin=1e-4, log=print, **kw):
    rnd = random.Random(seed)
    best = (L, [p[:] for p in X])
    cur = L
    while dL > dLmin and cur - dL >= Lmin:
        Lt = cur - dL
        M = Model(tilts, Lt, **kw)
        Y = scale_to(best[1], cur, Lt)
        Y, Fv = lbfgs(M, Y, iters=iters)
        if Fv > 1e-18:
            for r in range(restarts):
                jj = jit * (0.3 + rnd.random())
                Yj = [[p[0] + rnd.gauss(0, jj), p[1] + rnd.gauss(0, jj)] for p in scale_to(best[1], cur, Lt)]
                Yj, Fj = lbfgs(M, Yj, iters=iters)
                if Fj < Fv:
                    Y, Fv = Yj, Fj
                if Fv <= 1e-18:
                    break
        log('L=%.6f F=%.3e dL=%.5f' % (Lt, Fv, dL))
        if Fv <= 1e-18:
            cur = Lt
            best = (Lt, Y)
        else:
            dL /= 2
    return best


def save(path, L, X, tilts, note):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'L': L, 'X': X, 'tilts': [list(map(str, t)) for t in tilts], 'note': note}, f)


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--start', default='e1')          # e1 | path to a config json
    ap.add_argument('--L0', type=float, default=4.6756)
    ap.add_argument('--Lmin', type=float, default=4.66)
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--jit', type=float, default=0.0)
    ap.add_argument('--nowall', action='store_true')
    ap.add_argument('--out', default='best.json')
    ap.add_argument('--iters', type=int, default=300)
    a = ap.parse_args()
    tilts = tilts_sharp()
    if a.start == 'e1':
        L, sq = load_e1()
    else:
        L, sq = load_cfg(a.start)
    X = [[q[0], q[1]] for q in sq]
    rnd = random.Random(a.seed)
    X0 = scale_to(X, L, a.L0)
    if a.jit > 0:
        X0 = [[p[0] + rnd.gauss(0, a.jit), p[1] + rnd.gauss(0, a.jit)] for p in X0]
    M = Model(tilts, a.L0, wall=not a.nowall)
    X0, Fv = lbfgs(M, X0, iters=600)
    Fv, _, wst = M.pen(X0, report=True)
    print('start L0=%.6f F=%.3e worst=%s' % (a.L0, Fv, wst), flush=True)
    if Fv > 1e-18:
        print('start infeasible; abort')
        sys.exit(1)
    logf = open(os.path.join(HERE, a.out + '.log'), 'w', encoding='utf-8', newline='\n')

    def log(msg):
        print(msg, flush=True)
        logf.write(msg + '\n')
        logf.flush()
    best = descend(tilts, X0, a.L0, a.Lmin, seed=a.seed, iters=a.iters, log=log, wall=not a.nowall)
    log('BEST %.6f' % best[0])
    save(os.path.join(HERE, a.out), best[0], best[1], tilts, 'float discovery (dwall.py), not a certificate')
