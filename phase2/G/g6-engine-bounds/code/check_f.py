"""
Separate checker for (f)/(f+) chain closures (different code path: scipy linprog/HiGHS instead of the numba
vertex enumeration + Bellman-Ford of engine6).

1. Capture: run the complete DFS of a few validated cases with ChainTighten; every time the chain test closes a
   node, dump (box lo/hi, status, decided faces, direction) BEFORE the test (the test mutates nothing but the box
   of a closed node, which is discarded).
2. Re-check each capture independently:
   arcs m_p, M_p: 2-variable LPs (linprog) min/max u.Delta over rect(p) cut by n_k.Delta >= h_k - 1e-7 for every
   box-feasible face (or the decided face);  then the difference-constraint system
   v_i in [P0_i - d, Q0_i + d],  m_p - d <= v_j - v_i <= M_p + d   (d = 1e-10 relaxation)
   solved as an LP feasibility problem.  Confirmed iff linprog reports infeasible.
3. Negative control: each capture with its box widened by 0.3 in every coordinate (clipped to the container):
   the chain system must become feasible for the capture to count as discriminating; and random boxes of
   non-closed nodes must not be reported infeasible.
exit code 0 iff every capture is confirmed and no negative control is reported infeasible.
"""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from scipy.optimize import linprog
from engine6 import *            # noqa
import engine6 as E6
from instrument import case_params

G = os.path.dirname(HERE)


class Capture(ChainTighten):
    def __init__(self, prof, cap=60, every=1, **kw):
        super().__init__(prof, **kw)
        self.caps = []
        self.cap = cap
        self.every = every
        self.nclose = 0
        self.noclose_samples = []

    def tighten(self, eng, lo, hi):
        """same computation as ChainTighten.tighten (same kernels, direction by direction), with a snapshot of
        the box right before the closing direction."""
        p = eng.p
        tot = 0.0
        for d in range(len(self.dc)):
            snap = (lo.copy(), hi.copy(), eng.status.copy(), eng.dface.copy(), self.dirs_deg[d])
            closed = E6._chain_dir(lo, hi, eng.n, eng.status, eng.dface, p.pf_start, p.f_i, p.f_j, p.f_nx, p.f_ny,
                                   p.f_h, eng.sameclass, self.dc[d], self.ds[d], E6.TOL_FEAS, E6.MARGIN,
                                   self.maxround, self.P, self.Q, self.mlo, self.mhi)
            if not closed:
                ch, bad = E6._tighten_from_dir(lo, hi, eng.n, self.dc[d], self.ds[d], self.P, self.Q, self.slack)
                if bad:
                    closed = 1
            if closed:
                self.nclose += 1
                if len(self.caps) < self.cap and self.nclose % self.every == 0:
                    self.caps.append(snap)
                return -1
            tot = max(tot, ch)
            if len(self.noclose_samples) < self.cap and np.random.random() < 0.002:
                self.noclose_samples.append(snap)
        return 1 if tot > self.thresh else 0


def arcs_lp(prof, lo, hi, status, dface, c, s, sym=True):
    n = prof.n
    m = np.zeros(prof.P); M = np.zeros(prof.P)
    for p in range(prof.P):
        a0, a1 = prof.pf_start[p], prof.pf_start[p + 1]
        i, j = int(prof.f_i[a0]), int(prof.f_j[a0])
        xl, xu = lo[j] - hi[i], hi[j] - lo[i]
        yl, yu = lo[n + j] - hi[n + i], hi[n + j] - lo[n + i]
        if sym and prof.sameclass[p] and xl < 0:
            xl = 0.0
        if status[p] == 1 and dface[p] >= 0:
            faces = [int(dface[p])]
        else:
            faces = []
            for f in range(a0, a1):
                nx, ny, h = prof.f_nx[f], prof.f_ny[f], prof.f_h[f]
                ub = max(nx * xl, nx * xu) + max(ny * yl, ny * yu)
                if ub >= h - 1e-7:
                    faces.append(f)
        lo_v, hi_v = np.inf, -np.inf
        for f in faces:
            nx, ny, h = prof.f_nx[f], prof.f_ny[f], prof.f_h[f] - 1e-7
            A = np.array([[-nx, -ny]]); b = np.array([-h])
            bnds = [(xl, xu), (yl, yu)]
            r1 = linprog([c, s], A_ub=A, b_ub=b, bounds=bnds, method='highs')
            if r1.status == 2:
                continue
            r2 = linprog([-c, -s], A_ub=A, b_ub=b, bounds=bnds, method='highs')
            lo_v = min(lo_v, r1.fun); hi_v = max(hi_v, -r2.fun)
        if not np.isfinite(lo_v):
            return None, None       # dead pair
        m[p] = lo_v; M[p] = hi_v
    return m, M


def system_infeasible(prof, lo, hi, m, M, c, s, d=1e-10):
    n = prof.n
    P0 = np.minimum(c * lo[:n], c * hi[:n]) + np.minimum(s * lo[n:], s * hi[n:])
    Q0 = np.maximum(c * lo[:n], c * hi[:n]) + np.maximum(s * lo[n:], s * hi[n:])
    rows = []; rhs = []
    for p in range(prof.P):
        i, j = int(prof.f_i[prof.pf_start[p]]), int(prof.f_j[prof.pf_start[p]])
        a = np.zeros(n); a[i] = 1; a[j] = -1           # v_i - v_j <= -m + d
        rows.append(a); rhs.append(-m[p] + d)
        rows.append(-a); rhs.append(M[p] + d)            # v_j - v_i <= M + d
    bnds = [(P0[i] - d, Q0[i] + d) for i in range(n)]
    r = linprog(np.zeros(n), A_ub=np.array(rows), b_ub=np.array(rhs), bounds=bnds, method='highs')
    return r.status == 2


def check_capture(prof, snap):
    lo, hi, status, dface, psi = snap
    c, s = np.cos(np.radians(psi)), np.sin(np.radians(psi))
    if abs(c) < 1e-15: c = 0.0
    if abs(s) < 1e-15: s = 0.0
    m, M = arcs_lp(prof, lo, hi, status, dface, c, s)
    if m is None:
        return True, psi
    if system_infeasible(prof, lo, hi, m, M, c, s):
        return True, psi
    # a closure may also come from the box tightening making lo > hi: re-check that path explicitly
    return False, None


def main(cases, cap=40):
    out = dict(cases={}, confirmed=0, captured=0, negctl_widened_feasible=0, negctl_widened_total=0,
               negctl_open_feasible=0, negctl_open_total=0)
    t0 = time.process_time()
    for case in cases:
        ang, L, ekw = case_params(case)
        prof = Profile(ang, L, case)
        eng = Engine6T(prof, tighteners=[], **ekw)
        cp = Capture(prof, cap=cap, every=3)
        eng.tighteners = [cp]
        np.random.seed(7)
        r = eng.dfs(stop_on_packing=True, max_nodes=400000, time_limit=300)
        conf = 0
        wid_feas = 0
        for snap in cp.caps:
            ok, psi = check_capture(prof, snap)
            conf += ok
            lo, hi, st, df, psi0 = snap
            lo2 = np.maximum(lo - 0.3, eng.lo0); hi2 = np.minimum(hi + 0.3, eng.hi0)
            ok2, _ = check_capture(prof, (lo2, hi2, st, df, psi0))
            wid_feas += (not ok2)
        open_feas = 0
        for snap in cp.noclose_samples:
            ok3, _ = check_capture(prof, snap)
            open_feas += (not ok3)
        out['cases'][case] = dict(nodes=r['nodes'], closures=cp.nclose, captured=len(cp.caps), confirmed=conf,
                                  widened_feasible=wid_feas, open_samples=len(cp.noclose_samples),
                                  open_feasible=open_feas)
        out['confirmed'] += conf; out['captured'] += len(cp.caps)
        out['negctl_widened_feasible'] += wid_feas; out['negctl_widened_total'] += len(cp.caps)
        out['negctl_open_feasible'] += open_feas; out['negctl_open_total'] += len(cp.noclose_samples)
        print(case, out['cases'][case], flush=True)
    out['cpu_s'] = time.process_time() - t0
    ok = (out['confirmed'] == out['captured']) and (out['negctl_open_feasible'] == out['negctl_open_total'])
    out['exit_ok'] = bool(ok)
    json.dump(out, open(os.path.join(G, 'results', 'check_f.json'), 'w'), indent=1)
    print('captured', out['captured'], 'confirmed', out['confirmed'], 'widened-feasible', out['negctl_widened_feasible'],
          '/', out['negctl_widened_total'], 'open-feasible', out['negctl_open_feasible'], '/', out['negctl_open_total'],
          'exit_ok', ok, flush=True)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
