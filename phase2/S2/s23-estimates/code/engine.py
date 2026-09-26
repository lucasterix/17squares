"""
S2.1 fixed-angle disjunctive cell-tree engine (FLOAT pilot, not a certificate).

Problem at a node: n unit squares with FIXED angles a_i, centres c_i=(x_i,y_i) free.
  container:  r_i <= x_i, y_i <= L - r_i,   r_i = (|cos a_i| + |sin a_i|)/2
  pair (i<j): Delta = c_j - c_i must avoid the OPEN Minkowski sum S_i (+) S_j, i.e.
              OR_k  n_k . Delta >= h_k   over the faces k of S_i (+) S_j:
              8 faces (normals of S_i and of S_j), h = (1 + omega(a_i - a_j))/2,
              omega(x) = |cos x| + |sin x|  (octagon lemma, B4); for a_i == a_j (mod 90 deg)
              the 4 common normals with h = 1.
A node fixes a face for a subset of pairs (LP rows).  Node test = FBBT box propagation
(+ optional exact LP box) + HiGHS LP feasibility.  Propagation: an undecided pair whose
box-range of Delta admits exactly one face gets that face fixed (no branching); a pair
admitting none closes the node; a pair for which some face holds on the whole box is
'implied' (satisfied everywhere in the node region, no row needed).
Branching (default 'failfirst'): undecided, non-implied pair with fewest box-feasible faces,
ties by largest penetration depth of the box-centre difference, then smallest pair index.
Children = faces of that pair whose child LP (and child FBBT) is feasible.
A node whose LP point violates no undecided pair (tolerance TOL_PACK) is a PACKING leaf.

Symmetry breaking (valid, proof in RESULT.md / engine docstring below):
  (S1) inside each angle class (angles equal mod 90 deg): x-coordinates non-decreasing in
       label order  (x_{i_1} <= x_{i_2} <= ... ).
  (S2) C4: for the designated class K* (smallest class, ties: lowest first label), the
       centroid of K* lies in the closed lower-left quadrant:
       sum_{K*} x_i <= |K*| L/2,  sum_{K*} y_i <= |K*| L/2.
  (S3) only if the angle multiset is invariant under a -> -a (mod 90) and the K*-angle is
       0 or 45 deg: sum_{K*} x_i - sum_{K*} y_i <= 0 (diagonal reflection).
  Validity: any packing can be rotated by a multiple of 90 deg about the container centre so
  that the K*-centroid v (relative to the centre) has v_x<=0, v_y<=0 (one of (a,b),(-b,a),
  (-a,-b),(b,-a) lies in the closed quadrant); rotations by 90 deg keep every angle mod 90,
  so classes are preserved and the centroid of K* is label-independent.  If (S3) applies and
  v_x > v_y, reflect in the diagonal through the centre (maps angle a to -a mod 90, maps the
  class of a onto the class of -a, which has the same size, and K* onto itself); v stays in
  the quadrant and now v_x <= v_y.  Finally relabel inside each class so that x is sorted
  (labels inside a class are interchangeable).  All three conditions then hold.
  Consequence used in the box test: for i<j in one class, Delta_x >= 0.

Tolerances (documented, float pilot):
  TOL_FEAS = 1e-7  : a face is box-feasible iff UB(n.Delta) >= h - TOL_FEAS (conservative:
                     keeps borderline faces).
  TOL_IMPL = 1e-9  : a pair is implied iff LB(n.Delta) >= h - TOL_IMPL for some face.
  TOL_PACK = 1e-7  : LP point is a packing iff every undecided pair has depth <= TOL_PACK.
  FBBT infeasible iff lo > hi + 1e-9 or row activity misses its bound by > 1e-9.
  HiGHS: simplex, presolve off, threads 1, primal/dual feasibility tolerance 1e-9.
"""
import os
for _k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
           'NUMBA_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'):
    os.environ.setdefault(_k, '2')
import math
import time
import numpy as np
import highspy
from numba import njit

TOL_FEAS = 1e-7
TOL_IMPL = 1e-9
TOL_PACK = 1e-7
BIG = 1e30

# pair status codes
UNDEC, DECIDED, IMPLIED = 0, 1, 2
# node outcome codes
OUT_BRANCH, OUT_CLOSED_FBBT, OUT_CLOSED_PROP, OUT_CLOSED_LP, OUT_NOCHILD, OUT_PACKING, OUT_CLOSED_VARIANT = range(7)
OUT_NAMES = ['branch', 'closed_fbbt', 'closed_prop', 'closed_lp', 'no_feasible_child', 'packing', 'closed_variant']


def omega(x):
    return abs(math.cos(x)) + abs(math.sin(x))


def fold90(deg):
    """angle mod 90 in (-45, 45]"""
    d = math.fmod(deg, 90.0)
    if d <= -45.0:
        d += 90.0
    if d > 45.0:
        d -= 90.0
    return d


@njit(cache=True)
def _fbbt(lo, hi, rptr, rcol, rval, rlb, rub, nrows, maxround):
    """Feasibility-based bound tightening over rows 0..nrows-1 (in place).
    returns 1 if infeasible, else 0."""
    for rnd in range(maxround):
        changed = False
        for r in range(nrows):
            s = rptr[r]
            e = rptr[r + 1]
            amin = 0.0
            amax = 0.0
            for k in range(s, e):
                a = rval[k]
                c = rcol[k]
                if a > 0:
                    amin += a * lo[c]
                    amax += a * hi[c]
                else:
                    amin += a * hi[c]
                    amax += a * lo[c]
            lb = rlb[r]
            ub = rub[r]
            if amax < lb - 1e-9 or amin > ub + 1e-9:
                return 1
            for k in range(s, e):
                a = rval[k]
                c = rcol[k]
                if a == 0.0:
                    continue
                if lb > -1e20:
                    if a > 0:
                        rest = amax - a * hi[c]
                        nb = (lb - rest) / a
                        if nb > lo[c] + 1e-10:
                            lo[c] = nb
                            changed = True
                    else:
                        rest = amax - a * lo[c]
                        nb = (lb - rest) / a
                        if nb < hi[c] - 1e-10:
                            hi[c] = nb
                            changed = True
                if ub < 1e20:
                    if a > 0:
                        rest = amin - a * lo[c]
                        nb = (ub - rest) / a
                        if nb < hi[c] - 1e-10:
                            hi[c] = nb
                            changed = True
                    else:
                        rest = amin - a * hi[c]
                        nb = (ub - rest) / a
                        if nb > lo[c] + 1e-10:
                            lo[c] = nb
                            changed = True
                if lo[c] > hi[c] + 1e-9:
                    return 1
        if not changed:
            break
    return 0


@njit(cache=True)
def _classify(lo, hi, n, status, pf_start, f_i, f_j, f_nx, f_ny, f_h, sameclass,
              cnt, lastf, depthc, tol_feas, tol_impl):
    """for undecided pairs: count box-feasible faces, detect implied pairs, box-centre depth.
    status updated in place for implied pairs (-> 2).  returns (#dead, #forced)."""
    P = status.shape[0]
    ndead = 0
    nforced = 0
    for p in range(P):
        if status[p] != 0:
            cnt[p] = -1
            continue
        i = f_i[pf_start[p]]
        j = f_j[pf_start[p]]
        dxl = lo[j] - hi[i]
        dxu = hi[j] - lo[i]
        dyl = lo[n + j] - hi[n + i]
        dyu = hi[n + j] - lo[n + i]
        if sameclass[p] and dxl < 0.0:
            dxl = 0.0
        cx = 0.5 * (dxl + dxu)
        cy = 0.5 * (dyl + dyu)
        c = 0
        lf = -1
        implied = False
        dmin = 1e30
        for f in range(pf_start[p], pf_start[p + 1]):
            nx = f_nx[f]
            ny = f_ny[f]
            h = f_h[f]
            if nx > 0:
                ubx = nx * dxu
                lbx = nx * dxl
            else:
                ubx = nx * dxl
                lbx = nx * dxu
            if ny > 0:
                uby = ny * dyu
                lby = ny * dyl
            else:
                uby = ny * dyl
                lby = ny * dyu
            if lbx + lby >= h - tol_impl:
                implied = True
            if ubx + uby >= h - tol_feas:
                c += 1
                lf = f
            d = h - (nx * cx + ny * cy)
            if d < dmin:
                dmin = d
        if implied:
            status[p] = 2
            cnt[p] = -1
            continue
        cnt[p] = c
        lastf[p] = lf
        depthc[p] = dmin
        if c == 0:
            ndead += 1
        elif c == 1:
            nforced += 1
    return ndead, nforced


@njit(cache=True)
def _depth_at_point(xv, n, status, pf_start, f_i, f_j, f_nx, f_ny, f_h):
    """max over undecided pairs of the penetration depth at the point xv (<=0: no overlap)"""
    P = status.shape[0]
    worst = -1e30
    for p in range(P):
        if status[p] != 0:
            continue
        i = f_i[pf_start[p]]
        j = f_j[pf_start[p]]
        dx = xv[j] - xv[i]
        dy = xv[n + j] - xv[n + i]
        dmin = 1e30
        for f in range(pf_start[p], pf_start[p + 1]):
            d = f_h[f] - (f_nx[f] * dx + f_ny[f] * dy)
            if d < dmin:
                dmin = d
        if dmin > worst:
            worst = dmin
    return worst


@njit(cache=True)
def _depths_at_point(xv, n, status, pf_start, f_i, f_j, f_nx, f_ny, f_h, out):
    """per undecided pair: penetration depth at point xv (out[p]; -1e30 for non-undecided)"""
    P = status.shape[0]
    for p in range(P):
        if status[p] != 0:
            out[p] = -1e30
            continue
        i = f_i[pf_start[p]]
        j = f_j[pf_start[p]]
        dx = xv[j] - xv[i]
        dy = xv[n + j] - xv[n + i]
        dmin = 1e30
        for f in range(pf_start[p], pf_start[p + 1]):
            d = f_h[f] - (f_nx[f] * dx + f_ny[f] * dy)
            if d < dmin:
                dmin = d
        out[p] = dmin


class Profile:
    def __init__(self, angles_deg, L, name=''):
        self.name = name
        self.angles_deg = [float(a) for a in angles_deg]
        self.n = n = len(angles_deg)
        self.L = float(L)
        a = np.radians(np.array(self.angles_deg))
        self.a = a
        # classes by angle mod 90 (folded to (-45,45])
        keys = [round(fold90(d), 9) for d in self.angles_deg]
        uniq = []
        for k in keys:
            if k not in uniq:
                uniq.append(k)
        self.class_of = np.array([uniq.index(k) for k in keys])
        self.class_angles = uniq
        self.classes = [[i for i in range(n) if self.class_of[i] == c] for c in range(len(uniq))]
        self.r = np.array([omega(t) / 2.0 for t in a])
        # faces
        pf_start = [0]
        f_i, f_j, f_nx, f_ny, f_h, pairs, same = [], [], [], [], [], [], []
        for i in range(n):
            for j in range(i + 1, n):
                pairs.append((i, j))
                sc = self.class_of[i] == self.class_of[j]
                same.append(sc)
                h = (1.0 + omega(a[i] - a[j])) / 2.0
                if sc:
                    h = 1.0
                dirs = [a[i] + m * math.pi / 2 for m in range(4)]
                if not sc:
                    dirs += [a[j] + m * math.pi / 2 for m in range(4)]
                for t in dirs:
                    cx_, sy_ = math.cos(t), math.sin(t)
                    if abs(cx_) < 1e-14: cx_ = 0.0
                    if abs(sy_) < 1e-14: sy_ = 0.0
                    if abs(abs(cx_) - 1.0) < 1e-14: cx_ = math.copysign(1.0, cx_)
                    if abs(abs(sy_) - 1.0) < 1e-14: sy_ = math.copysign(1.0, sy_)
                    f_i.append(i); f_j.append(j)
                    f_nx.append(cx_); f_ny.append(sy_); f_h.append(h)
                pf_start.append(len(f_i))
        self.pairs = pairs
        self.P = len(pairs)
        self.pf_start = np.array(pf_start, dtype=np.int64)
        self.f_i = np.array(f_i, dtype=np.int64)
        self.f_j = np.array(f_j, dtype=np.int64)
        self.f_nx = np.array(f_nx)
        self.f_ny = np.array(f_ny)
        self.f_h = np.array(f_h)
        self.f_pair = np.repeat(np.arange(self.P), np.diff(self.pf_start))
        self.sameclass = np.array(same, dtype=np.bool_)
        # reflection symmetry of the multiset (mod 90)
        ms = sorted(round(fold90(d), 7) for d in self.angles_deg)
        msr = sorted(round(fold90(-d), 7) for d in self.angles_deg)
        self.refl_sym = (ms == msr)
        # designated class K*
        sizes = [len(c) for c in self.classes]
        kstar = min(range(len(self.classes)), key=lambda c: (sizes[c], self.classes[c][0]))
        self.kstar = kstar

    def summary(self):
        return dict(name=self.name, n=self.n, L=self.L, angles_deg=self.angles_deg,
                    classes=[(self.class_angles[c], len(self.classes[c])) for c in range(len(self.classes))],
                    refl_sym=self.refl_sym, kstar=self.kstar)


class Engine:
    """one DFS/dive engine per profile; HiGHS model kept incrementally (rows = stack)."""

    def __init__(self, prof, sym=True, box='fbbt', branch='failfirst', maxcap=4096,
                 fbbt_rounds=30, chain_order=None):
        self.p = prof
        self.n = n = prof.n
        self.nv = 2 * n
        self.sym = sym
        self.box = box
        self.branch = branch
        self.fbbt_rounds = fbbt_rounds
        self.chain_order = chain_order  # optional pair priority (variant e)
        self.closers = []  # variant closure tests (b),(c),(d): objects with .close(engine, lo, hi) -> bool
        L = prof.L
        self.lo0 = np.concatenate([prof.r, prof.r])
        self.hi0 = np.concatenate([L - prof.r, L - prof.r])
        if np.any(self.lo0 > self.hi0):
            raise ValueError('square does not fit in container')
        # row storage (CSR, capacity maxcap rows x 4 nz, static rows may be longer)
        self.cap_nz = maxcap * 4 + 64 * n
        self.rptr = np.zeros(maxcap + 1, dtype=np.int64)
        self.rcol = np.zeros(self.cap_nz, dtype=np.int64)
        self.rval = np.zeros(self.cap_nz)
        self.rlb = np.zeros(maxcap)
        self.rub = np.zeros(maxcap)
        self.nrows = 0
        # HiGHS
        h = highspy.Highs()
        h.silent()
        h.setOptionValue('presolve', 'off')
        h.setOptionValue('threads', 1)
        h.setOptionValue('solver', 'simplex')
        h.setOptionValue('primal_feasibility_tolerance', 1e-9)
        h.setOptionValue('dual_feasibility_tolerance', 1e-9)
        self.inf = highspy.kHighsInf
        h.addCols(self.nv, np.zeros(self.nv), self.lo0, self.hi0, 0,
                  np.array([], dtype=np.int32), np.array([], dtype=np.int32), np.array([]))
        self.h = h
        self.stats = dict(lp=0, fbbt=0, nodes=0)
        # static symmetry rows
        if sym:
            for cl in prof.classes:
                for t in range(len(cl) - 1):
                    i, j = cl[t], cl[t + 1]
                    self._add_row([i, j], [-1.0, 1.0], 0.0, BIG)
            K = prof.classes[prof.kstar]
            m = len(K)
            self._add_row(list(K), [1.0] * m, -BIG, m * L / 2.0)
            self._add_row([n + i for i in K], [1.0] * m, -BIG, m * L / 2.0)
            if prof.refl_sym and abs(abs(prof.class_angles[prof.kstar]) % 45.0) < 1e-9:
                self._add_row(list(K) + [n + i for i in K], [1.0] * m + [-1.0] * m, -BIG, 0.0)
        self.nstatic = self.nrows
        self.status = np.zeros(prof.P, dtype=np.int8)
        self.cnt = np.zeros(prof.P, dtype=np.int64)
        self.lastf = np.zeros(prof.P, dtype=np.int64)
        self.depthc = np.zeros(prof.P)
        self.depthp = np.zeros(prof.P)
        self.sameclass = prof.sameclass if sym else np.zeros(prof.P, dtype=np.bool_)

    # ---------------- rows ----------------
    def _add_row(self, cols, vals, lb, ub):
        r = self.nrows
        s = self.rptr[r]
        k = len(cols)
        self.rcol[s:s + k] = cols
        self.rval[s:s + k] = vals
        self.rptr[r + 1] = s + k
        self.rlb[r] = lb
        self.rub[r] = ub
        self.nrows += 1
        self.h.addRow(lb if lb > -1e20 else -self.inf, ub if ub < 1e20 else self.inf, k,
                      np.array(cols, dtype=np.int32), np.array(vals, dtype=np.float64))

    def add_face_row(self, f):
        p = self.p
        i, j = int(p.f_i[f]), int(p.f_j[f])
        n = self.n
        nx, ny = p.f_nx[f], p.f_ny[f]
        cols, vals = [], []
        for c_, v_ in ((i, -nx), (n + i, -ny), (j, nx), (n + j, ny)):
            if v_ != 0.0:
                cols.append(c_); vals.append(v_)
        self._add_row(cols, vals, p.f_h[f], BIG)

    def truncate_rows(self, nr):
        if self.nrows > nr:
            k = self.nrows - nr
            self.h.deleteRows(k, np.arange(nr, self.nrows, dtype=np.int32))
            self.nrows = nr

    # ---------------- tests ----------------
    def lp_feasible(self):
        self.stats['lp'] += 1
        self.h.run()
        st = self.h.getModelStatus()
        if st == highspy.HighsModelStatus.kOptimal:
            return True
        if st == highspy.HighsModelStatus.kInfeasible:
            return False
        # unusual status: retry from scratch once
        self.h.clearSolver()
        self.h.run()
        st = self.h.getModelStatus()
        if st == highspy.HighsModelStatus.kOptimal:
            return True
        if st == highspy.HighsModelStatus.kInfeasible:
            return False
        raise RuntimeError('HiGHS status %s' % self.h.modelStatusToString(st))

    def lp_point(self):
        return np.array(self.h.getSolution().col_value)

    def fbbt(self, lo, hi):
        self.stats['fbbt'] += 1
        return _fbbt(lo, hi, self.rptr, self.rcol, self.rval, self.rlb, self.rub,
                     self.nrows, self.fbbt_rounds)

    def lp_box(self, lo, hi):
        """exact LP bounds of every coordinate (4n LPs); tightens lo/hi in place."""
        h = self.h
        for v in range(self.nv):
            h.changeColCost(v, 1.0)
            h.run(); self.stats['lp'] += 1
            if h.getModelStatus() != highspy.HighsModelStatus.kOptimal:
                h.changeColCost(v, 0.0)
                return 1
            lo[v] = max(lo[v], h.getInfo().objective_function_value - 1e-9)
            h.changeColCost(v, -1.0)
            h.run(); self.stats['lp'] += 1
            hi[v] = min(hi[v], -h.getInfo().objective_function_value + 1e-9)
            h.changeColCost(v, 0.0)
        return 0

    # ---------------- node evaluation ----------------
    def eval_node(self, lo, hi, first=False):
        """precondition: rows of the node are in the model, lo/hi = parent box (copied).
        Returns (outcome, children_faces, lo, hi). Adds forced rows (caller truncates)."""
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
        if self.branch == 'failfirst_viol':
            self.h.clearSolver()  # cold start: deterministic LP vertex (replay-safe)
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
            # variant: branch only on pairs violated at the (deterministic) LP vertex;
            # fail-first among them, ties by largest violation at the LP point
            dep = self.depthp
            _depths_at_point(xv, self.n, self.status, p.pf_start, p.f_i, p.f_j, p.f_nx, p.f_ny, p.f_h, dep)
            viol = cand[dep[cand] > TOL_PACK]
            c = self.cnt[viol]
            sel = viol[c == c.min()]
            q = int(sel[np.argmax(dep[sel])])
        else:
            q = self.choose_pair(cand)
        # children: box-feasible faces of pair q whose child LP is feasible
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
            self.add_face_row(f)
            l2 = lo.copy(); h2 = hi.copy()
            ok = (self.fbbt(l2, h2) == 0) and self.lp_feasible()
            self.truncate_rows(nr)
            if ok:
                kids.append(f)
        self.branch_pair = q
        if not kids:
            return OUT_NOCHILD, [], lo, hi
        return OUT_BRANCH, kids, lo, hi

    def choose_pair(self, cand):
        if self.branch == 'chainfirst' and self.chain_order is not None:
            # variant (e): fail-first restricted to the chain pairs while any is a candidate
            chain = self.chain_order[(self.status[self.chain_order] == UNDEC) & (self.cnt[self.chain_order] >= 2)]
            if len(chain):
                cand = np.sort(chain)
        c = self.cnt[cand]
        m = c.min()
        sel = cand[c == m]
        if len(sel) == 1:
            return int(sel[0])
        d = self.depthc[sel]
        return int(sel[np.argmax(d)])  # argmax returns first max -> smallest index on ties

    # ---------------- search ----------------
    def reset(self):
        self.truncate_rows(self.nstatic)
        self.status[:] = UNDEC

    def dfs(self, max_nodes=10 ** 9, stop_on_packing=True, store=False, time_limit=1e18,
            progress=None):
        """complete DFS.  returns dict(nodes, leaf-type counts, maxdepth, ...);
        if store: parent array (int32) and outcome array (int8) of all nodes (DFS order)."""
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
            packing = self.last_packing if hasattr(self, 'last_packing') else self.lp_point()
            if stop_on_packing:
                return dict(nodes=nodes, counts=counts, maxdepth=0, packing=packing,
                            cpu=time.process_time() - t0, lp=self.stats['lp'], complete=False,
                            parents=parents, outs=outs)
        # stack frames: [kids, next_index, nrows_at_node_end, status_copy, lo, hi, node_id, q]
        stack = []
        if out == OUT_BRANCH:
            stack.append([kids, 0, self.nrows, self.status.copy(), lo, hi, 0, self.branch_pair])
        maxdepth = 0
        complete = True
        while stack:
            fr = stack[-1]
            if fr[1] >= len(fr[0]):
                stack.pop()
                continue
            f = fr[0][fr[1]]
            fr[1] += 1
            # restore node state
            self.truncate_rows(fr[2])
            self.status[:] = fr[3]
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
                stack.append([kids, 0, self.nrows, self.status.copy(), l2, h2, nid, self.branch_pair])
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

    def dive(self, rng):
        """one Knuth dive (live engine).  returns (list of d_k, nodes on path, cpu seconds, lp solves).
        The Knuth product is NOT formed here (caller decides what to report)."""
        self.reset()
        t0 = time.process_time()
        lp0 = self.stats['lp']
        lo = self.lo0.copy(); hi = self.hi0.copy()
        out, kids, lo, hi = self.eval_node(lo, hi, first=True)
        ds = []
        path_nodes = 1
        while out == OUT_BRANCH:
            ds.append(len(kids))
            f = kids[rng.integers(len(kids))]
            q = self.branch_pair
            self.add_face_row(f)
            self.status[q] = DECIDED
            out, kids, lo, hi = self.eval_node(lo.copy(), hi.copy())
            path_nodes += 1
        ds.append(0)
        self.reset()
        return ds, path_nodes, time.process_time() - t0, self.stats['lp'] - lp0, out


def verify_packing(prof, xv, tol=1e-7):
    """independent check (vertex-based SAT with all 8 normals, separate code path):
    returns max overlap depth and max container violation."""
    n = prof.n
    L = prof.L
    P = []
    for i in range(n):
        a = prof.a[i]
        u = np.array([math.cos(a), math.sin(a)]); v = np.array([-math.sin(a), math.cos(a)])
        c = np.array([xv[i], xv[n + i]])
        P.append(np.array([c + (e1 * u + e2 * v) / 2 for e1, e2 in ((1, 1), (-1, 1), (-1, -1), (1, -1))]))
    cont = max(max(-Q.min(), Q.max() - L) for Q in P)
    worst = -1e9
    for i in range(n):
        for j in range(i + 1, n):
            best = -1e9
            for Q in (P[i], P[j]):
                for k in range(4):
                    e = Q[(k + 1) % 4] - Q[k]
                    nrm = np.array([e[1], -e[0]]); nrm /= np.linalg.norm(nrm)
                    a1 = P[i] @ nrm; a2 = P[j] @ nrm
                    gap = max(a2.min() - a1.max(), a1.min() - a2.max())
                    best = max(best, gap)
            worst = max(worst, -best)  # overlap depth (<=0 means separated)
    return worst, cont


def polish_L(prof, xv, iters=20):
    """local optimum of the fixed-angle problem near packing xv: repeatedly pick for every pair
    the face of maximal slack and solve  min L  s.t. container(L) + chosen faces  (LP in (x,y,L)).
    returns (L, xv)."""
    n = prof.n
    nv = 2 * n + 1
    Lcur = None
    for it in range(iters):
        h = highspy.Highs(); h.silent()
        h.setOptionValue('threads', 1)
        inf = highspy.kHighsInf
        cost = np.zeros(nv); cost[-1] = 1.0
        lo = np.concatenate([prof.r, prof.r, [0.0]]); hi = np.full(nv, inf)
        h.addCols(nv, cost, lo, hi, 0, np.array([], dtype=np.int32), np.array([], dtype=np.int32), np.array([]))
        for v in range(2 * n):
            rr = prof.r[v % n]
            h.addRow(-inf, -rr, 2, np.array([v, nv - 1], dtype=np.int32), np.array([1.0, -1.0]))
        for p in range(prof.P):
            s, e = prof.pf_start[p], prof.pf_start[p + 1]
            i, j = prof.f_i[s], prof.f_j[s]
            dx = xv[j] - xv[i]; dy = xv[n + j] - xv[n + i]
            sl = prof.f_nx[s:e] * dx + prof.f_ny[s:e] * dy - prof.f_h[s:e]
            f = s + int(np.argmax(sl))
            nx, ny = prof.f_nx[f], prof.f_ny[f]
            h.addRow(prof.f_h[f], inf, 4, np.array([i, n + i, j, n + j], dtype=np.int32),
                     np.array([-nx, -ny, nx, ny]))
        h.run()
        if h.getModelStatus() != highspy.HighsModelStatus.kOptimal:
            break
        sol = np.array(h.getSolution().col_value)
        Lnew = sol[-1]
        xv = sol[:-1]
        if Lcur is not None and Lnew > Lcur - 1e-12:
            Lcur = min(Lcur, Lnew)
            break
        Lcur = Lnew
    return Lcur, xv


def profile_optimum(angles, L_start, name='', eps=1e-6, max_nodes=2_000_000, time_limit=600, verbose=True,
                    engine_kw=None):
    """float optimum of a fixed-angle profile: DFS at L_cur-eps; a found packing is LP-polished
    (min L with its face assignment) and the loop repeats; stops when the DFS exhausts the tree.
    returns (L_opt, packing, log)."""
    log = []
    L = L_start
    best = None
    for rnd in range(60):
        pr = Profile(angles, L, name)
        E = Engine(pr, **(engine_kw or {}))
        r = E.dfs(stop_on_packing=True, max_nodes=max_nodes, time_limit=time_limit)
        log.append((L, r['nodes'], r['complete'], r['packing'] is not None))
        if r['packing'] is None:
            if not r['complete']:
                log.append(('incomplete', L))
            break
        Lp, xp = polish_L(pr, r['packing'])
        if Lp is None or Lp > L - 1e-12:
            # polish did not improve (packing found within TOL_PACK): keep the DFS packing at L
            Lp, xp = L, r['packing']
        pr2 = Profile(angles, Lp + 1e-12, name)
        ov, cont = verify_packing(pr2, xp)
        if verbose:
            print('   found packing at L=%.9f -> polished %.12f (overlap %.1e cont %.1e) nodes %d' % (L, Lp, ov, cont, r['nodes']), flush=True)
        best = (Lp, xp)
        L = Lp - eps
    return (best[0] if best else None), (best[1] if best else None), log
