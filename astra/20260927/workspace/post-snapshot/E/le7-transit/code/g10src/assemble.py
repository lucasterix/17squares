"""
g10 assembly LP (primary code path).

Node = rational box B around a reference configuration:
   |x_i - X_i| <= r_i, |y_i - Y_i| <= r_i, phi_i = phi_i0 + e_i with |e_i| <= w_i  (phi_i0 Pythagorean), 0 <= L <= LBIG.
Local tables used (all certified for the node box, see tex/local_tables.tex):
  WALL  : x_i >= omega(phi_i)/2 etc.  -> x_i >= a + b e_i  (certified chord underestimators of omega/2)
  PAIR  : option (p,k) of pair (i,j):  n(phi_p + k pi/2).(z_j - z_i) >= H(phi_i - phi_j)
          -> for f in {1,2} and each certified H-line (a,b):
             X + M_f(e_p, Y) + C >= a + b (e_i - e_j)     (McCormick + Taylor, Lemma PAIR-LIN)
  FORCE : an option is impossible on B if  UB_B[n.(z_j-z_i)] < LB_B[H]  (arb enclosure; octagon lemma)
Branching on unforced pairs violated by the LP point; bound = min over leaves.
Every leaf bound is re-derived EXACTLY from the HiGHS dual (Neumaier-Shcherbina safe bound in Fractions).
"""
import os
for _k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
           'NUMBA_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'):
    os.environ[_k] = '1'
import math
import json
import time
from fractions import Fraction as F
import numpy as np
import highspy
from flint import arb
from ratgeom import (fq, iv, pyth, rat_t, normal, rot90, H_lines, wall_lines, omega_fun, H_float, omega_lines)

LBIG = F(6)


class Config:
    def __init__(self, name, sq, Lref, den=10 ** 9):
        """sq: list of (x, y, phi) floats"""
        self.name = name
        self.n = len(sq)
        self.Lref = Lref
        self.X = [F(round(x * den), den) for (x, y, a) in sq]
        self.Y = [F(round(y * den), den) for (x, y, a) in sq]
        # snap reference angles (mod pi/2) that agree within 1e-8 to one common Pythagorean angle
        reps = []
        self.t = []
        for (x, y, a) in sq:
            q = math.pi / 2
            p = a - q * math.floor(a / q + 0.5)
            if p <= -math.pi / 4:
                p += q
            hit = None
            for (pr, tr) in reps:
                d = abs(p - pr)
                d = min(d, abs(d - q))
                if d < 1e-8:
                    hit = tr
                    break
            if hit is None:
                hit = rat_t(p)
                reps.append((p, hit))
            self.t.append(hit)
        self.cs = [pyth(t) for t in self.t]
        self.phi0 = [2 * math.atan(float(t)) for t in self.t]

    def ref_margin(self, i, j, p, k):
        """float margin of option (p,k) at the reference: n.(z_j-z_i) - H"""
        c, s = self.cs[p]
        n0 = normal(c, s, k)
        dx = float(self.X[j] - self.X[i]); dy = float(self.Y[j] - self.Y[i])
        d = self.phi0[i] - self.phi0[j]
        return float(n0[0]) * dx + float(n0[1]) * dy - H_float(d)


def options(i, j):
    return [(p, k) for p in (i, j) for k in range(4)]


class Node:
    def __init__(self, cfg, r, w, Lmax=None, rx=None, ry=None, elo=None, ehi=None):
        self.cfg = cfg
        n = cfg.n
        self.r = [F(r)] * n if not isinstance(r, (list, tuple)) else [F(v) for v in r]
        self.w = [F(w)] * n if not isinstance(w, (list, tuple)) else [F(v) for v in w]
        # angle offsets e_i in [elo_i, ehi_i] (default symmetric [-w_i, w_i]); w_i := max|e_i| is kept for the
        # remainder terms C of Lemmas PAIR-LIN / PAR2
        self.elo = [-v for v in self.w] if elo is None else [F(v) for v in elo]
        self.ehi = list(self.w) if ehi is None else [F(v) for v in ehi]
        if elo is not None or ehi is not None:
            self.w = [max(abs(a), abs(b)) for a, b in zip(self.elo, self.ehi)]
        assert all(a <= b for a, b in zip(self.elo, self.ehi))
        self.sym = all(a == -b for a, b in zip(self.elo, self.ehi))
        # per-coordinate half-widths (default: the common radius r); x_i in X_i +- rx_i, y_i in Y_i +- ry_i
        self.rx = list(self.r) if rx is None else [F(v) for v in rx]
        self.ry = list(self.r) if ry is None else [F(v) for v in ry]
        self.Lmax = LBIG if Lmax is None else F(Lmax)
        self.nv = 3 * n + 1
        self.iL = 3 * n

    # ---- variable indices
    def ix(self, i): return 2 * i
    def iy(self, i): return 2 * i + 1
    def ie(self, i): return 2 * self.cfg.n + i

    def bounds(self):
        cfg = self.cfg
        lo = [None] * self.nv; hi = [None] * self.nv
        for i in range(cfg.n):
            lo[self.ix(i)] = cfg.X[i] - self.rx[i]; hi[self.ix(i)] = cfg.X[i] + self.rx[i]
            lo[self.iy(i)] = cfg.Y[i] - self.ry[i]; hi[self.iy(i)] = cfg.Y[i] + self.ry[i]
            lo[self.ie(i)] = self.elo[i]; hi[self.ie(i)] = self.ehi[i]
        lo[self.iL] = F(0); hi[self.iL] = self.Lmax
        return lo, hi

    def XY_ranges(self, i, j, n0, t0):
        cfg = self.cfg
        Rx = self.rx[i] + self.rx[j]; Ry = self.ry[i] + self.ry[j]
        dx0 = cfg.X[j] - cfg.X[i]; dy0 = cfg.Y[j] - cfg.Y[i]
        def rng(v):
            m = v[0] * dx0 + v[1] * dy0
            h = abs(v[0]) * Rx + abs(v[1]) * Ry
            return m - h, m + h
        return rng(n0), rng(t0)

    def option_possible(self, i, j, p, k, nsub=4):
        """False only if CERTIFIED impossible on the box."""
        cfg = self.cfg
        c, s = cfg.cs[p]
        n0 = normal(c, s, k); t0 = rot90(n0)
        (XL, XU), (YL, YU) = self.XY_ranges(i, j, n0, t0)
        pa, pb = self.elo[p], self.ehi[p]
        Xb, Yb = iv(XL, XU), iv(YL, YU)
        # UB of cos e X + sin e Y
        ub = None
        for q in range(nsub):
            e = iv(pa + (pb - pa) * q / nsub, pa + (pb - pa) * (q + 1) / nsub)
            v = e.cos() * Xb + e.sin() * Yb
            ub = v if ub is None else ub
            if v.upper() > ub.upper():
                ub = v
        # LB of H(delta0 + e), e in [-(wi+wj), wi+wj]
        ci, si = cfg.cs[i]; cj, sj = cfg.cs[j]
        cd, sd = ci * cj + si * sj, si * cj - ci * sj
        f = omega_fun(cd, sd)
        da, db = self.elo[i] - self.ehi[j], self.ehi[i] - self.elo[j]
        hl = None
        for q in range(nsub):
            e = iv(da + (db - da) * q / nsub, da + (db - da) * (q + 1) / nsub)
            hv = (1 + f(e)) / 2
            if hl is None or hv.lower() < hl.lower():
                hl = hv
        # impossible iff ub < hl certainly
        diff = hl.lower() - ub.upper()
        return not (diff > 0)

    def classify(self):
        """groups = possible options with the same exact reference normal n0 (parallel squares: the options
        (i,k),(j,k) share n0 and are treated jointly by Lemma PAR).  forced = exactly one group."""
        cfg = self.cfg
        forced, unforced, empty = {}, {}, []
        for i in range(cfg.n):
            for j in range(i + 1, cfg.n):
                poss = [o for o in options(i, j) if self.option_possible(i, j, *o)]
                groups = {}
                for (p, k) in poss:
                    c, s = cfg.cs[p]
                    groups.setdefault(normal(c, s, k), []).append((p, k))
                gl = [tuple(v) for v in groups.values()]
                if len(gl) == 0:
                    empty.append((i, j))
                elif len(gl) == 1:
                    forced[(i, j)] = gl[0]
                else:
                    unforced[(i, j)] = gl
        return forced, unforced, empty

    PARVER = 1

    def group_rows(self, i, j, grp):
        if len(grp) == 1:
            return self.pair_rows(i, j, *grp[0])
        assert len(grp) == 2 and grp[0][0] != grp[1][0]
        if self.PARVER == 2:
            return self.parallel_rows2(i, j, grp)
        assert self.sym, 'PAR v1 needs symmetric angle ranges'
        return self.parallel_rows(i, j, grp)

    def parallel_rows2(self, i, j, grp):
        """Lemma PAR2 (improved): with C = (wm^2/2) max(0,-X_L) + (wm^3/6) Ymax and
        kappa2 = (1 - Ymax)/2 - D/4 - D^2/12:
            kappa2 >= 0:  X + M_f(s, Y) - sigma*kappa2*delta >= 1 - C
            kappa2 <  0:  X + M_f(s, Y) >= 1 + kappa2*D - C"""
        cfg = self.cfg
        (p0, k0) = grp[0]
        c, s_ = cfg.cs[p0]
        n0 = normal(c, s_, k0); t0 = rot90(n0)
        (XL, XU), (YL, YU) = self.XY_ranges(i, j, n0, t0)
        wi, wj = self.w[i], self.w[j]
        wm = max(wi, wj)
        D = max(abs(self.elo[i] - self.ehi[j]), abs(self.ehi[i] - self.elo[j]))   # max |delta|
        assert D <= F(3, 2)
        s_hi = (self.ehi[i] + self.ehi[j]) / 2; s_lo = (self.elo[i] + self.elo[j]) / 2
        Ymax = max(abs(YL), abs(YU))
        C = (wm * wm / 2) * max(F(0), -XL) + (wm ** 3 / 6) * Ymax
        k2 = (1 - Ymax) / 2 - D / 4 - D * D / 12
        xi, yi, xj, yj = self.ix(i), self.iy(i), self.ix(j), self.iy(j)
        ei, ej = self.ie(i), self.ie(j)
        rows = []
        for f in (1, 2):
            sg = 1 if f == 1 else -1
            base = {}
            def add(v, val):
                base[v] = base.get(v, F(0)) + val
            sm = s_hi if f == 1 else s_lo          # McCormick: s Y <= s_hi Y + s Y_L - s_hi Y_L ; <= s_lo Y + s Y_U - s_lo Y_U
            add(xj, n0[0] + sm * t0[0]); add(yj, n0[1] + sm * t0[1])
            add(xi, -(n0[0] + sm * t0[0])); add(yi, -(n0[1] + sm * t0[1]))
            Yb = YL if f == 1 else YU
            add(ei, Yb / 2); add(ej, Yb / 2)
            rhs0 = 1 - C + (s_hi * YL if f == 1 else s_lo * YU)
            if k2 >= 0:
                for sigma in (1, -1):
                    row = dict(base)
                    row[ei] = row.get(ei, F(0)) - sigma * k2
                    row[ej] = row.get(ej, F(0)) + sigma * k2
                    row = {v: q for v, q in row.items() if q != 0}
                    rows.append((row, rhs0, ('PAR2', i, j, k0, f, sigma)))
            else:
                row = {v: q for v, q in base.items() if q != 0}
                rows.append((row, rhs0 + k2 * D, ('PAR2', i, j, k0, f, 0)))
        return rows

    def parallel_rows(self, i, j, grp):
        """Lemma PAR: squares i, j with equal reference angle; options (i,k),(j,k) share n0.
        Union of both options implies, with s=(e_i+e_j)/2, delta=e_i-e_j, D=w_i+w_j, kappa=1-Ymax:
            X + M_f(s, Y) - sigma*(kappa/2)*delta >= 1 - E      (kappa >= 0, sigma = +-1, f = 1, 2)
            X + M_f(s, Y) >= 1 + (kappa/2)*D - E                 (kappa < 0)
        E = D^2/4 + D^3/12 + (wm^2/2) max(0,-X_L) + (wm^3/6) Ymax,  wm = max(w_i, w_j)."""
        cfg = self.cfg
        (p0, k0) = grp[0]
        c, s_ = cfg.cs[p0]
        n0 = normal(c, s_, k0); t0 = rot90(n0)
        (XL, XU), (YL, YU) = self.XY_ranges(i, j, n0, t0)
        wi, wj = self.w[i], self.w[j]
        D = wi + wj; ws = D / 2; wm = max(wi, wj)
        Ymax = max(abs(YL), abs(YU))
        E = D * D / 4 + D ** 3 / 12 + (wm * wm / 2) * max(F(0), -XL) + (wm ** 3 / 6) * Ymax
        kappa = 1 - Ymax
        xi, yi, xj, yj = self.ix(i), self.iy(i), self.ix(j), self.iy(j)
        ei, ej = self.ie(i), self.ie(j)
        rows = []
        for f in (1, 2):
            sg = 1 if f == 1 else -1
            base = {}
            def add(v, val):
                base[v] = base.get(v, F(0)) + val
            add(xj, n0[0] + sg * ws * t0[0]); add(yj, n0[1] + sg * ws * t0[1])
            add(xi, -(n0[0] + sg * ws * t0[0])); add(yi, -(n0[1] + sg * ws * t0[1]))
            Yb = YL if f == 1 else YU
            add(ei, Yb / 2); add(ej, Yb / 2)          # s * Y_b
            rhs0 = 1 - E + (ws * YL if f == 1 else -ws * YU)
            if kappa >= 0:
                for sigma in (1, -1):
                    row = dict(base)
                    row[ei] = row.get(ei, F(0)) - sigma * kappa / 2
                    row[ej] = row.get(ej, F(0)) + sigma * kappa / 2
                    row = {v: q for v, q in row.items() if q != 0}
                    rows.append((row, rhs0, ('PAR', i, j, k0, f, sigma)))
            else:
                row = {v: q for v, q in base.items() if q != 0}
                rows.append((row, rhs0 + kappa / 2 * D, ('PAR', i, j, k0, f, 0)))
        return rows

    # ---- rows: list of (dict var->Fraction, rhs Fraction, tag)
    def wall_rows(self):
        cfg = self.cfg
        rows = []
        if not hasattr(self, 'WLINES'):
            self.WLINES = {}
        for i in range(cfg.n):
            c, s = cfg.cs[i]
            if i not in self.WLINES:
                self.WLINES[i] = omega_lines(c, s, self.elo[i], self.ehi[i], scale=F(1, 2), shift=F(0))
            for li, (a, b) in enumerate(self.WLINES[i]):
                ie = self.ie(i)
                rows.append(({self.ix(i): F(1), ie: -b}, a, ('WL', i, li)))
                rows.append(({self.iL: F(1), self.ix(i): F(-1), ie: -b}, a, ('WR', i, li)))
                rows.append(({self.iy(i): F(1), ie: -b}, a, ('WB', i, li)))
                rows.append(({self.iL: F(1), self.iy(i): F(-1), ie: -b}, a, ('WT', i, li)))
        return rows

    def pair_rows(self, i, j, p, k):
        cfg = self.cfg
        c, s = cfg.cs[p]
        n0 = normal(c, s, k); t0 = rot90(n0)
        (XL, XU), (YL, YU) = self.XY_ranges(i, j, n0, t0)
        w = self.w[p]
        C = (w * w / 2) * max(F(0), -XL) + (w ** 3 / 6) * max(abs(YL), abs(YU))
        ci, si = cfg.cs[i]; cj, sj = cfg.cs[j]
        cd, sd = ci * cj + si * sj, si * cj - ci * sj
        if not hasattr(self, 'HLINES'):
            self.HLINES = {}
        if (i, j) not in self.HLINES:
            self.HLINES[(i, j)] = H_lines(cd, sd, self.elo[i] - self.ehi[j], self.ehi[i] - self.elo[j])
        hl = self.HLINES[(i, j)]
        rows = []
        xi, yi, xj, yj = self.ix(i), self.iy(i), self.ix(j), self.iy(j)
        ep, ei, ej = self.ie(p), self.ie(i), self.ie(j)
        for f in (1, 2):
            sg = 1 if f == 1 else -1
            base = {}
            def add(v, val):
                base[v] = base.get(v, F(0)) + val
            # X = n0.(z_j - z_i),  sg*w*Y
            mc = self.ehi[p] if f == 1 else self.elo[p]   # e Y <= ehi Y + e Y_L - ehi Y_L ; <= elo Y + e Y_U - elo Y_U
            add(xj, n0[0] + mc * t0[0]); add(yj, n0[1] + mc * t0[1])
            add(xi, -(n0[0] + mc * t0[0])); add(yi, -(n0[1] + mc * t0[1]))
            add(ep, YL if f == 1 else YU)
            rhs0 = -C + (mc * YL if f == 1 else mc * YU)
            for li, (a, b) in enumerate(hl):
                row = dict(base)
                row[ei] = row.get(ei, F(0)) - b
                row[ej] = row.get(ej, F(0)) + b
                row = {v: q for v, q in row.items() if q != 0}
                rows.append((row, a + rhs0, ('P', i, j, p, k, f, li)))
        return rows


def solve_lp(node, rows):
    lo, hi = node.bounds()
    nv = node.nv
    h = highspy.Highs()
    h.setOptionValue('output_flag', False)
    h.setOptionValue('threads', 1)
    h.setOptionValue('presolve', 'off')
    h.setOptionValue('primal_feasibility_tolerance', 1e-10)
    h.setOptionValue('dual_feasibility_tolerance', 1e-10)
    lp = highspy.HighsLp()
    lp.num_col_ = nv
    lp.num_row_ = len(rows)
    cost = np.zeros(nv); cost[node.iL] = 1.0
    lp.col_cost_ = cost
    lp.col_lower_ = np.array([float(v) for v in lo])
    lp.col_upper_ = np.array([float(v) for v in hi])
    lp.row_lower_ = np.array([float(r[1]) for r in rows])
    lp.row_upper_ = np.full(len(rows), highspy.kHighsInf)
    starts, idx, vals = [0], [], []
    for (row, rhs, tag) in rows:
        for v, q in sorted(row.items()):
            idx.append(v); vals.append(float(q))
        starts.append(len(idx))
    lp.a_matrix_.format_ = highspy.MatrixFormat.kRowwise
    lp.a_matrix_.start_ = np.array(starts, dtype=np.int32)
    lp.a_matrix_.index_ = np.array(idx, dtype=np.int32)
    lp.a_matrix_.value_ = np.array(vals)
    lp.a_matrix_.num_col_ = nv
    lp.a_matrix_.num_row_ = len(rows)
    h.passModel(lp)
    h.run()
    st = h.getModelStatus()
    if st == highspy.HighsModelStatus.kOptimal:
        sol = h.getSolution()
        return 'opt', h.getInfo().objective_function_value, list(sol.row_dual), list(sol.col_value)
    if st == highspy.HighsModelStatus.kInfeasible:
        _r = h.getDualRay()
        has, ray = _r[-2], _r[-1]
        return 'inf', None, list(ray) if has else None, None
    return str(st), None, None, None


def exact_bound(node, rows, y, farkas=False):
    """Safe bound from multipliers y (floats), exact in Fractions.
    Objective case: L >= y.b + sum_k min(r_k lo_k, r_k hi_k), r = e_L - A^T y.
    Farkas case: returns y.b + sum_k min(-(A^T y)_k lo_k, ...) > 0 proves infeasibility (value = +inf)."""
    lo, hi = node.bounds()
    yq = []
    for v in y:
        q = F(v).limit_denominator(10 ** 15) if v > 0 else F(0)
        yq.append(q)
    if farkas:
        # HiGHS ray sign: try both signs
        best = None
        for sgn in (1, -1):
            yy = [max(F(0), sgn * F(v).limit_denominator(10 ** 15)) for v in y]
            r = [F(0)] * node.nv
            val = F(0)
            for (row, rhs, tag), q in zip(rows, yy):
                if q == 0:
                    continue
                val += q * rhs
                for v, a in row.items():
                    r[v] -= q * a
            for k in range(node.nv):
                val += min(r[k] * lo[k], r[k] * hi[k])
            if best is None or val > best:
                best = val
        return best  # >0 certifies infeasibility
    r = [F(0)] * node.nv
    r[node.iL] = F(1)
    val = F(0)
    for (row, rhs, tag), q in zip(rows, yq):
        if q == 0:
            continue
        val += q * rhs
        for v, a in row.items():
            r[v] -= q * a
    for k in range(node.nv):
        val += min(r[k] * lo[k], r[k] * hi[k])
    return val


def true_violation(node, x, i, j):
    """float: max over options of (n.(z_j-z_i) - H) at LP point x (angles phi0+e); <0 means overlap."""
    cfg = node.cfg
    best = -1e9
    phi = [cfg.phi0[q] + x[node.ie(q)] for q in (i, j)]
    zi = (x[node.ix(i)], x[node.iy(i)]); zj = (x[node.ix(j)], x[node.iy(j)])
    d = (zj[0] - zi[0], zj[1] - zi[1])
    h = H_float(phi[0] - phi[1])
    for a in phi:
        for k in range(4):
            ang = a + k * math.pi / 2
            best = max(best, math.cos(ang) * d[0] + math.sin(ang) * d[1] - h)
    return best


def node_bound(cfg, r, w, target=None, max_nodes=60, log=None, keep_cert=False, rx=None, ry=None, elo=None, ehi=None):
    """Branch-and-bound over unforced pairs. Returns dict with exact bound (Fraction) and stats."""
    t0 = time.time()
    node = Node(cfg, r, w, rx=rx, ry=ry, elo=elo, ehi=ehi)
    forced, unforced, empty = node.classify()
    if empty:
        return {'bound': 'INF(empty pair)', 'empty': empty, 'nforced': len(forced), 'nunforced': len(unforced)}
    base_rows = node.wall_rows()
    for (i, j), grp in forced.items():
        base_rows += node.group_rows(i, j, grp)
    # B&B
    stack = [dict()]  # each: extra choices {(i,j): (p,k)}
    leaves = []
    nodes = 0
    open_bounds = []
    while stack:
        ch = stack.pop()
        nodes += 1
        rows = list(base_rows)
        for (i, j), grp in ch.items():
            rows += node.group_rows(i, j, grp)
        st, val, y, x = solve_lp(node, rows)
        if st == 'inf':
            fb = exact_bound(node, rows, y, farkas=True) if y is not None else None
            leaves.append({'choices': {f"{a}-{b}": o for (a, b), o in ch.items()}, 'status': 'inf',
                           'farkas': float(fb) if fb is not None else None,
                           'exact': (fb is not None and fb > 0)})
            continue
        if st != 'opt':
            leaves.append({'status': st, 'exact': False, 'bound': None})
            continue
        eb = exact_bound(node, rows, y)
        # choose branching pair: unforced, not chosen, most violated at LP point
        worst, wp = 0.0, None
        if target is None or eb <= target:
            for (i, j), poss in unforced.items():
                if (i, j) in ch:
                    continue
                v = true_violation(node, x, i, j)
                if v < worst - 1e-9:
                    worst, wp = v, (i, j)
        if wp is None or nodes >= max_nodes:
            leaves.append({'choices': {f"{a}-{b}": o for (a, b), o in ch.items()}, 'status': 'opt',
                           'lp': val, 'exact_bound': eb, 'viol': worst, 'closed_by_cap': wp is not None})
            continue
        for o in unforced[wp]:
            c2 = dict(ch); c2[wp] = o
            stack.append(c2)
    exact_vals = []
    ok = True
    for lf in leaves:
        if lf['status'] == 'opt':
            exact_vals.append(lf['exact_bound'])
        elif lf['status'] == 'inf' and lf['exact']:
            continue
        else:
            ok = False
    bound = min(exact_vals) if exact_vals else None
    res = {'bound': bound, 'bound_f': float(bound) if bound is not None else None, 'ok': ok,
           'nforced': len(forced), 'nunforced': len(unforced), 'nodes': nodes, 'nleaves': len(leaves),
           'time': time.time() - t0,
           'capped': any(lf.get('closed_by_cap') for lf in leaves)}
    if keep_cert:
        res['node'] = node; res['forced'] = forced; res['unforced'] = unforced; res['leaves'] = leaves
    return res


def node_bound_tree(cfg, r, w, target=None, max_nodes=400, rx=None, ry=None, elo=None, ehi=None, choices=None):
    """Same as node_bound, but keeps an explicit branching tree and per-leaf multipliers (certificate).
    choices: dict (i,j) -> option group already decided above this node (their rows are added to every LP)."""
    t0 = time.time()
    node = Node(cfg, r, w, rx=rx, ry=ry, elo=elo, ehi=ehi)
    forced, unforced, empty = node.classify()
    choices = dict(choices or {})
    for pr in choices:
        forced.pop(pr, None); unforced.pop(pr, None)
    cert = {'name': cfg.name, 'n': cfg.n,
            'X': [str(v) for v in cfg.X], 'Y': [str(v) for v in cfg.Y], 't': [str(v) for v in cfg.t],
            'r': [str(v) for v in node.r], 'w': [str(v) for v in node.w], 'Lmax': str(node.Lmax),
            'rx': [str(v) for v in node.rx], 'ry': [str(v) for v in node.ry],
            'elo': [str(v) for v in node.elo], 'ehi': [str(v) for v in node.ehi],
            'forced': [[i, j, [list(o) for o in grp]] for (i, j), grp in sorted(forced.items())],
            'choices': [[i, j, [list(o) for o in grp]] for (i, j), grp in sorted(choices.items())],
            'parver': Node.PARVER,
            'empty': [list(p) for p in empty]}
    if empty:
        cert['tree'] = {'leaf': 'empty', 'pair': list(empty[0])}
        cert['claimed_bound'] = 'inf'
        return cert, None
    base_rows = node.wall_rows()
    for (i, j), grp in forced.items():
        base_rows += node.group_rows(i, j, grp)
    for (i, j), grp in choices.items():
        base_rows += node.group_rows(i, j, grp)
    nodes = [0]
    leaf_bounds = []

    def rec(ch):
        nodes[0] += 1
        rows = list(base_rows)
        for (i, j), grp in ch.items():
            rows += node.group_rows(i, j, grp)
        st, val, y, x = solve_lp(node, rows)
        if st == 'inf':
            fb = exact_bound(node, rows, y, farkas=True) if y is not None else None
            yy = [float(v) for v in y] if y is not None else []
            # store ray with sign that certified
            return {'leaf': 'inf', 'mult': {json.dumps(list(t[2])): v for (t, v) in zip(rows, yy) if v != 0},
                    'farkas_value': str(fb) if fb is not None else None}
        if st != 'opt':
            raise RuntimeError('LP status ' + st)
        eb = exact_bound(node, rows, y)
        wp = None
        worst = 0.0
        if (target is None or eb <= target) and nodes[0] < max_nodes:
            for (i, j), groups in unforced.items():
                if (i, j) in ch:
                    continue
                v = true_violation(node, x, i, j)
                if v < worst - 1e-9:
                    worst, wp = v, (i, j)
        if wp is None:
            leaf_bounds.append(eb)
            return {'leaf': 'opt', 'lp': val, 'bound': str(eb),
                    'mult': {json.dumps(list(t[2])): float(v) for (t, v) in zip(rows, y) if v > 0}}
        kids = []
        for g in unforced[wp]:
            c2 = dict(ch); c2[wp] = g
            kids.append({'group': [list(o) for o in g], 'sub': rec(c2)})
        return {'branch': list(wp), 'kids': kids}

    tree = rec({})
    cert['tree'] = tree
    cert['wall_lines'] = {str(i): [[str(a), str(b)] for (a, b) in L] for i, L in node.WLINES.items()}
    cert['H_lines'] = {'%d,%d' % k: [[str(a), str(b)] for (a, b) in L] for k, L in getattr(node, 'HLINES', {}).items()}
    cb = min(leaf_bounds) if leaf_bounds else None
    cert['claimed_bound'] = str(cb) if cb is not None else 'inf'
    cert['stats'] = {'nodes': nodes[0], 'time': time.time() - t0, 'nforced': len(forced), 'nunforced': len(unforced)}
    return cert, cb
