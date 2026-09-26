"""
(p) pair-face probing (constructive disjunction with FBBT) -- reference variant, not one of (f)/(g)/(h).
For every undecided pair with >= 2 box-feasible faces: for each face, FBBT(rows + that face) on a copy of the box;
faces whose FBBT is infeasible are eliminated; if none survives the node is closed; if one survives it is forced
(row added, pair decided); the box is replaced by its intersection with the hull of the surviving faces' boxes.
Sound for every packing of the node region (each packing satisfies some face; FBBT is a valid relaxation).
"""
import time
import numpy as np
from numba import njit

from engine import _fbbt
from engine6 import TOL_FEAS, DECIDED, BIG, Engine, MARGIN, _chain_all, chain_directions


@njit(cache=True)
def _probe(lo, hi, n, status, pf_start, f_i, f_j, f_nx, f_ny, f_h, sameclass, rptr, rcol, rval, rlb, rub, nrows,
           maxround, tol_feas, lw, hw, lu, hu, forced, use_chain, dface, dc, ds, cmaxround, cP, cQ, cmlo, cmhi):
    """returns (-1 closed | number of forced pairs written to forced[]), and tightens lo/hi in place."""
    NP = status.shape[0]
    nf = 0
    N2 = lo.shape[0]
    s0 = rptr[nrows]
    for p in range(NP):
        if status[p] != 0:
            continue
        i = f_i[pf_start[p]]
        j = f_j[pf_start[p]]
        dxl = lo[j] - hi[i]; dxu = hi[j] - lo[i]
        dyl = lo[n + j] - hi[n + i]; dyu = hi[n + j] - lo[n + i]
        if sameclass[p] and dxl < 0.0:
            dxl = 0.0
        cnt = 0
        for f in range(pf_start[p], pf_start[p + 1]):
            nx = f_nx[f]; ny = f_ny[f]
            ub = (nx * dxu if nx > 0 else nx * dxl) + (ny * dyu if ny > 0 else ny * dyl)
            if ub >= f_h[f] - tol_feas:
                cnt += 1
        if cnt < 2:
            continue
        nsurv = 0
        lastf = -1
        for k in range(N2):
            lu[k] = 1e300
            hu[k] = -1e300
        for f in range(pf_start[p], pf_start[p + 1]):
            nx = f_nx[f]; ny = f_ny[f]
            ub = (nx * dxu if nx > 0 else nx * dxl) + (ny * dyu if ny > 0 else ny * dyl)
            if ub < f_h[f] - tol_feas:
                continue
            # temporary row at index nrows: -nx x_i - ny y_i + nx x_j + ny y_j >= h
            q = s0
            rcol[q] = i; rval[q] = -nx; q += 1
            rcol[q] = n + i; rval[q] = -ny; q += 1
            rcol[q] = j; rval[q] = nx; q += 1
            rcol[q] = n + j; rval[q] = ny; q += 1
            rptr[nrows + 1] = q
            rlb[nrows] = f_h[f]
            rub[nrows] = 1e30
            for k in range(N2):
                lw[k] = lo[k]; hw[k] = hi[k]
            if sameclass[p]:
                # S1 consequence x_j >= x_i is a static row already (sym rows)
                pass
            inf = _fbbt(lw, hw, rptr, rcol, rval, rlb, rub, nrows + 1, maxround)
            if inf:
                continue
            if use_chain:
                # chain test on the probed box with the probed face treated as decided
                st0 = status[p]
                df0 = dface[p]
                status[p] = 1
                dface[p] = f
                dcl = _chain_all(lw, hw, n, status, dface, pf_start, f_i, f_j, f_nx, f_ny, f_h, sameclass, dc, ds,
                                 tol_feas, 1e-9, cmaxround, cP, cQ, cmlo, cmhi)
                status[p] = st0
                dface[p] = df0
                if dcl >= 0:
                    continue
            nsurv += 1
            lastf = f
            for k in range(N2):
                if lw[k] < lu[k]:
                    lu[k] = lw[k]
                if hw[k] > hu[k]:
                    hu[k] = hw[k]
        if nsurv == 0:
            return -1
        if nsurv == 1:
            forced[nf] = lastf
            nf += 1
        for k in range(N2):
            if lu[k] > lo[k]:
                lo[k] = lu[k]
            if hu[k] < hi[k]:
                hi[k] = hu[k]
            if lo[k] > hi[k] + 1e-9:
                return -1
    return nf


class Probe:
    name = 'p'
    rows_added = True

    def __init__(self, prof, maxround=6, chain=False, chain_mode='faces'):
        self.maxround = maxround
        self.use_chain = chain
        dd = chain_directions(prof, chain_mode)
        r = np.radians(np.array(dd))
        self.dc = np.cos(r); self.ds = np.sin(r)
        self.dc[np.abs(self.dc) < 1e-15] = 0.0; self.ds[np.abs(self.ds) < 1e-15] = 0.0
        self.cP = np.zeros(prof.n); self.cQ = np.zeros(prof.n)
        self.cmlo = np.zeros(prof.P); self.cmhi = np.zeros(prof.P)
        self.cmaxround = 2 * prof.n + 2
        if chain:
            self.name = 'pc'
        N2 = 2 * prof.n
        self.lw = np.zeros(N2); self.hw = np.zeros(N2); self.lu = np.zeros(N2); self.hu = np.zeros(N2)
        self.forced = np.zeros(prof.P, dtype=np.int64)
        self.cpu = 0.0
        self.calls = 0
        self.closed = 0
        self.nforced = 0

    def tighten(self, eng, lo, hi):
        t0 = time.process_time()
        p = eng.p
        lo_old = lo.copy(); hi_old = hi.copy()
        r = _probe(lo, hi, eng.n, eng.status, p.pf_start, p.f_i, p.f_j, p.f_nx, p.f_ny, p.f_h, eng.sameclass,
                   eng.rptr, eng.rcol, eng.rval, eng.rlb, eng.rub, eng.nrows, self.maxround, TOL_FEAS,
                   self.lw, self.hw, self.lu, self.hu, self.forced, self.use_chain, eng.dface, self.dc, self.ds,
                   self.cmaxround, self.cP, self.cQ, self.cmlo, self.cmhi)
        self.calls += 1
        if r < 0:
            self.closed += 1
            self.cpu += time.process_time() - t0
            return -1
        for k in range(r):
            f = int(self.forced[k])
            q = int(p.f_pair[f])
            if eng.status[q] == 0:
                eng.add_face_row(f)
                eng.status[q] = DECIDED
                self.nforced += 1
        ch = max(float(np.max(lo - lo_old)), float(np.max(hi_old - hi)))
        self.cpu += time.process_time() - t0
        return 1 if (r > 0 or ch > 1e-7) else 0


# ---------------------------------------------------------------------------------------------------------
# incremental chain-aware probing ('pci'): the arcs of all pairs are computed ONCE per call from the node box
# (valid for every packing of the node region, hence of every probed sub-region); a probe (pair p, face f)
# only replaces p's arc by the face-f arc on the probed box and uses the probed box for the square bounds.
# ---------------------------------------------------------------------------------------------------------
from engine6 import _rect_half_minmax, _pair_rect


@njit(cache=True)
def _arcs_dir(lo, hi, n, status, dface, pf_start, f_i, f_j, f_nx, f_ny, f_h, sameclass, c, s, tol_feas, mlo, mhi):
    NP = status.shape[0]
    for p in range(NP):
        i = f_i[pf_start[p]]
        j = f_j[pf_start[p]]
        xl, xu, yl, yu = _pair_rect(lo, hi, n, i, j, sameclass[p])
        m = 1e300
        M = -1e300
        anyf = False
        if status[p] == 1 and dface[p] >= 0:
            f = dface[p]
            mn, mx, ok = _rect_half_minmax(c, s, xl, xu, yl, yu, f_nx[f], f_ny[f], f_h[f] - tol_feas)
            if ok:
                m = mn; M = mx; anyf = True
        else:
            for f in range(pf_start[p], pf_start[p + 1]):
                mn, mx, ok = _rect_half_minmax(c, s, xl, xu, yl, yu, f_nx[f], f_ny[f], f_h[f] - tol_feas)
                if ok:
                    anyf = True
                    if mn < m:
                        m = mn
                    if mx > M:
                        M = mx
        if not anyf:
            return 1
        mlo[p] = m
        mhi[p] = M
    return 0


@njit(cache=True)
def _bf_override(lw, hw, n, pi, pj, c, s, mlo, mhi, op, olo, ohi, maxround, margin, P, Q):
    NP = pi.shape[0]
    for i in range(n):
        a1 = c * lw[i]; a2 = c * hw[i]; b1 = s * lw[n + i]; b2 = s * hw[n + i]
        P[i] = min(a1, a2) + min(b1, b2)
        Q[i] = max(a1, a2) + max(b1, b2)
    for rnd in range(maxround):
        changed = False
        for p in range(NP):
            i = pi[p]; j = pj[p]
            if p == op:
                m = olo; M = ohi
            else:
                m = mlo[p]; M = mhi[p]
            v = P[i] + m
            if v > P[j] + 1e-12:
                P[j] = v; changed = True
            v = Q[j] - m
            if v < Q[i] - 1e-12:
                Q[i] = v; changed = True
            v = P[j] - M
            if v > P[i] + 1e-12:
                P[i] = v; changed = True
            v = Q[i] + M
            if v < Q[j] - 1e-12:
                Q[j] = v; changed = True
        for i in range(n):
            if P[i] > Q[i] + margin:
                return 1
        if not changed:
            break
    return 0


@njit(cache=True)
def _probe_inc(lo, hi, n, status, dface, pf_start, f_i, f_j, f_nx, f_ny, f_h, sameclass, rptr, rcol, rval, rlb, rub,
               nrows, maxround, tol_feas, lw, hw, lu, hu, forced, dc, ds, cmaxround, cP, cQ, A_lo, A_hi, pi, pj,
               maxcnt):
    NP = status.shape[0]
    ND = dc.shape[0]
    N2 = lo.shape[0]
    for d in range(ND):
        if _arcs_dir(lo, hi, n, status, dface, pf_start, f_i, f_j, f_nx, f_ny, f_h, sameclass, dc[d], ds[d], tol_feas,
                     A_lo[d], A_hi[d]):
            return -1
    nf = 0
    s0 = rptr[nrows]
    for p in range(NP):
        if status[p] != 0:
            continue
        i = f_i[pf_start[p]]
        j = f_j[pf_start[p]]
        xl, xu, yl, yu = _pair_rect(lo, hi, n, i, j, sameclass[p])
        cnt = 0
        for f in range(pf_start[p], pf_start[p + 1]):
            nx = f_nx[f]; ny = f_ny[f]
            ub = (nx * xu if nx > 0 else nx * xl) + (ny * yu if ny > 0 else ny * yl)
            if ub >= f_h[f] - tol_feas:
                cnt += 1
        if cnt < 2:
            continue
        use_chain = cnt <= maxcnt
        nsurv = 0
        lastf = -1
        for k in range(N2):
            lu[k] = 1e300
            hu[k] = -1e300
        for f in range(pf_start[p], pf_start[p + 1]):
            nx = f_nx[f]; ny = f_ny[f]
            ub = (nx * xu if nx > 0 else nx * xl) + (ny * yu if ny > 0 else ny * yl)
            if ub < f_h[f] - tol_feas:
                continue
            q = s0
            rcol[q] = i; rval[q] = -nx; q += 1
            rcol[q] = n + i; rval[q] = -ny; q += 1
            rcol[q] = j; rval[q] = nx; q += 1
            rcol[q] = n + j; rval[q] = ny; q += 1
            rptr[nrows + 1] = q
            rlb[nrows] = f_h[f]
            rub[nrows] = 1e30
            for k in range(N2):
                lw[k] = lo[k]; hw[k] = hi[k]
            if _fbbt(lw, hw, rptr, rcol, rval, rlb, rub, nrows + 1, maxround):
                continue
            if use_chain:
                pxl, pxu, pyl, pyu = _pair_rect(lw, hw, n, i, j, sameclass[p])
                dead = False
                for d in range(ND):
                    mn, mx, ok = _rect_half_minmax(dc[d], ds[d], pxl, pxu, pyl, pyu, nx, ny, f_h[f] - tol_feas)
                    if not ok:
                        dead = True
                        break
                    if _bf_override(lw, hw, n, pi, pj, dc[d], ds[d], A_lo[d], A_hi[d], p, mn, mx, cmaxround, 1e-9,
                                    cP, cQ):
                        dead = True
                        break
                if dead:
                    continue
            nsurv += 1
            lastf = f
            for k in range(N2):
                if lw[k] < lu[k]:
                    lu[k] = lw[k]
                if hw[k] > hu[k]:
                    hu[k] = hw[k]
        if nsurv == 0:
            return -1
        if nsurv == 1:
            forced[nf] = lastf
            nf += 1
        for k in range(N2):
            if lu[k] > lo[k]:
                lo[k] = lu[k]
            if hu[k] < hi[k]:
                hi[k] = hu[k]
            if lo[k] > hi[k] + 1e-9:
                return -1
    return nf


class ProbeInc(Probe):
    """'pci': incremental chain-aware probing; chain only for pairs with <= maxcnt box-feasible faces."""
    rows_added = True

    def __init__(self, prof, maxround=6, chain_mode='faces', maxcnt=8):
        super().__init__(prof, maxround=maxround, chain=True, chain_mode=chain_mode)
        self.name = 'pci%d' % maxcnt
        self.maxcnt = maxcnt
        ND = len(self.dc)
        self.A_lo = np.zeros((ND, prof.P)); self.A_hi = np.zeros((ND, prof.P))
        self.pi = np.array([prof.f_i[prof.pf_start[p]] for p in range(prof.P)], dtype=np.int64)
        self.pj = np.array([prof.f_j[prof.pf_start[p]] for p in range(prof.P)], dtype=np.int64)

    def tighten(self, eng, lo, hi):
        t0 = time.process_time()
        p = eng.p
        lo_old = lo.copy(); hi_old = hi.copy()
        r = _probe_inc(lo, hi, eng.n, eng.status, eng.dface, p.pf_start, p.f_i, p.f_j, p.f_nx, p.f_ny, p.f_h,
                       eng.sameclass, eng.rptr, eng.rcol, eng.rval, eng.rlb, eng.rub, eng.nrows, self.maxround,
                       TOL_FEAS, self.lw, self.hw, self.lu, self.hu, self.forced, self.dc, self.ds, self.cmaxround,
                       self.cP, self.cQ, self.A_lo, self.A_hi, self.pi, self.pj, self.maxcnt)
        self.calls += 1
        if r < 0:
            self.closed += 1
            self.cpu += time.process_time() - t0
            return -1
        for k in range(r):
            f = int(self.forced[k])
            q = int(p.f_pair[f])
            if eng.status[q] == 0:
                eng.add_face_row(f)
                eng.status[q] = DECIDED
                self.nforced += 1
        ch = max(float(np.max(lo - lo_old)), float(np.max(hi_old - hi)))
        self.cpu += time.process_time() - t0
        return 1 if (r > 0 or ch > 1e-7) else 0


@njit(cache=True)
def _arc_one(lo, hi, n, p, i, j, st, df, pf_start, f_i, f_j, f_nx, f_ny, f_h, same, c, s, tol_feas):
    xl, xu, yl, yu = _pair_rect(lo, hi, n, i, j, same)
    m = 1e300
    M = -1e300
    anyf = False
    if st == 1 and df >= 0:
        mn, mx, ok = _rect_half_minmax(c, s, xl, xu, yl, yu, f_nx[df], f_ny[df], f_h[df] - tol_feas)
        if ok:
            m = mn; M = mx; anyf = True
    else:
        for f in range(pf_start[p], pf_start[p + 1]):
            mn, mx, ok = _rect_half_minmax(c, s, xl, xu, yl, yu, f_nx[f], f_ny[f], f_h[f] - tol_feas)
            if ok:
                anyf = True
                if mn < m:
                    m = mn
                if mx > M:
                    M = mx
    return m, M, anyf


@njit(cache=True)
def _bf_plain(lw, hw, n, pi, pj, c, s, mlo, mhi, maxround, margin, P, Q):
    return _bf_override(lw, hw, n, pi, pj, c, s, mlo, mhi, -1, 0.0, 0.0, maxround, margin, P, Q)


@njit(cache=True)
def _probe_semi(lo, hi, n, status, dface, pf_start, f_i, f_j, f_nx, f_ny, f_h, sameclass, rptr, rcol, rval, rlb, rub,
                nrows, maxround, tol_feas, lw, hw, lu, hu, forced, dc, ds, cmaxround, cP, cQ, A_lo, A_hi, pi, pj,
                maxcnt, T_lo, T_hi, chg, thr, cntout):
    """chain-aware probing; arcs recomputed (probed box) only for pairs touching a square whose box changed by
    more than thr in the probe's FBBT, and for the probed pair itself (with the probed face)."""
    NP = status.shape[0]
    ND = dc.shape[0]
    N2 = lo.shape[0]
    if maxcnt >= 2:
        for d in range(ND):
            if _arcs_dir(lo, hi, n, status, dface, pf_start, f_i, f_j, f_nx, f_ny, f_h, sameclass, dc[d], ds[d],
                         tol_feas, A_lo[d], A_hi[d]):
                return -1
    nf = 0
    s0 = rptr[nrows]
    for p in range(NP):
        if status[p] != 0:
            continue
        i = f_i[pf_start[p]]
        j = f_j[pf_start[p]]
        xl, xu, yl, yu = _pair_rect(lo, hi, n, i, j, sameclass[p])
        cnt = 0
        for f in range(pf_start[p], pf_start[p + 1]):
            nx = f_nx[f]; ny = f_ny[f]
            ub = (nx * xu if nx > 0 else nx * xl) + (ny * yu if ny > 0 else ny * yl)
            if ub >= f_h[f] - tol_feas:
                cnt += 1
        if cnt < 2:
            continue
        use_chain = cnt <= maxcnt
        nsurv = 0
        lastf = -1
        for k in range(N2):
            lu[k] = 1e300
            hu[k] = -1e300
        for f in range(pf_start[p], pf_start[p + 1]):
            nx = f_nx[f]; ny = f_ny[f]
            ub = (nx * xu if nx > 0 else nx * xl) + (ny * yu if ny > 0 else ny * yl)
            if ub < f_h[f] - tol_feas:
                continue
            q = s0
            rcol[q] = i; rval[q] = -nx; q += 1
            rcol[q] = n + i; rval[q] = -ny; q += 1
            rcol[q] = j; rval[q] = nx; q += 1
            rcol[q] = n + j; rval[q] = ny; q += 1
            rptr[nrows + 1] = q
            rlb[nrows] = f_h[f]
            rub[nrows] = 1e30
            for k in range(N2):
                lw[k] = lo[k]; hw[k] = hi[k]
            if _fbbt(lw, hw, rptr, rcol, rval, rlb, rub, nrows + 1, maxround):
                continue
            if use_chain:
                for a in range(n):
                    chg[a] = (lw[a] - lo[a] > thr) or (hi[a] - hw[a] > thr) or (lw[n + a] - lo[n + a] > thr) or (hi[n + a] - hw[n + a] > thr)
                chg[i] = True
                chg[j] = True
                dead = False
                for d in range(ND):
                    for q2 in range(NP):
                        T_lo[q2] = A_lo[d, q2]
                        T_hi[q2] = A_hi[d, q2]
                    for q2 in range(NP):
                        a = pi[q2]; b = pj[q2]
                        if not (chg[a] or chg[b]):
                            continue
                        if q2 == p:
                            mn, mx, ok = _arc_one(lw, hw, n, q2, a, b, 1, f, pf_start, f_i, f_j, f_nx, f_ny, f_h,
                                                  sameclass[q2], dc[d], ds[d], tol_feas)
                        else:
                            mn, mx, ok = _arc_one(lw, hw, n, q2, a, b, status[q2], dface[q2], pf_start, f_i, f_j,
                                                  f_nx, f_ny, f_h, sameclass[q2], dc[d], ds[d], tol_feas)
                        if not ok:
                            dead = True
                            break
                        T_lo[q2] = mn
                        T_hi[q2] = mx
                    if dead:
                        break
                    if _bf_plain(lw, hw, n, pi, pj, dc[d], ds[d], T_lo, T_hi, cmaxround, 1e-9, cP, cQ):
                        dead = True
                        break
                if dead:
                    continue
            nsurv += 1
            lastf = f
            for k in range(N2):
                if lw[k] < lu[k]:
                    lu[k] = lw[k]
                if hw[k] > hu[k]:
                    hu[k] = hw[k]
        if nsurv == 0:
            return -1
        cntout[p] = nsurv
        if nsurv == 1:
            forced[nf] = lastf
            nf += 1
        for k in range(N2):
            if lu[k] > lo[k]:
                lo[k] = lu[k]
            if hu[k] < hi[k]:
                hi[k] = hu[k]
            if lo[k] > hi[k] + 1e-9:
                return -1
    return nf


class ProbeSemi(ProbeInc):
    """'pcs': chain-aware probing with arcs recomputed for the pairs touching squares changed by the probe."""

    def __init__(self, prof, maxround=6, chain_mode='faces', maxcnt=8, thr=1e-6):
        super().__init__(prof, maxround=maxround, chain_mode=chain_mode, maxcnt=maxcnt)
        self.name = 'pcs%d' % maxcnt
        self.T_lo = np.zeros(prof.P); self.T_hi = np.zeros(prof.P)
        self.chg = np.zeros(prof.n, dtype=np.bool_)
        self.thr = thr
        self.gate = None
        self.gated = 0
        self.cntout = np.zeros(prof.P, dtype=np.int64)
        self.nsurv_branch = False

    def tighten(self, eng, lo, hi):
        t0 = time.process_time()
        p = eng.p
        lo_old = lo.copy(); hi_old = hi.copy()
        gate = getattr(self, 'gate', None)
        maxcnt = self.maxcnt
        if gate is not None and getattr(eng, 'chain_slack', 0.0) > gate:
            maxcnt = 0          # chain part off at this node: plain FBBT probing
            self.gated += 1
        r = _probe_semi(lo, hi, eng.n, eng.status, eng.dface, p.pf_start, p.f_i, p.f_j, p.f_nx, p.f_ny, p.f_h,
                        eng.sameclass, eng.rptr, eng.rcol, eng.rval, eng.rlb, eng.rub, eng.nrows, self.maxround,
                        TOL_FEAS, self.lw, self.hw, self.lu, self.hu, self.forced, self.dc, self.ds, self.cmaxround,
                        self.cP, self.cQ, self.A_lo, self.A_hi, self.pi, self.pj, maxcnt, self.T_lo, self.T_hi,
                        self.chg, self.thr, self.cntout)
        self.calls += 1
        if r < 0:
            self.closed += 1
            self.cpu += time.process_time() - t0
            return -1
        for k in range(r):
            f = int(self.forced[k])
            q = int(p.f_pair[f])
            if eng.status[q] == 0:
                eng.add_face_row(f)
                eng.status[q] = DECIDED
                self.nforced += 1
        if self.nsurv_branch:
            m = (eng.status == 0) & (self.cntout > 0) & (eng.cnt >= 2)
            eng.cnt[m] = np.minimum(eng.cnt[m], self.cntout[m])
        self.cntout[:] = 0
        ch = max(float(np.max(lo - lo_old)), float(np.max(hi_old - hi)))
        self.cpu += time.process_time() - t0
        return 1 if (r > 0 or ch > 1e-7) else 0
