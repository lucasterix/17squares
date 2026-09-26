"""
S2.3 engine extension (FLOAT pilot).  engine.py is S2.1's validated engine, copied byte-identically
(SHA-256 762ad329...c9c); it is NOT modified.  This module subclasses it:

  Engine23(prof, branch=...)
    branch 'failfirst_viol'  : identical to S2.1 (base variant (a)); eval_node is re-implemented here only to
                               insert the chain-first hook; regression test T23-1 (tests23.py) checks that the
                               re-implementation reproduces S2.1's Engine exactly (same trees, same dives).
    branch 'chainfirst_viol' : variant (e).  Among the pairs violated at the (cold-start, deterministic) LP vertex,
                               restrict to the highest non-empty priority tier, then fail-first (fewest box-feasible
                               faces), ties by largest violation.  Tiers (computed per node from box-feasible faces):
                                 tier 1 'stack'  : both squares in the block class and a box-feasible face whose
                                                   normal is +-u (u = chain direction of the profile);
                                 tier 2 'corner' : exactly one square in the block class and a box-feasible face with
                                                   normal +-u;
                                 otherwise the plain violated rule.
                               For the near-axis profile cross_pert: block class := the 12 frame squares (+-2 deg),
                               u := the axis direction nearest to each frame square's own normal (i.e. a face normal
                               within 3 deg of +-e1 or +-e2), tier 2 := frame-core pairs.
    dive_path(rng)           : a Knuth dive that also returns the chosen faces (for subtree roots, protocol (ii)).
    goto(path)               : replay a path of faces from the root; returns the node state (for subtree DFS / SS).
    dfs_from(path, ...)      : complete DFS of the subtree below a path (node count exact for the float engine).
    lp_slack()               : max-margin LP of the current node: max t s.t. node rows and r_i+t <= x_i,y_i <= L-r_i-t
                               (static symmetry rows S2/S3 dropped, S1 kept); used only as SS stratifier.
"""
import os
for _k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMBA_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'):
    os.environ.setdefault(_k, '2')
import math, time
import numpy as np
import highspy
from engine import (Engine, Profile, _classify, _depth_at_point, _depths_at_point, TOL_FEAS, TOL_IMPL, TOL_PACK,
                    UNDEC, DECIDED, IMPLIED, OUT_BRANCH, OUT_CLOSED_FBBT, OUT_CLOSED_PROP, OUT_CLOSED_LP,
                    OUT_NOCHILD, OUT_PACKING, OUT_CLOSED_VARIANT, OUT_NAMES, BIG)


class Engine23(Engine):
    def __init__(self, prof, chain_spec=None, **kw):
        br = kw.get('branch', 'failfirst_viol')
        kw['branch'] = br
        self.row_faces = []          # face index of every non-static row, in row order (state save/restore)
        super().__init__(prof, **kw)
        self.chain_spec = chain_spec
        if br == 'chainfirst_viol':
            assert chain_spec is not None
            self._prep_chain(chain_spec)

    # ---------- row tracking (for SS state save/restore; does not change the model) ----------
    def add_face_row(self, f):
        super().add_face_row(f)
        self.row_faces.append(int(f))

    def truncate_rows(self, nr):
        if self.nrows > nr:
            del self.row_faces[max(0, nr - self.nstatic):]
        super().truncate_rows(nr)

    def save_state(self, lo, hi, kids, q):
        return dict(faces=list(self.row_faces), status=self.status.copy(), lo=lo.copy(), hi=hi.copy(),
                    kids=list(kids), q=int(q))

    def restore(self, st):
        self.reset()
        for f in st['faces']:
            self.add_face_row(f)
        self.status[:] = st['status']

    # ---------- variant (e) data ----------
    def _prep_chain(self, spec):
        """spec: dict(block=[square indices], u_deg=[list of chain directions in deg] (normals +-u count),
        tol_deg=angle tolerance).  Precompute per face: is its normal +-u (within tol)?"""
        p = self.p
        blk = np.zeros(p.n, dtype=bool)
        blk[spec['block']] = True
        self.blk = blk
        tol = math.radians(spec.get('tol_deg', 1e-6))
        us = [math.radians(a) for a in spec['u_deg']]
        fu = np.zeros(len(p.f_nx), dtype=bool)
        for f in range(len(p.f_nx)):
            a = math.atan2(p.f_ny[f], p.f_nx[f])
            for u in us:
                d = (a - u) % math.pi          # +-u
                d = min(d, math.pi - d)
                if d <= tol:
                    fu[f] = True
        self.face_u = fu
        nb = np.array([int(blk[i]) + int(blk[j]) for (i, j) in p.pairs])
        self.pair_nblk = nb

    def _tier(self, q, lo, hi):
        """0 = not chain; 1 = stack; 2 = corner.  Uses box-feasible faces of pair q (same test as eval_node)."""
        nb = self.pair_nblk[q]
        if nb == 0:
            return 0
        p = self.p; n = self.n
        for f in range(p.pf_start[q], p.pf_start[q + 1]):
            if not self.face_u[f]:
                continue
            i, j = p.f_i[f], p.f_j[f]
            nx, ny, hh = p.f_nx[f], p.f_ny[f], p.f_h[f]
            dxu = hi[j] - lo[i]; dxl = lo[j] - hi[i]
            if self.sameclass[q] and dxl < 0:
                dxl = 0.0
            dyu = hi[n + j] - lo[n + i]; dyl = lo[n + j] - hi[n + i]
            ub = (nx * dxu if nx > 0 else nx * dxl) + (ny * dyu if ny > 0 else ny * dyl)
            if ub >= hh - TOL_FEAS:
                return 1 if nb == 2 else 2
        return 0

    # ---------- node evaluation (S2.1 code + chain hook) ----------
    def eval_node(self, lo, hi, first=False):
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
                self.closed_by = cl
                return OUT_CLOSED_VARIANT, [], lo, hi
        viol_rule = self.branch in ('failfirst_viol', 'chainfirst_viol')
        if viol_rule:
            self.h.clearSolver()  # cold start: deterministic LP vertex (replay-safe)
        if added or self.box != 'lp' or viol_rule:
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
        if viol_rule:
            dep = self.depthp
            _depths_at_point(xv, self.n, self.status, p.pf_start, p.f_i, p.f_j, p.f_nx, p.f_ny, p.f_h, dep)
            viol = cand[dep[cand] > TOL_PACK]
            if self.branch == 'chainfirst_viol':
                tiers = np.array([self._tier(int(q), lo, hi) for q in viol])
                for t in (1, 2):
                    if np.any(tiers == t):
                        viol = viol[tiers == t]
                        break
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

    # ---------- dives with path ----------
    def dive_path(self, rng, max_depth=10 ** 6):
        """Knuth dive; returns (ds, faces, out, lp_solves).  faces[k] = face chosen at depth k (len = len(ds)-1)."""
        self.reset()
        lp0 = self.stats['lp']
        lo = self.lo0.copy(); hi = self.hi0.copy()
        out, kids, lo, hi = self.eval_node(lo, hi, first=True)
        ds = []; faces = []
        while out == OUT_BRANCH and len(faces) < max_depth:
            ds.append(len(kids))
            f = kids[rng.integers(len(kids))]
            faces.append(int(f))
            q = self.branch_pair
            self.add_face_row(f)
            self.status[q] = DECIDED
            out, kids, lo, hi = self.eval_node(lo.copy(), hi.copy())
        if out == OUT_BRANCH:
            ds.append(len(kids))
        else:
            ds.append(0)
        self.last_out = out
        self.last_kids = kids
        self.last_box = (lo, hi)
        res = (ds, faces, out, self.stats['lp'] - lp0)
        return res

    def goto(self, path):
        """replay faces from the root; leaves the engine AT the node (rows in model).  returns
        (out, kids, lo, hi, ok).  ok=False if a face is not among the kids (replay mismatch)."""
        self.reset()
        lo = self.lo0.copy(); hi = self.hi0.copy()
        out, kids, lo, hi = self.eval_node(lo, hi, first=True)
        for f in path:
            if out != OUT_BRANCH or f not in kids:
                return out, kids, lo, hi, False
            q = self.branch_pair
            self.add_face_row(f)
            self.status[q] = DECIDED
            out, kids, lo, hi = self.eval_node(lo.copy(), hi.copy())
        return out, kids, lo, hi, True

    def dfs_from(self, path, max_nodes=10 ** 9, time_limit=1e18, stop_on_packing=True):
        """complete DFS of the subtree rooted at the node reached by `path` (root: path=[]).  Returns dict with
        nodes (subtree size incl. its root), counts, complete, packing, cpu."""
        t0 = time.process_time()
        out, kids, lo, hi, ok = self.goto(path)
        if not ok:
            self.reset()
            return dict(nodes=None, replay_ok=False)
        counts = [0] * len(OUT_NAMES)
        counts[out] += 1
        nodes = 1
        packing = None
        complete = True
        if out == OUT_PACKING:
            packing = self.last_packing.copy()
            self.reset()
            return dict(nodes=1, counts=counts, complete=not stop_on_packing, packing=packing, replay_ok=True,
                        cpu=time.process_time() - t0, maxdepth=0)
        stack = []
        if out == OUT_BRANCH:
            stack.append([kids, 0, self.nrows, self.status.copy(), lo, hi, self.branch_pair])
        maxdepth = 0
        while stack:
            fr = stack[-1]
            if fr[1] >= len(fr[0]):
                stack.pop()
                continue
            f = fr[0][fr[1]]
            fr[1] += 1
            self.truncate_rows(fr[2])
            self.status[:] = fr[3]
            self.add_face_row(f)
            self.status[fr[6]] = DECIDED
            l2 = fr[4].copy(); h2 = fr[5].copy()
            out, kids, l2, h2 = self.eval_node(l2, h2)
            nodes += 1
            counts[out] += 1
            if len(stack) > maxdepth:
                maxdepth = len(stack)
            if out == OUT_PACKING:
                packing = self.last_packing.copy()
                if stop_on_packing:
                    complete = False
                    break
            if out == OUT_BRANCH:
                stack.append([kids, 0, self.nrows, self.status.copy(), l2, h2, self.branch_pair])
            if nodes >= max_nodes or time.process_time() - t0 > time_limit:
                complete = False
                break
        self.reset()
        return dict(nodes=nodes, counts=counts, complete=complete, packing=packing, replay_ok=True,
                    cpu=time.process_time() - t0, maxdepth=maxdepth)

    # ---------- SS stratifier ----------
    def lp_slack(self):
        """max t s.t. node face rows + S1 rows, r_i + t <= x_i <= L - r_i - t (same for y).  Separate HiGHS model.
        Returns t (may be negative when the node LP is infeasible; -inf if infeasible for all t)."""
        n = self.n; nv = self.nv
        h = highspy.Highs(); h.silent()
        h.setOptionValue('threads', 1); h.setOptionValue('presolve', 'off')
        inf = highspy.kHighsInf
        cost = np.zeros(nv + 1); cost[-1] = -1.0
        lo = np.full(nv + 1, -inf); hi = np.full(nv + 1, inf)
        h.addCols(nv + 1, cost, lo, hi, 0, np.array([], dtype=np.int32), np.array([], dtype=np.int32), np.array([]))
        L = self.p.L
        for v in range(nv):
            rr = self.p.r[v % n]
            h.addRow(rr, inf, 2, np.array([v, nv], dtype=np.int32), np.array([1.0, -1.0]))      # x - t >= r
            h.addRow(-inf, L - rr, 2, np.array([v, nv], dtype=np.int32), np.array([1.0, 1.0]))  # x + t <= L - r
        # S1 rows (homogeneous) and face rows; skip S2/S3 (rows with L-dependent rhs or the reflection row)
        for r in range(self.nrows):
            s, e = self.rptr[r], self.rptr[r + 1]
            cols = self.rcol[s:e]; vals = self.rval[s:e]
            if r < self.nstatic:
                if not (len(cols) == 2 and self.rlb[r] == 0.0 and self.rub[r] >= 1e20):
                    continue
            lb = self.rlb[r] if self.rlb[r] > -1e20 else -inf
            ub = self.rub[r] if self.rub[r] < 1e20 else inf
            h.addRow(lb, ub, len(cols), cols.astype(np.int32), vals.astype(np.float64))
        h.run()
        st = h.getModelStatus()
        if st == highspy.HighsModelStatus.kOptimal:
            return -h.getInfo().objective_function_value
        return -math.inf
