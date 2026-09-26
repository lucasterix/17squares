"""
G6 node bounds for the S2 fixed-angle cell tree (FLOAT engine; soundness lemmas in tex/g6_node_bounds.tex).

Base: S2.1 engine (base/engine.py, byte-identical copy, sha256 762ad329...).  New node tests:

(f) ChainClosure  -- disjunctive layered-chain test ("chain bound over the PACKINGS of the node").
    For a direction u = (cos psi, sin psi) put v_i = u.c_i.  Box: v_i in [P_i, Q_i].  For every pair p = (i<j)
    (Delta = c_j - c_i) compute [m_p, M_p] containing u.Delta for EVERY configuration of the node region in which
    squares i, j are disjoint:  decided pair -> the decided face's half-plane cut with the box-range rectangle of
    Delta; otherwise -> the union over the box-feasible faces (disjointness = some face holds, octagon lemma).
    Then v_j - v_i in [m_p, M_p] are difference constraints; Bellman-Ford propagation of [P_i, Q_i]; the node is
    closed iff some P_i > Q_i + MARGIN (equivalently: the longest chain  p_i + p'_i > L(c+s), B1's form).
    NOTE (lemma 1 of the tex): the literal test "lower bound of chain_psi(P) over all P with centres in the node
    box > L" can never fire, because every such P lies in [0,L]^2 and B1 gives chain_psi(P) <= L(c+s).  The test
    must use disjointness; the disjunctive arcs do exactly that.
(g) SupportClosure -- stable-pile normalisation.  Every node region contains a Phi-minimal packing
    (Phi = sum x_i + y_i over packings with the given angles, side and symmetry rows S2/S3) if it contains any
    packing of the tree's canonical class; at such a packing every square i has e=(1,1) in the cone of its active
    contact normals (walls, touching squares, active S2/S3 rows as virtual normals for K* squares).  Box relaxation:
    collect the normals of every POSSIBLE contact of square i; closed iff e is not in their cone for some i.
(h) ChargeClosure  -- frozen Kleddamag v1.1.0 weights (MIT, Copyright (c) 2026 Kleddamag and contributors), exact
    cell minima from S8's engine (copied by S2.3; tables k x k); closed iff sum_i min_cells(box_i) > M.

All tests are pure closures (no state change) unless 'tighten' options are used (then the tree changes).
"""
import os, sys, math, time
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(os.path.dirname(HERE), 'base')
sys.path.insert(0, BASE)
for _k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMBA_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'):
    os.environ[_k] = '1'
import numpy as np
from numba import njit
import engine as E0
from engine import (Profile, Engine, OUT_NAMES, OUT_BRANCH, OUT_CLOSED_FBBT, OUT_CLOSED_PROP, OUT_CLOSED_LP,
                    OUT_NOCHILD, OUT_PACKING, OUT_CLOSED_VARIANT, UNDEC, DECIDED, IMPLIED, TOL_FEAS, TOL_IMPL,
                    TOL_PACK, BIG, fold90, _depth_at_point, _depths_at_point, _classify)

MARGIN = 1e-9       # closure margin (float engine convention)
TOL_CONTACT = 1e-7  # contact possible if within this of the contact value (conservative, = TOL_FEAS)


# ----------------------------------------------------------------------------------------------------------
# (f) disjunctive chain kernel
# ----------------------------------------------------------------------------------------------------------
@njit(cache=True)
def _rect_half_minmax(c, s, xl, xu, yl, yu, nx, ny, h):
    """min and max of c*X + s*Y over the rectangle [xl,xu]x[yl,yu] cut by the half-plane nx X + ny Y >= h.
    returns (mn, mx, ok) with ok=False if the cut is empty."""
    mn = 1e300
    mx = -1e300
    ok = False
    # corners
    for a in range(4):
        X = xl if (a & 1) == 0 else xu
        Y = yl if (a & 2) == 0 else yu
        if nx * X + ny * Y >= h:
            v = c * X + s * Y
            if v < mn:
                mn = v
            if v > mx:
                mx = v
            ok = True
    # line / edge intersections
    if ny != 0.0:
        for X in (xl, xu):
            Y = (h - nx * X) / ny
            if Y >= yl and Y <= yu:
                v = c * X + s * Y
                if v < mn:
                    mn = v
                if v > mx:
                    mx = v
                ok = True
    if nx != 0.0:
        for Y in (yl, yu):
            X = (h - ny * Y) / nx
            if X >= xl and X <= xu:
                v = c * X + s * Y
                if v < mn:
                    mn = v
                if v > mx:
                    mx = v
                ok = True
    return mn, mx, ok


@njit(cache=True)
def _pair_rect(lo, hi, n, i, j, same):
    xl = lo[j] - hi[i]
    xu = hi[j] - lo[i]
    yl = lo[n + j] - hi[n + i]
    yu = hi[n + j] - lo[n + i]
    if same and xl < 0.0:
        xl = 0.0
    return xl, xu, yl, yu


@njit(cache=True)
def _chain_dir(lo, hi, n, status, dface, pf_start, f_i, f_j, f_nx, f_ny, f_h, sameclass, c, s,
               tol_feas, margin, maxround, P, Q, mlo, mhi):
    """one direction.  returns 1 if closed (infeasible), 0 otherwise.  P,Q (len n) hold the final intervals."""
    NP = status.shape[0]
    for i in range(n):
        a1 = c * lo[i]
        a2 = c * hi[i]
        b1 = s * lo[n + i]
        b2 = s * hi[n + i]
        P[i] = min(a1, a2) + min(b1, b2)
        Q[i] = max(a1, a2) + max(b1, b2)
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
                m = mn
                M = mx
                anyf = True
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
            return 1          # no face feasible on the box: dead pair (normally caught by _classify)
        mlo[p] = m
        mhi[p] = M
    for rnd in range(maxround):
        changed = False
        for p in range(NP):
            i = f_i[pf_start[p]]
            j = f_j[pf_start[p]]
            m = mlo[p]
            M = mhi[p]
            v = P[i] + m
            if v > P[j] + 1e-12:
                P[j] = v
                changed = True
            v = Q[j] - m
            if v < Q[i] - 1e-12:
                Q[i] = v
                changed = True
            v = P[j] - M
            if v > P[i] + 1e-12:
                P[i] = v
                changed = True
            v = Q[i] + M
            if v < Q[j] - 1e-12:
                Q[j] = v
                changed = True
        for i in range(n):
            if P[i] > Q[i] + margin:
                return 1
        if not changed:
            break
    return 0


@njit(cache=True)
def _chain_all(lo, hi, n, status, dface, pf_start, f_i, f_j, f_nx, f_ny, f_h, sameclass, dc, ds,
               tol_feas, margin, maxround, P, Q, mlo, mhi):
    """returns index of the first closing direction, or -1."""
    for d in range(dc.shape[0]):
        if _chain_dir(lo, hi, n, status, dface, pf_start, f_i, f_j, f_nx, f_ny, f_h, sameclass, dc[d], ds[d],
                      tol_feas, margin, maxround, P, Q, mlo, mhi):
            return d
    return -1


def chain_directions(prof, mode='faces+diag'):
    """direction set Psi in [0,180) degrees: face normals of all classes (a, a+90 mod 180), plus 0, 90 (always
    included via class 0 if present), plus 45 and 135 if mode contains 'diag'."""
    ds = set()
    for a in prof.class_angles:
        for t in (a, a + 90.0):
            ds.add(round(t % 180.0, 9))
    ds.add(0.0); ds.add(90.0)
    if 'diag' in mode:
        ds.add(45.0); ds.add(135.0)
    if 'grid' in mode:
        for k in range(0, 180, 15):
            ds.add(float(k))
    return sorted(ds)


class ChainClosure:
    name = 'f'

    def __init__(self, prof, mode='faces+diag', maxround=None):
        self.dirs_deg = chain_directions(prof, mode)
        r = np.radians(np.array(self.dirs_deg))
        self.dc = np.cos(r)
        self.ds = np.sin(r)
        self.dc[np.abs(self.dc) < 1e-15] = 0.0
        self.ds[np.abs(self.ds) < 1e-15] = 0.0
        n = prof.n
        self.P = np.zeros(n); self.Q = np.zeros(n)
        self.mlo = np.zeros(prof.P); self.mhi = np.zeros(prof.P)
        self.maxround = maxround if maxround is not None else 2 * n + 2
        self.hist = np.zeros(len(self.dirs_deg), dtype=np.int64)
        self.cpu = 0.0
        self.calls = 0

    def test(self, eng, lo, hi):
        p = eng.p
        t0 = time.process_time()
        d = _chain_all(lo, hi, eng.n, eng.status, eng.dface, p.pf_start, p.f_i, p.f_j, p.f_nx, p.f_ny, p.f_h,
                       eng.sameclass, self.dc, self.ds, TOL_FEAS, MARGIN, self.maxround, self.P, self.Q,
                       self.mlo, self.mhi)
        self.cpu += time.process_time() - t0
        self.calls += 1
        if d >= 0:
            self.hist[d] += 1
            return True
        return False

    close = test


# ----------------------------------------------------------------------------------------------------------
# (g) support kernel
# ----------------------------------------------------------------------------------------------------------
@njit(cache=True)
def _add_ang(ang, st):
    # st = [amax_neg, amin_pos, zero_flag]; ang in degrees relative to 45 deg, normalised to (-180, 180]
    while ang <= -180.0:
        ang += 360.0
    while ang > 180.0:
        ang -= 360.0
    if abs(ang) <= 1e-7:
        st[2] = 1.0
    elif ang < 0.0:
        if ang > st[0]:
            st[0] = ang
    else:
        if ang < st[1]:
            st[1] = ang


@njit(cache=True)
def _support_test(lo, hi, n, L, r, status, pf_start, f_i, f_j, f_nx, f_ny, f_h, sameclass, kstar, s2x, s2y, s3,
                  tol, st):
    """returns the index of a square that has NO possible support (closed), or -1.
    s2x/s2y/s3: 1 if the corresponding symmetry row can be active on the box (virtual normals for K*)."""
    NP = status.shape[0]
    for i in range(n):
        st[0] = -1e300
        st[1] = 1e300
        st[2] = 0.0
        ri = r[i]
        if lo[i] <= ri + tol:
            _add_ang(0.0 - 45.0, st)          # left wall, normal (1,0)
        if lo[n + i] <= ri + tol:
            _add_ang(90.0 - 45.0, st)         # floor, normal (0,1)
        if hi[i] >= L - ri - tol:
            _add_ang(180.0 - 45.0, st)        # right wall, normal (-1,0)
        if hi[n + i] >= L - ri - tol:
            _add_ang(-90.0 - 45.0, st)        # ceiling, normal (0,-1)
        if kstar[i]:
            if s2x:
                _add_ang(180.0 - 45.0, st)    # S2 x-row: normal (-1,0)
            if s2y:
                _add_ang(-90.0 - 45.0, st)    # S2 y-row: normal (0,-1)
            if s3:
                _add_ang(135.0 - 45.0, st)    # S3 row: normal (-1,1)
        if st[2] > 0.5 or (st[1] - st[0] < 180.0 + 1e-7):
            continue
        for p in range(NP):
            a = f_i[pf_start[p]]
            b = f_j[pf_start[p]]
            if a != i and b != i:
                continue
            xl, xu, yl, yu = _pair_rect(lo, hi, n, a, b, sameclass[p])
            # contact impossible if some face is strictly satisfied on the whole box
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
                    ang = math.degrees(math.atan2(-ny, -nx))
                else:
                    ang = math.degrees(math.atan2(ny, nx))
                _add_ang(ang - 45.0, st)
            if st[2] > 0.5 or (st[1] - st[0] < 180.0 + 1e-7):
                break
        if st[2] > 0.5 or (st[1] - st[0] < 180.0 + 1e-7):
            continue
        return i
    return -1


class SupportClosure:
    name = 'g'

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
        self.st = np.zeros(3)
        self.cpu = 0.0
        self.calls = 0
        self.fires_sq = np.zeros(n, dtype=np.int64)

    def test(self, eng, lo, hi):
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
        i = _support_test(lo, hi, n, self.L, self.r, eng.status, p.pf_start, p.f_i, p.f_j, p.f_nx, p.f_ny, p.f_h,
                          eng.sameclass, self.kstar, s2x, s2y, s3, TOL_CONTACT, self.st)
        self.cpu += time.process_time() - t0
        self.calls += 1
        if i >= 0:
            self.fires_sq[i] += 1
            return True
        return False

    close = test


# ----------------------------------------------------------------------------------------------------------
# engine with decided-face tracking, recorder and optional tightening
# ----------------------------------------------------------------------------------------------------------
class Engine6(Engine):
    def __init__(self, prof, **kw):
        super().__init__(prof, **kw)
        self.dface = np.full(prof.P, -1, dtype=np.int64)
        self.recorder = None     # object with .record(node_id, eng, lo, hi) (never closes)

    def add_face_row(self, f):
        self.dface[self.p.f_pair[f]] = f
        Engine.add_face_row(self, f)

    def reset(self):
        Engine.reset(self)
        self.dface[:] = -1

    def eval_node(self, lo, hi, first=False):
        """identical to the S2.1 Engine.eval_node, plus the recorder hook (after the closers, before the LP)."""
        p = self.p
        self.stats['nodes'] += 1
        added = first
        for rnd in range(200):
            if self.fbbt(lo, hi):
                return OUT_CLOSED_FBBT, [], lo, hi
            if self.box == 'lp':
                if not self.lp_feasible():
                    return OUT_CLOSED_LP, [], lo, hi
                if self.lp_box(lo, hi):
                    return OUT_CLOSED_LP, [], lo, hi
            ndead, nforced = _classify(lo, hi, self.n, self.status, p.pf_start, p.f_i, p.f_j,
                                       p.f_nx, p.f_ny, p.f_h, self.sameclass, self.cnt,
                                       self.lastf, self.depthc, TOL_FEAS, TOL_IMPL)
            if ndead:
                return OUT_CLOSED_PROP, [], lo, hi
            if nforced == 0:
                break
            idx = np.nonzero(self.cnt == 1)[0]
            for q in idx:
                self.add_face_row(int(self.lastf[q]))
                self.status[q] = DECIDED
            added = True
        for cl in self.closers:
            if cl.close(self, lo, hi):
                return OUT_CLOSED_VARIANT, [], lo, hi
        if self.recorder is not None:
            self.recorder.record(self.stats['nodes'] - 1, self, lo, hi)
        if self.branch == 'failfirst_viol':
            self.h.clearSolver()
        if added or self.box != 'lp' or self.branch == 'failfirst_viol':
            if not self.lp_feasible():
                return OUT_CLOSED_LP, [], lo, hi
        cand = np.nonzero(self.status == UNDEC)[0]
        xv = self.lp_point()
        if len(cand) == 0:
            self.last_packing = xv.copy()
            return OUT_PACKING, [], lo, hi
        worst = _depth_at_point(xv, self.n, self.status, p.pf_start, p.f_i, p.f_j,
                                p.f_nx, p.f_ny, p.f_h)
        if worst <= TOL_PACK:
            self.last_packing = xv.copy()
            return OUT_PACKING, [], lo, hi
        if self.branch == 'failfirst_viol':
            dep = self.depthp
            _depths_at_point(xv, self.n, self.status, p.pf_start, p.f_i, p.f_j, p.f_nx, p.f_ny, p.f_h, dep)
            viol = cand[dep[cand] > TOL_PACK]
            c = self.cnt[viol]
            sel = viol[c == c.min()]
            q = int(sel[np.argmax(dep[sel])])
        else:
            q = self.choose_pair(cand)
        kids = []
        nr = self.nrows
        n = self.n
        for f in range(p.pf_start[q], p.pf_start[q + 1]):
            i, j = p.f_i[f], p.f_j[f]
            nx, ny, hh = p.f_nx[f], p.f_ny[f], p.f_h[f]
            dxu = hi[j] - lo[i]; dxl = lo[j] - hi[i]
            if self.sameclass[q] and dxl < 0:
                dxl = 0.0
            dyu = hi[n + j] - lo[n + i]; dyl = lo[n + j] - hi[n + i]
            ub = (nx * dxu if nx > 0 else nx * dxl) + (ny * dyu if ny > 0 else ny * dyl)
            if ub < hh - TOL_FEAS:
                continue
            # child row added WITHOUT touching dface bookkeeping of the parent (restored by truncate)
            Engine.add_face_row(self, f)
            l2 = lo.copy(); h2 = hi.copy()
            ok = (self.fbbt(l2, h2) == 0) and self.lp_feasible()
            self.truncate_rows(nr)
            if ok:
                kids.append(f)
        self.branch_pair = q
        if not kids:
            return OUT_NOCHILD, [], lo, hi
        return OUT_BRANCH, kids, lo, hi


class Recorder:
    """evaluates every test at every node that reaches the closure point; stores a bitmask per node id."""

    def __init__(self, tests, cap=4_000_000):
        self.tests = tests
        self.mask = np.zeros(cap, dtype=np.int16)
        self.evals = 0

    def record(self, nid, eng, lo, hi):
        b = 0
        for k, t in enumerate(self.tests):
            if t.test(eng, lo, hi):
                b |= (1 << k)
        self.mask[nid] = b
        self.evals += 1


def pruned_size(parents, fire):
    """size of the tree when every node v with fire[v] is closed (kept as a leaf, its subtree removed).
    parents in DFS order (parent id < child id).  returns (size, alive mask)."""
    N = len(parents)
    alive = np.zeros(N, dtype=np.bool_)
    alive[0] = True
    par = np.asarray(parents)
    fire = np.asarray(fire, dtype=np.bool_)
    for v in range(1, N):
        pv = par[v]
        alive[v] = alive[pv] and not fire[pv]
    return int(alive.sum()), alive


# ----------------------------------------------------------------------------------------------------------
# (f+) chain tightening: the propagated intervals v_i in [P_i, Q_i] (valid for every PACKING of the node region)
# are pushed back into the x/y box.  The box then bounds the packings of the region (not the LP relaxation), which
# is all that FBBT, _classify and the closures need.
# ----------------------------------------------------------------------------------------------------------
@njit(cache=True)
def _tighten_from_dir(lo, hi, n, c, s, P, Q, slack):
    """x/y box update from c x_i + s y_i in [P_i, Q_i].  returns (changed_amount, infeasible)."""
    ch = 0.0
    for i in range(n):
        for which in range(2):
            if which == 0:
                a = c; zi = i; b = s; wi = n + i
            else:
                a = s; zi = n + i; b = c; wi = i
            if abs(a) < 1e-12:
                continue
            rmin = min(b * lo[wi], b * hi[wi])
            rmax = max(b * lo[wi], b * hi[wi])
            # a z >= P - rmax  and  a z <= Q - rmin
            if a > 0:
                nlo = (P[i] - rmax) / a - slack
                nhi = (Q[i] - rmin) / a + slack
            else:
                nlo = (Q[i] - rmin) / a - slack
                nhi = (P[i] - rmax) / a + slack
            if nlo > lo[zi]:
                ch = max(ch, nlo - lo[zi])
                lo[zi] = nlo
            if nhi < hi[zi]:
                ch = max(ch, hi[zi] - nhi)
                hi[zi] = nhi
            if lo[zi] > hi[zi] + 1e-9:
                return ch, True
    return ch, False


@njit(cache=True)
def _chain_tighten_all(lo, hi, n, status, dface, pf_start, f_i, f_j, f_nx, f_ny, f_h, sameclass, dc, ds,
                       tol_feas, margin, maxround, P, Q, mlo, mhi, slack, minslack):
    """all directions: propagate, close if infeasible (returns -2-d), else tighten the box.
    returns max box change (>=0) or a negative code (closed).  minslack[0] = min over directions and squares of
    Q_i - P_i (how close the chain is to closing)."""
    tot = 0.0
    minslack[0] = 1e300
    for d in range(dc.shape[0]):
        if _chain_dir(lo, hi, n, status, dface, pf_start, f_i, f_j, f_nx, f_ny, f_h, sameclass, dc[d], ds[d],
                      tol_feas, margin, maxround, P, Q, mlo, mhi):
            return -2.0 - d
        for i in range(n):
            if Q[i] - P[i] < minslack[0]:
                minslack[0] = Q[i] - P[i]
        ch, bad = _tighten_from_dir(lo, hi, n, dc[d], ds[d], P, Q, slack)
        if bad:
            return -2.0 - d
        if ch > tot:
            tot = ch
    return tot


class ChainTighten(ChainClosure):
    """(f+): same test, plus box tightening.  tighten() returns -1 (closed), 0 (no change), 1 (box changed)."""
    name = 'f+'

    def __init__(self, prof, mode='faces+diag', maxround=None, thresh=1e-7, slack=1e-10):
        super().__init__(prof, mode, maxround)
        self.thresh = thresh
        self.slack = slack
        self.closed = 0
        self.minslack = np.zeros(1)

    def tighten(self, eng, lo, hi):
        p = eng.p
        t0 = time.process_time()
        r = _chain_tighten_all(lo, hi, eng.n, eng.status, eng.dface, p.pf_start, p.f_i, p.f_j, p.f_nx, p.f_ny,
                               p.f_h, eng.sameclass, self.dc, self.ds, TOL_FEAS, MARGIN, self.maxround, self.P,
                               self.Q, self.mlo, self.mhi, self.slack, self.minslack)
        eng.chain_slack = float(self.minslack[0])
        self.cpu += time.process_time() - t0
        self.calls += 1
        if r < -1.5:
            self.hist[int(-r - 2)] += 1
            self.closed += 1
            return -1
        return 1 if r > self.thresh else 0


class Engine6T(Engine6):
    """Engine6 + tightening loop: after propagation reaches a fixed point, every tightener runs; if the box
    changed, FBBT/_classify/forcing run again (at most max_tight rounds per node)."""

    def __init__(self, prof, tighteners=(), max_tight=8, lpbox=False, **kw):
        super().__init__(prof, **kw)
        self.tighteners = list(tighteners)
        self.max_tight = max_tight
        self.lpbox = lpbox           # use the (tightened) node box as LP column bounds
        self._cidx = np.arange(self.nv, dtype=np.int32)
        self.hull_rounds = 0
        self.hull_rows = 0
        self.hull_closed = 0
        P_ = prof.P
        self._hbuf = (np.zeros(P_, dtype=np.int64), np.zeros(P_), np.zeros(P_), np.zeros(P_),
                      np.zeros(256), np.zeros(256), np.zeros(260), np.zeros(260))

    def eval_node(self, lo, hi, first=False):
        p = self.p
        self.stats['nodes'] += 1
        added = first
        ntight = 0
        for rnd in range(400):
            if self.fbbt(lo, hi):
                return OUT_CLOSED_FBBT, [], lo, hi
            ndead, nforced = _classify(lo, hi, self.n, self.status, p.pf_start, p.f_i, p.f_j,
                                       p.f_nx, p.f_ny, p.f_h, self.sameclass, self.cnt,
                                       self.lastf, self.depthc, TOL_FEAS, TOL_IMPL)
            if ndead:
                return OUT_CLOSED_PROP, [], lo, hi
            if nforced:
                idx = np.nonzero(self.cnt == 1)[0]
                for q in idx:
                    self.add_face_row(int(self.lastf[q]))
                    self.status[q] = DECIDED
                added = True
                continue
            if ntight >= self.max_tight or not self.tighteners:
                break
            ntight += 1
            changed = False
            for t in self.tighteners:
                r = t.tighten(self, lo, hi)
                if r < 0:
                    return OUT_CLOSED_VARIANT, [], lo, hi
                if r > 0:
                    changed = True
                    if getattr(t, 'rows_added', False):
                        added = True
            if not changed:
                break
        for cl in self.closers:
            if cl.close(self, lo, hi):
                return OUT_CLOSED_VARIANT, [], lo, hi
        if self.recorder is not None:
            self.recorder.record(self.stats['nodes'] - 1, self, lo, hi)
        if self.lpbox:
            lc = np.maximum(lo, self.lo0); hc = np.minimum(hi, self.hi0)
            if np.any(lc > hc + 1e-9):
                return OUT_CLOSED_VARIANT, [], lo, hi
            hc = np.maximum(hc, lc)
            self.h.changeColsBounds(self.nv, self._cidx, lc, hc)
        if self.branch == 'failfirst_viol':
            self.h.clearSolver()
        if not self.lp_feasible():
            return OUT_CLOSED_LP, [], lo, hi
        if self.hull_rounds:
            from hull6 import _hull_cuts
            hb = self._hbuf
            for rr in range(self.hull_rounds):
                xv0 = self.lp_point()
                nc = _hull_cuts(lo, hi, xv0, self.n, self.status, p.pf_start, p.f_i, p.f_j, p.f_nx, p.f_ny, p.f_h,
                                self.sameclass, TOL_FEAS, 1e-6, hb[0], hb[1], hb[2], hb[3], hb[4], hb[5], hb[6], hb[7])
                if nc < 0:
                    self.hull_closed += 1
                    return OUT_CLOSED_VARIANT, [], lo, hi
                if nc == 0:
                    break
                n_ = self.n
                for c_ in range(nc):
                    q = int(hb[0][c_]); ax = float(hb[1][c_]); ay = float(hb[2][c_]); bb = float(hb[3][c_])
                    i_ = int(p.f_i[p.pf_start[q]]); j_ = int(p.f_j[p.pf_start[q]])
                    cols, vals = [], []
                    for c2, v2 in ((i_, -ax), (n_ + i_, -ay), (j_, ax), (n_ + j_, ay)):
                        if v2 != 0.0:
                            cols.append(c2); vals.append(v2)
                    self._add_row(cols, vals, bb, BIG)
                    self.hull_rows += 1
                if self.branch == 'failfirst_viol':
                    self.h.clearSolver()
                if not self.lp_feasible():
                    self.hull_closed += 1
                    return OUT_CLOSED_VARIANT, [], lo, hi
        cand = np.nonzero(self.status == UNDEC)[0]
        xv = self.lp_point()
        if len(cand) == 0:
            self.last_packing = xv.copy()
            return OUT_PACKING, [], lo, hi
        worst = _depth_at_point(xv, self.n, self.status, p.pf_start, p.f_i, p.f_j,
                                p.f_nx, p.f_ny, p.f_h)
        if worst <= TOL_PACK:
            self.last_packing = xv.copy()
            return OUT_PACKING, [], lo, hi
        if self.branch == 'failfirst_viol':
            dep = self.depthp
            _depths_at_point(xv, self.n, self.status, p.pf_start, p.f_i, p.f_j, p.f_nx, p.f_ny, p.f_h, dep)
            viol = cand[dep[cand] > TOL_PACK]
            c = self.cnt[viol]
            sel = viol[c == c.min()]
            q = int(sel[np.argmax(dep[sel])])
        else:
            q = self.choose_pair(cand)
        kids = []
        nr = self.nrows
        n = self.n
        for f in range(p.pf_start[q], p.pf_start[q + 1]):
            i, j = p.f_i[f], p.f_j[f]
            nx, ny, hh = p.f_nx[f], p.f_ny[f], p.f_h[f]
            dxu = hi[j] - lo[i]; dxl = lo[j] - hi[i]
            if self.sameclass[q] and dxl < 0:
                dxl = 0.0
            dyu = hi[n + j] - lo[n + i]; dyl = lo[n + j] - hi[n + i]
            ub = (nx * dxu if nx > 0 else nx * dxl) + (ny * dyu if ny > 0 else ny * dyl)
            if ub < hh - TOL_FEAS:
                continue
            Engine.add_face_row(self, f)
            l2 = lo.copy(); h2 = hi.copy()
            ok = (self.fbbt(l2, h2) == 0) and self.lp_feasible()
            self.truncate_rows(nr)
            if ok:
                kids.append(f)
        self.branch_pair = q
        if not kids:
            return OUT_NOCHILD, [], lo, hi
        return OUT_BRANCH, kids, lo, hi


def _e6t_reset(self):
    Engine6.reset(self)
    sz = getattr(self, 'xstate_size', 0)
    if getattr(self, 'xstate', None) is None or len(self.xstate) != max(sz, 1):
        self.xstate = np.zeros(max(sz, 1), dtype=np.int8)
    else:
        self.xstate[:] = 0


def _e6t_dfs(self, max_nodes=10 ** 9, stop_on_packing=True, store=False, time_limit=1e18, progress=None):
    """S2.1 Engine.dfs with the extra state array xstate saved/restored per frame (forcing flags)."""
    self.reset()
    t0 = time.process_time()
    counts = [0] * len(OUT_NAMES)
    parents = [] if store else None
    outs = [] if store else None
    lo = self.lo0.copy(); hi = self.hi0.copy()
    out, kids, lo, hi = self.eval_node(lo, hi, first=True)
    nodes = 1
    counts[out] += 1
    if store:
        parents.append(-1); outs.append(out)
    packing = None
    if out == OUT_PACKING:
        packing = self.last_packing
        if stop_on_packing:
            return dict(nodes=nodes, counts=counts, maxdepth=0, packing=packing,
                        cpu=time.process_time() - t0, lp=self.stats['lp'], complete=False,
                        parents=np.array(parents, dtype=np.int32) if store else None,
                        outs=np.array(outs, dtype=np.int8) if store else None)
    stack = []
    if out == OUT_BRANCH:
        stack.append([kids, 0, self.nrows, self.status.copy(), lo, hi, 0, self.branch_pair, self.xstate.copy()])
    maxdepth = 0
    complete = True
    while stack:
        fr = stack[-1]
        if fr[1] >= len(fr[0]):
            stack.pop()
            continue
        f = fr[0][fr[1]]
        fr[1] += 1
        self.truncate_rows(fr[2])
        self.status[:] = fr[3]
        self.xstate[:] = fr[8]
        self.add_face_row(f)
        self.status[fr[7]] = DECIDED
        l2 = fr[4].copy(); h2 = fr[5].copy()
        out, kids, l2, h2 = self.eval_node(l2, h2)
        nid = nodes
        nodes += 1
        counts[out] += 1
        if store:
            parents.append(fr[6]); outs.append(out)
        if len(stack) > maxdepth:
            maxdepth = len(stack)
        if out == OUT_PACKING:
            packing = self.last_packing.copy()
            if stop_on_packing:
                complete = False
                break
        if out == OUT_BRANCH:
            stack.append([kids, 0, self.nrows, self.status.copy(), l2, h2, nid, self.branch_pair, self.xstate.copy()])
        if progress and nodes % progress == 0:
            print('  nodes', nodes, 'depth', len(stack), 'cpu', round(time.process_time() - t0, 1), flush=True)
        if nodes >= max_nodes or time.process_time() - t0 > time_limit:
            complete = False
            break
    self.reset()
    res = dict(nodes=nodes, counts=counts, maxdepth=maxdepth, packing=packing,
               cpu=time.process_time() - t0, lp=self.stats['lp'], complete=complete)
    if store:
        res['parents'] = np.array(parents, dtype=np.int32)
        res['outs'] = np.array(outs, dtype=np.int8)
    return res


Engine6T.reset = _e6t_reset
Engine6T.dfs = _e6t_dfs
