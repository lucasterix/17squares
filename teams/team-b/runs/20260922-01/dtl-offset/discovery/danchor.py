# DISCOVERY ONLY (floating point). Nothing here is part of a certificate.
# R_off + anchoring (R4'): on every line of the four directions, the squares whose anchor set
# (union of the pieces O, Z, D; the whole square for axis squares) meets the line admit chord intervals
# of their true chord length, pairwise interior-disjoint, inside the section, each containing its anchor
# chord hull.  Feasibility of this 1-D problem (squares ordered by anchor position) is the system of
# difference constraints
#   beta_i + sum_{i<k<j} ell_k <= alpha_j   (i < j),     s0 + sum_{k<j} ell_k <= alpha_j,
#   beta_i + sum_{k>i} ell_k <= s1,                        s0 + sum_k ell_k <= s1.
import math, json, sys, random, os, bisect
import dgeom as G, dopt

SQ2 = math.sqrt(2.0)
EPS_T = 1e-9


def chord_at(P, u, d, r, tol=1e-12):
    """closed chord of polygon P (relative coords) on <v,u> = r, as (lo, hi) in d-coords, or None."""
    us = []
    m = len(P)
    for k in range(m):
        A, B = P[k], P[(k + 1) % m]
        ga = A[0] * u[0] + A[1] * u[1] - r
        gb = B[0] * u[0] + B[1] * u[1] - r
        ua = A[0] * d[0] + A[1] * d[1]
        ub = B[0] * d[0] + B[1] * d[1]
        if abs(ga) <= tol:
            us.append(ua)
        if (ga < -tol and gb > tol) or (ga > tol and gb < -tol):
            us.append(ua + (-ga) / (gb - ga) * (ub - ua))
    if not us:
        return None
    return min(us), max(us)


def profile(P, u, d):
    gs = sorted(set(round(v[0] * u[0] + v[1] * u[1], 13) for v in P))
    rs, los, his = [], [], []
    for g in gs:
        ch = chord_at(P, u, d, g, tol=1e-11)
        rs.append(g)
        los.append(ch[0])
        his.append(ch[1])
    return rs, los, his


def peval(pr, r):
    """(lo, hi, dlo, dhi) for r strictly inside the support, else None"""
    rs, los, his = pr
    if r <= rs[0] or r >= rs[-1]:
        return None
    k = bisect.bisect_right(rs, r) - 1
    if k >= len(rs) - 1:
        k = len(rs) - 2
    w = rs[k + 1] - rs[k]
    a = (r - rs[k]) / w
    dlo = (los[k + 1] - los[k]) / w
    dhi = (his[k + 1] - his[k]) / w
    return los[k] + a * (los[k + 1] - los[k]), his[k] + a * (his[k + 1] - his[k]), dlo, dhi


def section(di, t, L):
    """(s0, s1) of the box [0,L]^2 on the line <v,u_di> = t, in d-coords; None if empty."""
    if di == 0:        # u=(1,0), d=(0,1)
        return (0.0, L) if 0 < t < L else None
    if di == 1:        # u=(0,1), d=(-1,0)
        return (-L, 0.0) if 0 < t < L else None
    if di == 2:        # u=(1,1)/r2, d=(-1,1)/r2 ; x+y = sg
        sg = SQ2 * t
        x0, x1 = max(0.0, sg - L), min(L, sg)
        if x1 <= x0:
            return None
        return (sg - 2 * x1) / SQ2, (sg - 2 * x0) / SQ2
    dl = SQ2 * t       # u=(1,-1)/r2, d=(1,1)/r2 ; x-y = dl
    x0, x1 = max(0.0, dl), min(L, L + dl)
    if x1 <= x0:
        return None
    return (2 * x0 - dl) / SQ2, (2 * x1 - dl) / SQ2


class AnchorModel(dopt.Model):
    def __init__(self, tilts, L, amargin=2e-5, aweight=1.0, **kw):
        super().__init__(tilts, L, **kw)
        self.am = amargin
        self.aw = aweight
        self.q_prof, self.p_prof, self.rknots, self.qsupp = [], [], [], []
        for (c, s) in tilts:
            P = G.pieces(c, s)
            keys = ['O', 'Z', 'D'] if 'O' in P else ['Q']
            rq, rp, rk, rs = [], [], [], []
            for u in dopt.DIRS:
                d = (-u[1], u[0])
                pq = profile(P['Q'], u, d)
                pp = [profile(P[k], u, d) for k in keys]
                rq.append(pq)
                rp.append(pp)
                ks = set(pq[0])
                for pr in pp:
                    ks.update(pr[0])
                rk.append(sorted(ks))
                rs.append((pq[0][0], pq[0][-1]))
            self.q_prof.append(rq)
            self.p_prof.append(rp)
            self.rknots.append(rk)
            self.qsupp.append(rs)

    def anchor_pen(self, X, g, worst):
        n = self.n
        F = 0.0
        am = self.am
        for di, u in enumerate(dopt.DIRS):
            d = (-u[1], u[0])
            pc = [X[i][0] * u[0] + X[i][1] * u[1] for i in range(n)]
            qd = [X[i][0] * d[0] + X[i][1] * d[1] for i in range(n)]
            for o in range(n):
                for kap in self.rknots[o][di]:
                    for side in (-EPS_T, EPS_T):
                        t = pc[o] + kap + side
                        sec = section(di, t, self.L)
                        if sec is None:
                            continue
                        s0, s1 = sec
                        h = 1e-7
                        sa, sb = section(di, t - h, self.L), section(di, t + h, self.L)
                        if sa is None or sb is None:
                            ds0 = ds1 = 0.0
                        else:
                            ds0, ds1 = (sb[0] - sa[0]) / (2 * h), (sb[1] - sa[1]) / (2 * h)
                        items = []
                        for i in range(n):
                            r = t - pc[i]
                            lo_s, hi_s = self.qsupp[i][di]
                            if r <= lo_s or r >= hi_s:
                                continue
                            al = be = None
                            for pr in self.p_prof[i][di]:
                                e = peval(pr, r)
                                if e is None:
                                    continue
                                if al is None or e[0] < al[0]:
                                    al = (e[0], e[2])
                                if be is None or e[1] > be[0]:
                                    be = (e[1], e[3])
                            if al is None:
                                continue
                            eq = peval(self.q_prof[i][di], r)
                            ell, dell = eq[1] - eq[0], eq[3] - eq[2]
                            items.append((qd[i] + (al[0] + be[0]) / 2, i, qd[i] + al[0], al[1], qd[i] + be[0], be[1], ell, dell))
                        if len(items) == 0:
                            continue
                        items.sort()
                        m = len(items)
                        # constraint terms: list of (coef, kind, idx) ; kinds: 'a','b','l' (item), 's0','s1'
                        cons = []
                        for jj in range(m):
                            cons.append([(1.0, 's0', None)] + [(1.0, 'l', k) for k in range(jj)] + [(-1.0, 'a', jj)])
                            cons.append([(1.0, 'b', jj)] + [(1.0, 'l', k) for k in range(jj + 1, m)] + [(-1.0, 's1', None)])
                            for ii in range(jj):
                                cons.append([(1.0, 'b', ii)] + [(1.0, 'l', k) for k in range(ii + 1, jj)] + [(-1.0, 'a', jj)])
                        cons.append([(1.0, 's0', None)] + [(1.0, 'l', k) for k in range(m)] + [(-1.0, 's1', None)])
                        for terms in cons:
                            val = 0.0
                            for (cf, kd, k) in terms:
                                if kd == 's0':
                                    val += cf * s0
                                elif kd == 's1':
                                    val += cf * s1
                                elif kd == 'a':
                                    val += cf * items[k][2]
                                elif kd == 'b':
                                    val += cf * items[k][4]
                                else:
                                    val += cf * items[k][6]
                            if val > worst['anchor']:
                                worst['anchor'] = val
                            v = val + am
                            if v <= 0:
                                continue
                            F += self.aw * v * v
                            if g is None:
                                continue
                            gg = 2 * self.aw * v
                            for (cf, kd, k) in terms:
                                if kd in ('s0', 's1'):
                                    dd = ds0 if kd == 's0' else ds1
                                    g[o][0] += gg * cf * dd * u[0]
                                    g[o][1] += gg * cf * dd * u[1]
                                    continue
                                it = items[k]
                                i = it[1]
                                if kd == 'a':
                                    sl, trans = it[3], 1.0
                                elif kd == 'b':
                                    sl, trans = it[5], 1.0
                                else:
                                    sl, trans = it[7], 0.0
                                # quantity = trans * <c_i,d> + f(t - <c_i,u>),  t = <c_o,u> + const
                                g[i][0] += gg * cf * (trans * d[0] - sl * u[0])
                                g[i][1] += gg * cf * (trans * d[1] - sl * u[1])
                                g[o][0] += gg * cf * sl * u[0]
                                g[o][1] += gg * cf * sl * u[1]
        return F

    def pen(self, X, want_grad=True, report=False):
        F, g, worst = dopt.Model.pen(self, X, want_grad=want_grad, report=True)
        worst['anchor'] = -1e9
        F += self.anchor_pen(X, g if want_grad else None, worst)
        if report:
            return F, g, worst
        return F, g


def descend(tilts, X, L, Lmin, dL=0.002, iters=800, seed=0, restarts=4, jit=0.004, dLmin=6e-5, log=print, on_success=None):
    random.seed(seed)
    best = (L, [p[:] for p in X])
    cur = L
    while dL > dLmin and cur - dL >= Lmin:
        Lt = cur - dL
        M = AnchorModel(tilts, Lt)
        Y, F = dopt.lbfgs(M, dopt.scale_to(best[1], cur, Lt), iters=iters)
        if F > 1e-18:
            for r in range(restarts):
                jj = jit * (0.3 + random.random())
                Yj = [[p[0] + random.gauss(0, jj), p[1] + random.gauss(0, jj)] for p in dopt.scale_to(best[1], cur, Lt)]
                Yj, Fj = dopt.lbfgs(M, Yj, iters=iters)
                if Fj < F:
                    Y, F = Yj, Fj
                if F <= 1e-18:
                    break
        log('L=%.6f F=%.3e dL=%.6f' % (Lt, F, dL))
        if F <= 1e-18:
            cur = Lt
            best = (Lt, Y)
            if on_success:
                on_success(best)
        else:
            dL /= 2
    return best


if __name__ == '__main__':
    import tight_tilts as TT
    mode = sys.argv[1]
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    random.seed(seed)
    tilts = [(float(c), float(s)) for (c, s, _, _) in TT.tight_tilts()]
    if mode == 'timing':
        import time
        U, e1 = G.load_e1()
        X = [[q[0], q[1]] for q in e1]
        M = AnchorModel(tilts, 4.6756)
        t0 = time.time()
        F, g, w = M.pen(dopt.scale_to(X, U, 4.6756), report=True)
        print('pen time', time.time() - t0, 'F', F, w)
        sys.exit()
    start = sys.argv[3] if len(sys.argv) > 3 else 'e1'
    L0 = float(sys.argv[4]) if len(sys.argv) > 4 else 4.6756
    jitter = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
    if start == 'e1':
        U, e1 = G.load_e1()
        X = dopt.scale_to([[q[0], q[1]] for q in e1], U, L0)
    else:
        d = json.load(open(start))
        X = dopt.scale_to(d['X'], d['L'], L0)
    X = [[p[0] + random.gauss(0, jitter), p[1] + random.gauss(0, jitter)] for p in X]
    M = AnchorModel(tilts, L0)
    X, F = dopt.lbfgs(M, X, iters=2000)
    print('start', L0, 'F', F, M.pen(X, report=True)[2], flush=True)
    if F > 1e-18 and mode != 'raise':
        sys.exit()
    while F > 1e-18:           # mode 'raise': increase L until the anchored penalty vanishes
        L1 = L0 + 2.5e-4
        M = AnchorModel(tilts, L1)
        X, F = dopt.lbfgs(M, dopt.scale_to(X, L0, L1), iters=1500)
        L0 = L1
        print('raise', L0, 'F', F, M.pen(X, report=True)[2], flush=True)
        if L0 > 4.70:
            sys.exit()
    out = os.path.join(G.HERE, 'runs', 'anchor_%s_%d.json' % (mode, seed))

    def save(b):
        with open(out, 'w', encoding='utf-8', newline=chr(10)) as f:
            json.dump({'L': b[0], 'X': b[1], 'keys': ['O', 'Z', 'D'], 'tilts': 'tight_tilts.py', 'anchoring': True}, f)
    dL0 = float(os.environ.get('DANCHOR_DL', '0.002'))
    best = descend(tilts, X, L0, 4.64, dL=dL0, seed=seed, log=lambda s: print(s, flush=True), on_success=save)
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'L': best[0], 'X': best[1], 'keys': ['O', 'Z', 'D'], 'tilts': 'tight_tilts.py', 'anchoring': True}, f)
    print('BEST', best[0], 'saved', out, flush=True)
