"""High-precision refinement of a KKT framework and detection of the algebraic degree of L (FLOAT/PSLQ).

Given a float KKT configuration (P, L): take a vertex stress (independent rows A_hat, squares S_hat), build the square system
    g(z) = 0 (g in A_hat),  sum_g lam_g grad_{S,L} g(z) = e_L,
add coordinate pins for the first-order flexes (L is constant on KKT components, so pins do not change L), solve by
Gauss-Newton in mpmath at dps digits, and run PSLQ (mpmath.findpoly) on L.  Everything here is FLOAT evidence
(an integer relation found by PSLQ is a candidate minimal polynomial, not a proof).
"""
import math, json, sys, time
import numpy as np
import mpmath as mp
import frame

EV = [(0.5, 0.5), (-0.5, 0.5), (-0.5, -0.5), (0.5, -0.5)]


def row_specs(rows, P):
    specs = []
    for r in rows:
        d = r['desc']
        if d[0] == 'wall':
            specs.append(('W', d[1], d[2], d[3]))
        else:
            _, a, b, k = d
            j = frame.edge_index(r['nrm'], P[b, 2])
            specs.append(('P', a, b, k, j))
    return specs


class System:
    def __init__(self, P, L, specs, lam, sq):
        self.sq = list(sq)                      # squares in S_hat (ordered)
        self.pos = {i: q for q, i in enumerate(self.sq)}
        self.s = len(self.sq)
        self.specs = specs
        self.m = len(specs)
        self.N = 3 * self.s + 1 + self.m
        X = []
        for i in self.sq:
            X += [P[i, 0], P[i, 1], P[i, 2]]
        X += [L] + list(lam)
        self.X0 = np.array(X, float)
        self.pins = []

    def idx(self, i, c):  # c: 0 x, 1 y, 2 theta
        return 3 * self.pos[i] + c

    def rows_eval(self, X):
        """values and gradients (dict index->value) of all rows at X (mp)."""
        s3 = 3 * self.s
        L = X[s3]
        vals, grads = [], []
        for sp in self.specs:
            if sp[0] == 'W':
                _, i, w, k = sp
                x, y, t = X[self.idx(i, 0)], X[self.idx(i, 1)], X[self.idx(i, 2)]
                e, d = EV[k]
                ct, st = mp.cos(t), mp.sin(t)
                px, py = x + e * ct - d * st, y + e * st + d * ct
                dpx, dpy = -e * st - d * ct, e * ct - d * st
                g = {}
                if w == 'L':
                    v = px; g[self.idx(i, 0)] = mp.mpf(1); g[self.idx(i, 2)] = dpx
                elif w == 'B':
                    v = py; g[self.idx(i, 1)] = mp.mpf(1); g[self.idx(i, 2)] = dpy
                elif w == 'R':
                    v = L - px; g[self.idx(i, 0)] = mp.mpf(-1); g[self.idx(i, 2)] = -dpx; g[s3] = mp.mpf(1)
                else:
                    v = L - py; g[self.idx(i, 1)] = mp.mpf(-1); g[self.idx(i, 2)] = -dpy; g[s3] = mp.mpf(1)
            else:
                _, a, b, k, j = sp
                xa, ya, ta = X[self.idx(a, 0)], X[self.idx(a, 1)], X[self.idx(a, 2)]
                xb, yb, tb = X[self.idx(b, 0)], X[self.idx(b, 1)], X[self.idx(b, 2)]
                e, d = EV[k]
                ca, sa = mp.cos(ta), mp.sin(ta)
                px, py = xa + e * ca - d * sa, ya + e * sa + d * ca
                dpx, dpy = -e * sa - d * ca, e * ca - d * sa
                ang = tb + j * mp.pi / 2
                nx, ny = mp.cos(ang), mp.sin(ang)
                tx, ty = -ny, nx
                rx, ry = px - xb, py - yb
                v = nx * rx + ny * ry - mp.mpf(1) / 2
                g = {self.idx(a, 0): nx, self.idx(a, 1): ny, self.idx(a, 2): nx * dpx + ny * dpy,
                     self.idx(b, 0): -nx, self.idx(b, 1): -ny, self.idx(b, 2): tx * rx + ty * ry}
            vals.append(v)
            grads.append(g)
        return vals, grads

    def F(self, X):
        s3 = 3 * self.s
        vals, grads = self.rows_eval(X)
        eq = list(vals)
        acc = [mp.mpf(0)] * (s3 + 1)
        for q, g in enumerate(grads):
            lam = X[s3 + 1 + q]
            for c, gv in g.items():
                acc[c] += lam * gv
        acc[s3] -= 1
        eq += acc
        for (p, val) in self.pins:
            eq.append(X[p] - val)
        return eq

    def jac_fd(self, X, h):
        F0 = self.F(X)
        J = mp.zeros(len(F0), self.N)
        for c in range(self.N):
            Xp = list(X); Xm = list(X)
            Xp[c] += h; Xm[c] -= h
            Fp, Fm = self.F(Xp), self.F(Xm)
            for r in range(len(F0)):
                J[r, c] = (Fp[r] - Fm[r]) / (2 * h)
        return F0, J


def float_jac(sysm, X):
    with mp.workdps(30):
        Xm = [mp.mpf(float(v)) for v in X]
        F0, J = sysm.jac_fd(Xm, mp.mpf('1e-12'))
        return np.array([[float(J[r, c]) for c in range(sysm.N)] for r in range(J.rows)]), np.array([float(v) for v in F0])


def choose_pins(sysm, tol=1e-8):
    J, F0 = float_jac(sysm, sysm.X0)
    U_, S_, Vt = np.linalg.svd(J)
    smax = S_[0]
    r = int(sum(S_ < tol * smax)) + max(0, J.shape[1] - J.shape[0])
    if r == 0:
        return [], S_, float(np.abs(F0).max())
    Nb = Vt[-r:, :]                       # null space basis (r x N)
    zc = 3 * sysm.s                        # only position/angle coordinates may be pinned
    import scipy.linalg as sl
    Q, R, piv = sl.qr(Nb[:, :zc], pivoting=True)
    pins = [int(p) for p in piv[:r]]
    return pins, S_, float(np.abs(F0).max())


def refine(sysm, dps=400, maxit=60, verbose=False):
    mp.mp.dps = dps
    X = [mp.mpf(float(v)) for v in sysm.X0]
    for p in [p for p, _ in sysm.pins]:
        pass
    sysm.pins = [(p, mp.mpf(round(float(sysm.X0[p]) * 2 ** 40)) / 2 ** 40) for p, _ in sysm.pins]
    h = mp.mpf(10) ** (-(dps // 3))
    hist = []
    for it in range(maxit):
        F0, J = sysm.jac_fd(X, h)
        res = max(abs(v) for v in F0)
        hist.append(float(mp.log10(res)) if res > 0 else -dps)
        if verbose:
            print(it, hist[-1])
        if res < mp.mpf(10) ** (-(dps - 30)):
            break
        JT = J.T
        A = JT * J
        b = JT * mp.matrix(F0)
        try:
            dX = mp.lu_solve(A, b)
        except ZeroDivisionError:
            return None, hist
        X = [X[c] - dX[c] for c in range(sysm.N)]
    return X, hist


def solve_config(P, L, tol=1e-7, dps=400, seed=0, verbose=False):
    P = np.asarray(P, float)
    rows, A = frame.build(P, L, tol)
    n = len(P)
    e = frame.e_full(n)
    rng = np.random.default_rng(seed)
    a = frame.analyse(P, L, tol=tol, want_hash=False, rng=rng)
    if not a.get('kkt'):
        return dict(ok=False, why='not kkt')
    # vertex stress on the selection-consistent rows: recompute on all rows minus vv extra pieces
    sels = frame.selections(rows)
    cols = np.arange(len(rows))
    if sels:
        vvrows = set(q for _, pcs in sels for pc in pcs for q in pc)
        base = [q for q in cols if q not in vvrows]
        chosen = None
        import itertools
        for cmb in itertools.product(*[range(len(pcs)) for _, pcs in sels]):
            cc = list(base)
            for (key, pcs), ch in zip(sels, cmb):
                cc += pcs[ch]
            if frame.lp_feas(A, e, np.array(sorted(cc)))[0]:
                chosen = np.array(sorted(cc))
                break
        if chosen is None:
            return dict(ok=False, why='no selection')
        cols = chosen
    lam = frame.vertex_stress(A, e, cols, rng)
    Sv = np.where(lam > 1e-10)[0]
    specs_all = row_specs(rows, P)
    specs = [specs_all[q] for q in Sv]
    sq = sorted(set(i for q in Sv for i in rows[q]['sq']))
    sysm = System(P, L, specs, lam[Sv], sq)
    pins, sv, res0 = choose_pins(sysm)
    sysm.pins = [(p, None) for p in pins]
    t0 = time.process_time()
    X, hist = refine(sysm, dps=dps, verbose=verbose)
    out = dict(ok=X is not None, m_hat=len(Sv), s_hat=len(sq), n_pins=len(pins), res0=res0,
               newton_log10res=hist[-6:], cpu=time.process_time() - t0)
    if X is None:
        return out
    Lh = X[3 * sysm.s]
    out['L_float'] = float(L)
    out['L_hp'] = mp.nstr(Lh, 60)
    out['dL'] = float(Lh - L)
    out['lam_min'] = float(min(X[3 * sysm.s + 1:]))
    out['Lh'] = Lh
    return out


def detect_degree(Lh, maxdeg=36, maxcoeff=10 ** 14):
    for d in range(1, maxdeg + 1):
        c = mp.findpoly(Lh, d, maxcoeff=maxcoeff, maxsteps=200000)
        if c:
            return d, [int(v) for v in c]
    return None, None


def detect_degree2(Lh, maxdeg=30, maxcoeff=10 ** 16, maxsteps=10 ** 6):
    """one PSLQ run on (1, L, ..., L^maxdeg); if a relation is found, factor it (python-flint) and return the
    irreducible factor that vanishes at L (FLOAT evidence of the minimal polynomial)."""
    import flint
    vec = [Lh ** i for i in range(maxdeg + 1)]
    rel = mp.pslq(vec, maxcoeff=maxcoeff, maxsteps=maxsteps)
    if rel is None:
        return None, None
    p = flint.fmpz_poly([int(c) for c in rel])
    best = None
    for fac, mult in p.factor()[1]:
        coeffs = [int(c) for c in fac.coeffs()]
        val = abs(mp.polyval(coeffs[::-1], Lh))
        if best is None or val < best[0]:
            best = (val, coeffs)
    coeffs = best[1]
    return len(coeffs) - 1, coeffs[::-1]   # descending order
