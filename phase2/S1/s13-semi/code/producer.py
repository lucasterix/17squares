"""p2-s13-semi PRODUCER (float search for certificates; nothing here is trusted without exact replay).

Node N = pose box B = prod_i [lo_i, hi_i] in P13 = (phi0, phi3, phi8, phi7), fibre |w_j| <= D (35 coordinates),
side L = U + DL.  For a node system s (rows g_p, p = 1..m) and a certificate the claim is: no z in N solves
g_p(z) + aL_p DL >= 0 for all p.
Taylor at z0 = (p0 = centre of B, fibre 0): for |z_k - z0_k| <= beta_k D (beta_P = h_P / D fixed),
    g_p(z) <= g_p(z0) + grad g_p(z0).(z - z0) + (D^2/2) q_p(beta),     q_p = HINF x arb Hessian bound over B(3/100).
Target (j, sigma), lambda >= 0:  sigma w_j / D <= lam.(g0 + aL DL)/D + sum_k E_k beta_k + (D/2) lam.q(beta),
    E_k >= |(G^T lam)_k + sigma delta_jk|  -> Jacobi sweep  beta_j <- min(beta_j, ceil_grid(max_sigma bound)).
Closure, lambda >= 0, sum = 1:  lam.(g0 + aL DL) + D sum_k E_k beta_k + (D^2/2) lam.q(beta) < 0  -> node empty.
A target bound < 0 for both signs also empties the node.
"""
import os, sys, json, time, math
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import highspy
from fractions import Fraction
import common as C

HINF = 1.05
BGRID = 2.0 ** 40         # beta grid (rounded up)
LGRID = 2.0 ** 48         # lambda grid (rounded down)
IMPROVE = 1e-3            # only record / apply target updates that lower beta_j by more than this
CLOSE_TOL = 1e-9          # float closure value must be below -CLOSE_TOL
INF = highspy.kHighsInf


class LP:
    """min c.x, x = (lam (m), u (NV)) >= 0;  rows k: (G^T lam)_k - u_k <= r1_k;  NV+k: -(G^T lam)_k - u_k <= r2_k;
    row 2NV: sum lam in [nlo, nhi]"""

    def __init__(self, G):
        m, nv = G.shape
        self.m, self.nv = m, nv
        cols_start, idx, val = [0], [], []
        GT = G.T
        for p in range(m):
            for k in range(nv):
                if G[p, k] != 0.0:
                    idx.append(k); val.append(G[p, k])
                    idx.append(nv + k); val.append(-G[p, k])
            idx.append(2 * nv); val.append(1.0)
            cols_start.append(len(idx))
        for k in range(nv):
            idx.append(k); val.append(-1.0)
            idx.append(nv + k); val.append(-1.0)
            cols_start.append(len(idx))
        lp = highspy.HighsLp()
        lp.num_col_ = m + nv
        lp.num_row_ = 2 * nv + 1
        lp.col_cost_ = np.zeros(m + nv)
        lp.col_lower_ = np.zeros(m + nv)
        lp.col_upper_ = np.full(m + nv, INF)
        lp.row_lower_ = np.full(2 * nv + 1, -INF)
        ru = np.zeros(2 * nv + 1); ru[2 * nv] = INF
        lp.row_upper_ = ru
        lp.a_matrix_.format_ = highspy.MatrixFormat.kColwise
        lp.a_matrix_.start_ = np.array(cols_start, dtype=np.int32)
        lp.a_matrix_.index_ = np.array(idx, dtype=np.int32)
        lp.a_matrix_.value_ = np.array(val)
        h = highspy.Highs()
        h.setOptionValue("output_flag", False)
        h.setOptionValue("threads", 1)
        h.passModel(lp)
        self.h = h
        self.cur = None       # current target (j, sigma) or 'closure'

    def set_cost(self, c):
        self.h.changeColsCost(len(c), np.arange(len(c), dtype=np.int32), np.asarray(c, dtype=float))

    def _reset(self):
        h, nv = self.h, self.nv
        if self.cur is None:
            return
        if self.cur == "closure":
            h.changeRowBounds(2 * nv, -INF, INF)
        else:
            j, s = self.cur
            h.changeRowBounds(j, -INF, 0.0)
            h.changeRowBounds(nv + j, -INF, 0.0)
        self.cur = None

    def solve_target(self, j, s):
        self._reset()
        h, nv = self.h, self.nv
        h.changeRowBounds(j, -INF, -float(s))
        h.changeRowBounds(nv + j, -INF, float(s))
        self.cur = (j, s)
        return self._run()

    def solve_closure(self):
        self._reset()
        self.h.changeRowBounds(2 * self.nv, 1.0, 1.0)
        self.cur = "closure"
        return self._run()

    def _run(self):
        h = self.h
        h.run()
        st = h.getModelStatus()
        if st == highspy.HighsModelStatus.kOptimal:
            x = np.array(h.getSolution().col_value)
            return "opt", h.getInfo().objective_function_value, x[:self.m]
        if st in (highspy.HighsModelStatus.kUnbounded, highspy.HighsModelStatus.kUnboundedOrInfeasible):
            return "unb", -np.inf, None
        return "fail", np.inf, None


def qvec(Ms, beta):
    return np.array([beta @ M @ beta for M in Ms])


def lam_round(lam):
    """lambda on the grid 2^-48, rounded DOWN (any lambda >= 0 is a valid multiplier); int64 numerators"""
    L = np.floor(np.maximum(lam, 0.0) * LGRID)
    assert L.max() < 2.0 ** 62
    return L.astype(np.int64)


def replay_float(g0, G, Ms, D, beta0, steps):
    """float re-evaluation of a recorded certificate with the rounded lambdas (producer self-check; FLOAT)"""
    beta = beta0.copy()
    for kind, data in steps:
        if kind == "sweep":
            q = qvec(Ms, beta)
            new = beta.copy()
            for j, lp_, lm_ in data:
                vals = []
                for s, L in ((1, lp_), (-1, lm_)):
                    lam = L / LGRID
                    e = G.T @ lam
                    e[j] += s
                    vals.append(lam @ g0 / D + np.abs(e) @ beta + 0.5 * D * lam @ q)
                new[j] = min(beta[j], math.ceil(max(vals) * BGRID) / BGRID)
                if max(vals) < 0:
                    return -1.0, beta
            beta = new
        else:
            lam = data / LGRID
            q = qvec(Ms, beta)
            return lam @ g0 + D * (np.abs(G.T @ lam) @ beta) + 0.5 * D * D * (lam @ q), beta
    return None, beta


def node_system(si, lo, hi, D, DL, Ms, maxsweeps=12, targets=None, record=True):
    """one node system. lo, hi: float arrays (4). Returns dict(closed, steps, sweeps, value, maxbeta)."""
    rep = C.SYSROWS[si][0]
    p0 = 0.5 * (lo + hi)
    hv = 0.5 * (hi - lo)
    z0 = np.zeros(C.NV)
    z0[C.PID] = p0
    g0, G = C.rows_grads(rep, z0, DL)
    beta = np.ones(C.NV)
    beta[C.PID] = hv / D
    beta0 = beta.copy()
    lp = LP(G)
    tg = C.FIB if targets is None else targets
    steps = []
    val = None
    for sw in range(maxsweeps + 1):
        q = qvec(Ms, beta)
        cost = np.concatenate([g0 / D + 0.5 * D * q, beta])
        lp.set_cost(cost)
        st, v, lam = lp.solve_closure()
        if st == "opt":
            val = v * D
            if val < -CLOSE_TOL:
                L = lam_round(lam)
                steps.append(("closure", L))
                fv, _ = replay_float(g0, G, Ms, D, beta0, steps)
                if fv is not None and fv < -0.5 * CLOSE_TOL:
                    return dict(closed=True, steps=steps, sweeps=sw, value=float(fv), maxbeta=float(beta[C.FIB].max()),
                                beta=beta)
                steps.pop()
        if sw == maxsweeps:
            break
        new = beta.copy()
        rec = []
        empty = False
        for j in tg:
            vals, lams = [], []
            for s in (1, -1):
                st, v, lam = lp.solve_target(j, s)
                if st == "unb":
                    vals.append(-np.inf); lams.append(None)
                elif st == "opt":
                    vals.append(v); lams.append(lam)
                else:
                    vals.append(np.inf); lams.append(None)
            b = max(vals)
            if b < beta[j] - IMPROVE and all(l is not None for l in lams):
                bnew = math.ceil(b * BGRID) / BGRID
                new[j] = bnew
                rec.append((j, lam_round(lams[0]), lam_round(lams[1])))
                if b < 0:
                    empty = True
                    break
        if not rec:
            break
        steps.append(("sweep", rec))
        if empty:
            fv, _ = replay_float(g0, G, Ms, D, beta0, steps)
            if fv is not None and fv < 0:
                return dict(closed=True, steps=steps, sweeps=sw + 1, value=-1.0, maxbeta=0.0, beta=new)
            steps.pop()
            break
        # apply exactly what the replay will see (rounded lambdas)
        _, beta_r = replay_float(g0, G, Ms, D, beta0, steps)
        beta = np.maximum(beta_r, 0.0)
    return dict(closed=False, steps=steps, sweeps=len(steps), value=val, maxbeta=float(beta[C.FIB].max()), beta=beta)


class Ctx:
    def __init__(self, hessfile, hinf=HINF):
        HB, meta = C.load_hess(hessfile)
        self.HB = HB
        self.Ms = [C.system_hess(si, HB, hinf) for si in range(len(C.SYSTEMS))]
        self.order = list(range(len(C.SYSTEMS)))

    def node(self, lo, hi, D, DL, stop_on_fail=True, systems=None, **kw):
        out = {}
        order = self.order if systems is None else systems
        for si in list(order):
            r = node_system(si, lo, hi, D, DL, self.Ms[si], **kw)
            out[si] = r
            if not r["closed"]:
                if systems is None:
                    self.order = [si] + [x for x in self.order if x != si]
                if stop_on_fail:
                    return False, out
        return all(r["closed"] for r in out.values()), out
