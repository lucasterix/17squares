"""
(g+) stable-pile support FORCING (tightener for Engine6T).

For every square i collect the possible contacts (walls, virtual S2/S3 rows for K* squares, touching squares) with
their possible contact normals (box relaxation, as in SupportClosure).  If e = (1,1) is not in the cone of all of
them -> node closed.  If some contact c is ESSENTIAL (e is in the cone of all normals, but not in the cone of the
normals of the other contacts), c is active at every Phi-minimal packing of the node region, and it is forced:
  wall contact      -> row x_i <= r_i  (left), y_i <= r_i (floor), x_i >= L-r_i (right), y_i >= L-r_i (ceiling)
                       and the box is pinned;
  pair contact i~j  -> the squares touch: Delta in K (all octagon rows n_k.Delta <= h_k not implied by the box);
  virtual row       -> the symmetry row holds with equality (row added).
Soundness: tex/g6_node_bounds.tex, Proposition (support) and Corollary (forcing).
"""
import math, time
import numpy as np
from numba import njit
from engine6 import _pair_rect, TOL_CONTACT, TOL_FEAS, BIG, Engine

MAXC = 4096


@njit(cache=True)
def _norm_rel(ang):
    a = ang - 45.0
    while a <= -180.0:
        a += 360.0
    while a > 180.0:
        a -= 360.0
    return a


@njit(cache=True)
def _supported(cid, ang, K, skip):
    """e in cone of the normals with contact id != skip ?  ang are relative angles (-180,180]."""
    amaxneg = -1e300
    aminpos = 1e300
    for k in range(K):
        if cid[k] == skip:
            continue
        a = ang[k]
        if abs(a) <= 1e-7:
            return True
        if a < 0.0:
            if a > amaxneg:
                amaxneg = a
        else:
            if a < aminpos:
                aminpos = a
    return aminpos - amaxneg < 180.0 + 1e-7


@njit(cache=True)
def _support_force(lo, hi, n, L, r, status, pf_start, f_i, f_j, f_nx, f_ny, f_h, sameclass, kstar, s2x, s2y, s3,
                   tol, cforced, out_kind, out_idx, cid, ang):
    """returns (closed_square or -1, number of forced contacts written to out_kind/out_idx).
    kinds: 0 left, 1 floor, 2 right, 3 ceiling, 4 S2x, 5 S2y, 6 S3, 7 pair (out_idx = pair id)."""
    NP = status.shape[0]
    nout = 0
    for i in range(n):
        K = 0
        ri = r[i]
        if lo[i] <= ri + tol:
            cid[K] = 0; ang[K] = _norm_rel(0.0); K += 1
        if lo[n + i] <= ri + tol:
            cid[K] = 1; ang[K] = _norm_rel(90.0); K += 1
        if hi[i] >= L - ri - tol:
            cid[K] = 2; ang[K] = _norm_rel(180.0); K += 1
        if hi[n + i] >= L - ri - tol:
            cid[K] = 3; ang[K] = _norm_rel(-90.0); K += 1
        if kstar[i]:
            if s2x:
                cid[K] = 4; ang[K] = _norm_rel(180.0); K += 1
            if s2y:
                cid[K] = 5; ang[K] = _norm_rel(-90.0); K += 1
            if s3:
                cid[K] = 6; ang[K] = _norm_rel(135.0); K += 1
        for p in range(NP):
            a = f_i[pf_start[p]]
            b = f_j[pf_start[p]]
            if a != i and b != i:
                continue
            xl, xu, yl, yu = _pair_rect(lo, hi, n, a, b, sameclass[p])
            sep = False
            for f in range(pf_start[p], pf_start[p + 1]):
                nx = f_nx[f]
                ny = f_ny[f]
                lb = (nx * xl if nx > 0 else nx * xu) + (ny * yl if ny > 0 else ny * yu)
                if lb > f_h[f] + tol:
                    sep = True
                    break
            if sep:
                continue
            for f in range(pf_start[p], pf_start[p + 1]):
                nx = f_nx[f]
                ny = f_ny[f]
                ub = (nx * xu if nx > 0 else nx * xl) + (ny * yu if ny > 0 else ny * yl)
                if ub < f_h[f] - tol:
                    continue
                if a == i:
                    t = math.degrees(math.atan2(-ny, -nx))
                else:
                    t = math.degrees(math.atan2(ny, nx))
                if K < cid.shape[0]:
                    cid[K] = 7 + p; ang[K] = _norm_rel(t); K += 1
        if not _supported(cid, ang, K, -1):
            return i, nout
        # essential contacts
        last = -1
        for k in range(K):
            c = cid[k]
            if c == last:
                continue
            # skip duplicates (pair entries are contiguous)
            dup = False
            for k2 in range(k):
                if cid[k2] == c:
                    dup = True
                    break
            if dup:
                continue
            last = c
            if not _supported(cid, ang, K, c):
                # essential: record unless already enforced
                if c >= 7:
                    p = c - 7
                    if cforced[p]:
                        continue
                    out_kind[nout] = 7; out_idx[nout] = p
                else:
                    if c == 0 and hi[i] <= ri + 1e-12:
                        continue
                    if c == 1 and hi[n + i] <= ri + 1e-12:
                        continue
                    if c == 2 and lo[i] >= L - ri - 1e-12:
                        continue
                    if c == 3 and lo[n + i] >= L - ri - 1e-12:
                        continue
                    if c >= 4 and cforced[NP + c - 4]:
                        continue
                    out_kind[nout] = c; out_idx[nout] = i
                nout += 1
                if nout >= out_kind.shape[0]:
                    return -1, nout
    return -1, nout


class SupportForce:
    name = 'g+'
    rows_added = True

    def __init__(self, prof, eng):
        n = prof.n
        self.n = n
        self.L = prof.L
        self.r = prof.r.copy()
        self.kstar = np.zeros(n, dtype=np.bool_)
        self.sym = eng.sym
        K = prof.classes[prof.kstar]
        self.K = np.array(K, dtype=np.int64)
        self.m = len(K)
        self.has_s3 = bool(eng.sym and prof.refl_sym and abs(abs(prof.class_angles[prof.kstar]) % 45.0) < 1e-9)
        if eng.sym:
            self.kstar[self.K] = True
        self.out_kind = np.zeros(64, dtype=np.int64)
        self.out_idx = np.zeros(64, dtype=np.int64)
        self.cid = np.zeros(MAXC, dtype=np.int64)
        self.ang = np.zeros(MAXC)
        self.cpu = 0.0
        self.calls = 0
        self.closed = 0
        self.forced = np.zeros(8, dtype=np.int64)
        eng.xstate_size = max(getattr(eng, 'xstate_size', 0), prof.P + 3)

    def tighten(self, eng, lo, hi):
        t0 = time.process_time()
        n = self.n
        s2x = s2y = s3 = 0
        if self.sym:
            K = self.K
            half = self.m * self.L / 2.0
            s2x = 1 if hi[K].sum() >= half - TOL_CONTACT else 0
            s2y = 1 if hi[n + K].sum() >= half - TOL_CONTACT else 0
            if self.has_s3:
                s3 = 1 if (hi[K].sum() - lo[n + K].sum()) >= -TOL_CONTACT else 0
        p = eng.p
        cf = eng.xstate
        i, nout = _support_force(lo, hi, n, self.L, self.r, eng.status, p.pf_start, p.f_i, p.f_j, p.f_nx, p.f_ny,
                                 p.f_h, eng.sameclass, self.kstar, s2x, s2y, s3, TOL_CONTACT, cf, self.out_kind,
                                 self.out_idx, self.cid, self.ang)
        self.calls += 1
        if i >= 0:
            self.closed += 1
            self.cpu += time.process_time() - t0
            return -1
        changed = 0
        P = p.P
        L = self.L
        for k in range(nout):
            kind = int(self.out_kind[k]); idx = int(self.out_idx[k])
            self.forced[kind] += 1
            if kind == 0:
                ri = self.r[idx]
                eng._add_row([idx], [1.0], -BIG, ri); hi[idx] = min(hi[idx], ri); changed = 1
            elif kind == 1:
                ri = self.r[idx]
                eng._add_row([n + idx], [1.0], -BIG, ri); hi[n + idx] = min(hi[n + idx], ri); changed = 1
            elif kind == 2:
                ri = self.r[idx]
                eng._add_row([idx], [1.0], L - ri, BIG); lo[idx] = max(lo[idx], L - ri); changed = 1
            elif kind == 3:
                ri = self.r[idx]
                eng._add_row([n + idx], [1.0], L - ri, BIG); lo[n + idx] = max(lo[n + idx], L - ri); changed = 1
            elif kind in (4, 5, 6):
                if cf[P + kind - 4]:
                    continue
                Kl = list(self.K)
                m = self.m
                if kind == 4:
                    eng._add_row(Kl, [1.0] * m, m * L / 2.0, BIG)
                elif kind == 5:
                    eng._add_row([n + q for q in Kl], [1.0] * m, m * L / 2.0, BIG)
                else:
                    eng._add_row(Kl + [n + q for q in Kl], [1.0] * m + [-1.0] * m, 0.0, BIG)
                cf[P + kind - 4] = 1
                changed = 1
            else:
                pp = idx
                if cf[pp]:
                    continue
                s_, e_ = p.pf_start[pp], p.pf_start[pp + 1]
                a, b = int(p.f_i[s_]), int(p.f_j[s_])
                xl, xu, yl, yu = _pair_rect(lo, hi, n, a, b, bool(eng.sameclass[pp]))
                for f in range(s_, e_):
                    nx, ny, hh = p.f_nx[f], p.f_ny[f], p.f_h[f]
                    ub = (nx * xu if nx > 0 else nx * xl) + (ny * yu if ny > 0 else ny * yl)
                    if ub <= hh + 1e-9:
                        continue       # row n.Delta <= h implied by the box
                    cols, vals = [], []
                    for c_, v_ in ((a, -nx), (n + a, -ny), (b, nx), (n + b, ny)):
                        if v_ != 0.0:
                            cols.append(c_); vals.append(v_)
                    eng._add_row(cols, vals, -BIG, hh)
                cf[pp] = 1
                changed = 1
        self.cpu += time.process_time() - t0
        return changed
