# lpopt.py -- g9-charge-bundles: cutting-plane LP for LOCALISED charge bundles.  FLOAT design tool.
#
# Variables: orbit weights w >= 0 (budget Mo.w = 1), per-(class, quadrant cell) values c[kappa][k],
#            optionally c_all[k] <= c[kappa][k], c[kappa][k^T] (orientation unknown, sign of tilt unknown).
# Rows:      F(x).w - c[kappa][k] >= 0 for sampled centres x in (cell k  cap  envelope_I), I in class kappa.
# Objective: max sum pi[kappa][k] c[kappa][k] (+ sum c_all[k] in 'all' mode).
# Separation: EXACT per-cell minima (S8 path-A engine) on sampled intervals, then strided full passes.
# Output: float + integer weights; the integer bundle is exported in Kleddamag format (unit parents).
import sys, os, time, json, math, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from fractions import Fraction as Fr
import highspy
from design import Design, kleddamag_design, extend, round_half_even
from common import (T_U, T_U2, D_SITES, CLASSES, chain, class_of_intervals, classes_of_interval, edges,
                    quadrant_cells)
from exact import ExactCells

INF = highspy.kHighsInf


def build_design(T, h_lat, extra_corner=True):
    des, wK = kleddamag_design(T, D_SITES, mode='split')
    reps = []
    Tf = float(T)
    half = Tf / 2
    # lattice point orbits in the fundamental triangle 0 < x <= y <= T/2 (offset to avoid symmetric lines)
    xs = list(np.arange(h_lat * 0.5, half - 1e-9, h_lat))
    for i, x in enumerate(xs):
        for y in xs[i:]:
            reps.append((round_half_even(Fr(x).limit_denominator(10 ** 7), D_SITES),
                         round_half_even(Fr(y).limit_denominator(10 ** 7), D_SITES)))
    if extra_corner:   # finer lattice in the corner/wall band [0, 1.3]
        h2 = h_lat / 2
        xs2 = list(np.arange(h2 * 0.5, 1.3, h2))
        for x in xs2:
            for y in np.arange(h2 * 0.5, half - 1e-9, h2):
                if x <= y:
                    reps.append((round_half_even(Fr(x).limit_denominator(10 ** 7), D_SITES),
                                 round_half_even(Fr(float(y)).limit_denominator(10 ** 7), D_SITES)))
    des2, added = extend(des, reps)
    return des2, wK, des.norb, added


class LocLP:
    def __init__(self, Mo, ncls, nq, pi, all_mode, transpose, pi_all=1.0, hinge=None, cap=1.01):
        self.norb = len(Mo)
        self.ncls, self.nq = ncls, nq
        self.all_mode = all_mode
        h = highspy.Highs()
        h.setOptionValue('output_flag', False)
        h.setOptionValue('threads', 1)
        n = self.norb
        nc = ncls * nq
        na = nq if all_mode else 0
        nz_h = len(hinge) if hinge else 0
        self.cbase = n
        self.abase = n + nc
        self.zbase = n + nc + na
        ncol = n + nc + na + nz_h
        cost = np.zeros(ncol)
        for kap in range(ncls):
            for k in range(nq):
                cost[n + kap * nq + k] = pi[kap][k]
        if all_mode:
            cost[n + nc:n + nc + na] = pi_all
        lo = np.zeros(ncol)
        lo[n:] = -INF
        up = np.full(ncol, INF)
        if nz_h:
            for tz, (aq, f) in enumerate(hinge):
                cost[self.zbase + tz] = f
                up[self.zbase + tz] = cap
        h.addVars(ncol, lo, up)
        h.changeColsCost(ncol, np.arange(ncol, dtype=np.int32), cost)
        h.changeObjectiveSense(highspy.ObjSense.kMaximize)
        nz = np.nonzero(Mo)[0]
        h.addRow(1.0, 1.0, len(nz), nz.astype(np.int32), Mo[nz].astype(float))
        if all_mode:
            for k in range(nq):
                for kap in range(ncls):
                    for kk in {k, transpose[k]}:
                        h.addRow(0.0, INF, 2, np.array([n + kap * nq + kk, n + nc + k], np.int32), np.array([1.0, -1.0]))
        if nz_h:   # z_tau <= sum_q a_q c_all[q]
            for tz, (aq, f) in enumerate(hinge):
                qs = [q for q in range(nq) if aq[q] != 0]
                h.addRow(0.0, INF, len(qs) + 1, np.array([n + nc + q for q in qs] + [self.zbase + tz], np.int32),
                         np.array([float(aq[q]) for q in qs] + [-1.0]))
        self.h = h
        self.nrows_pos = 0

    def cidx(self, kap, k):
        return self.cbase + kap * self.nq + k

    def add(self, F, kap_lists, cells):
        starts, idx, val = [], [], []
        m = 0
        for r, kaps, k in zip(F, kap_lists, cells):
            nz = np.nonzero(r)[0]
            for kap in kaps:
                starts.append(len(idx))
                idx.extend(nz.tolist() + [self.cidx(kap, k)])
                val.extend(r[nz].tolist() + [-1.0])
                m += 1
        if m == 0:
            return 0
        self.h.addRows(m, np.zeros(m), np.full(m, INF), len(idx), np.array(starts, np.int32),
                       np.array(idx, np.int32), np.array(val, float))
        self.nrows_pos += m
        return m

    def solve(self):
        self.h.run()
        sol = self.h.getSolution()
        x = np.array(sol.col_value)
        n = self.norb
        nc = self.ncls * self.nq
        c = x[n:n + nc].reshape(self.ncls, self.nq)
        ca = x[n + nc:] if self.all_mode else None
        return dict(status=self.h.modelStatusToString(self.h.getModelStatus()), w=x[:n], c=c, c_all=ca,
                    value=self.h.getInfo().objective_function_value)


def type6(q):
    i, j = q
    a, b = min(i, 5 - i), min(j, 5 - j)
    a, b = min(a, b), max(a, b)
    return {(0, 0): 0, (0, 1): 1, (0, 2): 2, (1, 1): 3, (1, 2): 4, (2, 2): 5}[(a, b)]


def grid_in_box(box, r, T, g):
    x0, x1, y0, y1 = [float(v) for v in box]
    rr = float(r) + 1e-9
    x0 = max(x0, rr); y0 = max(y0, rr); x1 = min(x1, float(T) - rr); y1 = min(y1, float(T) - rr)
    if not (x0 < x1 and y0 < y1):
        return np.zeros((0, 2))
    xs = np.linspace(x0, x1, g); ys = np.linspace(y0, y1, g)
    return np.array([[a, b] for a in xs for b in ys])


def sample_intervals(cls_iv, nsamp):
    out = set()
    for lst in cls_iv:
        if not lst:
            continue
        for i in range(nsamp):
            out.add(lst[int(round(i * (len(lst) - 1) / max(1, nsamp - 1)))])
    return sorted(out)


def run(a, P):
    t00 = time.time()
    T = T_U if a.T == 'U' else T_U2
    n = a.n
    des, wK, nK, added = build_design(T, a.hlat)
    P('== lpopt', json.dumps(vars(a)), 'norb', des.norb, 'nsites', des.nsites, 'kleddamag orbits', nK, 'added pts', added)
    rows = chain()
    cls_iv = class_of_intervals(rows)
    E = edges(T, n)
    Q = quadrant_cells(n)
    nq = len(Q)
    qindex = {c: i for i, c in enumerate(Q)}
    transpose = [qindex[(j, i)] for (i, j) in Q]
    boxes = [(E[i], E[i + 1], E[j], E[j + 1]) for (i, j) in Q]
    region = (Fr(0), T / 2, Fr(0), T / 2)
    ncls = len(CLASSES)
    hinge = None
    pi_all = 1.0
    if a.focus == 'all':
        pi = [[a.pi_other] * nq for _ in range(ncls)]
        all_mode = True
    elif a.focus.startswith('hinge:') or a.focus.startswith('dir:'):
        assert n == 6
        spec = json.load(open(a.focus.split(':', 1)[1]))
        pi = [[a.pi_other] * nq for _ in range(ncls)]
        all_mode = True
        tq = [type6(q) for q in Q]
        mult = [sum(1 for q2 in Q if type6(q2) == t) for t in range(6)]
        if a.focus.startswith('dir:'):
            m = spec['dir']
            pi_all = np.array([m[tq[q]] / mult[tq[q]] for q in range(nq)])
        else:
            tot = sum(f for mv, f in spec['targets'])
            hinge = [([mv[tq[q]] / mult[tq[q]] for q in range(nq)], f / tot) for mv, f in spec['targets']]
            pi_all = a.eps_all
    else:
        f = int(a.focus)
        po = 0.0 if a.only_class else a.pi_other
        pi = [[1.0 if kap == f else po] * nq for kap in range(ncls)]
        all_mode = False
    only = int(a.focus) if a.only_class else None
    if only is not None:
        cls_iv = [lst if kap == only else [] for kap, lst in enumerate(cls_iv)]

    def kaps_of(row):
        k = classes_of_interval(row)
        return k if only is None else [c for c in k if c == only]
    lp = LocLP(des.Mo, ncls, nq, pi, all_mode, transpose, pi_all=pi_all, hinge=hinge, cap=a.cap)
    samp = sample_intervals(cls_iv, a.nsamp)
    g = {6: 5, 8: 4, 16: 3}.get(n, 3)
    for I in samp:
        row = rows[I]
        kaps = kaps_of(row)
        allC, allK = [], []
        for k, bx in enumerate(boxes):
            C = grid_in_box(bx, row['r'], T, g)
            allC.extend(C.tolist()); allK.extend([k] * len(C))
        F = des.rows(row['theta'], float(row['B']), np.array(allC))
        lp.add(F, [kaps] * len(allK), allK)
    P('initial rows', lp.nrows_pos, 'sampled intervals', len(samp), 't', round(time.time() - t00, 1))
    active = list(samp)
    best = None
    passes_done = 0
    it = 0
    it_pass = 0
    while True:
        t0 = time.time()
        res = lp.solve()
        tl = time.time() - t0
        w = np.maximum(res['w'], 0)
        wi = np.floor(w * a.scale / float(des.Mo @ w)).astype(np.int64)
        ex = ExactCells(des, wi, region=region)
        M = ex.M
        exmin = np.full((ncls, nq), np.inf)
        new = []
        for I in active:
            row = rows[I]
            kaps = kaps_of(row)
            mins, pts = ex.cell_mins(row, boxes)
            for k in range(nq):
                if mins[k] is None:
                    continue
                v = mins[k] / M
                viol = False
                for kap in kaps:
                    exmin[kap, k] = min(exmin[kap, k], v)
                    if v < res['c'][kap, k] - a.tol:
                        viol = True
                if viol:
                    new.append((I, k, (float(pts[k][0]), float(pts[k][1]))))
        ex_all = np.array([min(min(exmin[kap, k], exmin[kap, transpose[k]]) for kap in range(ncls)) for k in range(nq)])
        LB = float(sum(pi[kap][k] * exmin[kap, k] for kap in range(ncls) for k in range(nq) if pi[kap][k] > 0))
        if all_mode:
            LB += float(np.sum(np.asarray(pi_all) * ex_all))
        if hinge:
            LB += float(sum(f * min(a.cap, sum(aq[q] * ex_all[q] for q in range(nq))) for aq, f in hinge))
        rec = dict(it=it, UB=round(res['value'], 6), LB=round(LB, 6), new=len(new), rows=lp.nrows_pos,
                   nnz_w=int((wi > 0).sum()), img=ex.n_img, t_lp=round(tl, 1), t=round(time.time() - t0, 1),
                   med17=[round(17 * float(np.median(exmin[kap])), 4) if np.isfinite(exmin[kap]).all() else None for kap in range(ncls)],
                   min17=[round(17 * float(np.min(exmin[kap])), 4) if np.isfinite(exmin[kap]).all() else None for kap in range(ncls)],
                   all_med17=round(17 * float(np.median(ex_all)), 4), status=res['status'], nactive=len(active))
        P(json.dumps(rec))
        if best is None or LB > best['LB']:
            best = dict(LB=LB, UB=res['value'], it=it)
            np.savez(a.out + '_best.npz', w=w, wi=wi, exmin=exmin, c=res['c'], LB=LB, UB=res['value'])
        it += 1
        it_pass += 1
        timeout = time.time() - t00 > a.budget_s
        if (not new) or it_pass >= a.iters or timeout:
            if passes_done < a.passes and not timeout:
                # strided full pass over all intervals with the current integer weights
                tp = time.time()
                worst = {}
                pool = list(range(len(rows))) if only is None else cls_iv[only]
                for I in pool[passes_done % a.stride::a.stride]:
                    if I in active:
                        continue
                    row = rows[I]
                    kaps = kaps_of(row)
                    mins, pts = ex.cell_mins(row, boxes)
                    for k in range(nq):
                        if mins[k] is None:
                            continue
                        v = mins[k] / M
                        for kap in kaps:
                            if v < res['c'][kap, k] - a.tol:
                                key = (kap, k)
                                if key not in worst or v < worst[key][0]:
                                    worst[key] = (v, I, (float(pts[k][0]), float(pts[k][1])))
                addI = sorted({vv[1] for vv in worst.values()})
                P('fullpass', passes_done, 'stride', a.stride, 'violated (cls,cell)', len(worst), 'new intervals', len(addI),
                  't', round(time.time() - tp, 1))
                passes_done += 1
                it_pass = 0
                if addI:
                    active = sorted(set(active) | set(addI))
                    new = [(vv[1], key[1], vv[2]) for key, vv in worst.items()]
                else:
                    break
            else:
                break
        # add rows for violations: exact argmin point plus its 4 neighbours at 1e-4 (float rows)
        for (I, k, p) in new:
            row = rows[I]
            kaps = kaps_of(row)
            C = np.array([p])
            F = des.rows(row['theta'], float(row['B']), C)
            lp.add(F, [kaps], [k])
    P('== done', round(time.time() - t00, 1), 's; best', json.dumps(best))
    # final: export best integer bundle
    bb = np.load(a.out + '_best.npz')
    meta = dict(label=os.path.basename(a.out), T=str(T), n=n, focus=a.focus, only_class=bool(a.only_class), hlat=a.hlat, pi_other=a.pi_other,
                LB_sampled=float(bb['LB']), UB=float(bb['UB']), provenance='g9-charge-bundles lpopt.py; Kleddamag v1.1.0 '
                'orbits (MIT, Copyright (c) 2026 Kleddamag and contributors) split-transported + g9 lattice point orbits')
    M, sha = des.export(bb['wi'], a.out + '_bundle.json', meta=meta, chain_rows=rows)
    P('exported', a.out + '_bundle.json', 'M', M, 'sha256', sha)
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--T', default='U', choices=['U', 'U2'])
    ap.add_argument('--n', type=int, default=6)
    ap.add_argument('--focus', default='all')
    ap.add_argument('--pi_other', type=float, default=0.25)
    ap.add_argument('--hlat', type=float, default=0.1)
    ap.add_argument('--nsamp', type=int, default=6)
    ap.add_argument('--iters', type=int, default=30)
    ap.add_argument('--passes', type=int, default=2)
    ap.add_argument('--stride', type=int, default=8)
    ap.add_argument('--tol', type=float, default=1e-6)
    ap.add_argument('--scale', type=float, default=1e12)
    ap.add_argument('--budget_s', type=float, default=1200)
    ap.add_argument('--cap', type=float, default=1.01)
    ap.add_argument('--only_class', action='store_true', help='with --focus f: rows/objective only for class f')
    ap.add_argument('--eps_all', type=float, default=0.02)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    log = open(a.out + '.log', 'a')

    def P(*x):
        s = ' '.join(str(v) for v in x)
        print(s, flush=True); log.write(s + '\n'); log.flush()
    run(a, P)


if __name__ == '__main__':
    main()
