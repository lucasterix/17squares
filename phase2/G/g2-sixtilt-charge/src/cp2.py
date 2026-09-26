# cp2.py -- cutting-plane class LP with EXACT separation, persistent HiGHS model (warm start).  FLOAT design tool.
#   max ns*gs + na*ga  s.t. F(p)w - gs >= 0 (p small), F(p)w - ga >= 0 (p large), gs - ga >= 0, Mo w = 1, w >= 0
# value_UB: LP optimum over current rows (upper bound for these orbits, selected intervals)
# value_LB: exact minima (rounded integer weights) over the selected intervals -> (ns Gs + na Ga)/M
import sys, os, time, json, math, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from fractions import Fraction as Fr
import highspy
from design import *
from exact_sep import ExactSep, int_weights, quarter_boxes
from cp_lp import build_design, select_intervals, grid_rows

INF = highspy.kHighsInf


class ClassLP:
    def __init__(self, Mo, ns, na, wcap=None):
        self.n = len(Mo)
        self.ns, self.na = ns, na
        h = highspy.Highs()
        h.setOptionValue('output_flag', False)
        h.setOptionValue('threads', 1)
        n = self.n
        cost = np.concatenate([np.zeros(n), [float(ns), float(na)]])
        lo = np.concatenate([np.zeros(n), [-INF, -INF]])
        up = np.concatenate([np.full(n, INF if wcap is None else wcap), [INF, INF]])
        h.addVars(n + 2, lo, up)
        h.changeColsCost(n + 2, np.arange(n + 2, dtype=np.int32), cost)
        h.changeObjectiveSense(highspy.ObjSense.kMaximize)
        # gs - ga >= 0
        h.addRow(0.0, INF, 2, np.array([n, n + 1], np.int32), np.array([1.0, -1.0]))
        # Mo w = 1
        nz = np.nonzero(Mo)[0]
        h.addRow(1.0, 1.0, len(nz), nz.astype(np.int32), Mo[nz].astype(float))
        self.h = h
        self.kind = [None, None]   # per row: 's' / 'l' / None

    def add(self, F, kind):
        F = np.atleast_2d(F)
        n = self.n
        col = n if kind == 's' else n + 1
        starts, idx, val = [], [], []
        for r in F:
            nz = np.nonzero(r)[0]
            starts.append(len(idx))
            idx.extend(nz.tolist() + [col])
            val.extend(r[nz].tolist() + [-1.0])
        m = len(F)
        self.h.addRows(m, np.zeros(m), np.full(m, INF), len(idx), np.array(starts, np.int32),
                       np.array(idx, np.int32), np.array(val, float))
        self.kind.extend([kind] * m)

    def solve(self):
        self.h.run()
        sol = self.h.getSolution()
        x = np.array(sol.col_value)
        n = self.n
        rd = np.array(sol.row_dual)
        return dict(status=self.h.modelStatusToString(self.h.getModelStatus()), w=x[:n], gs=x[n], ga=x[n + 1],
                    value=self.ns * x[n] + self.na * x[n + 1], row_dual=rd)


def run(a, P):
    t00 = time.time()
    T = Fr(a.T)
    des, wK, nK = build_design(a.mode, T, a.pts)
    rows = interval_chain(2048)
    small, large, ss, sl = select_intervals(rows, a.alpha, a.nsmall, a.nlarge)
    if a.ns == 0:   # universal: everything is 'large'
        sl = sorted(set(ss + sl)); ss = []
    if a.swap:      # class B: the conditioned ('s') class is tilt > alpha, multiplicity ns (e.g. 6), rest na (e.g. 11)
        ss, sl = sl, ss
    P('== cp2', json.dumps(vars(a)), 'norb', des.norb, 'nsites', des.nsites, 'small', len(small), 'large', len(large), 'sel', len(ss), len(sl))
    lp = ClassLP(des.Mo, a.ns, a.na)
    pos = [None, None]
    for j in ss + sl:
        F, C = grid_rows(des, rows[j], a.h)
        kind = 's' if j in ss else 'l'
        lp.add(F, kind)
        pos.extend([(j, x, y) for x, y in C])
    boxes = quarter_boxes(des.Lc, a.boxes)
    best = None
    exact = {}
    for it in range(a.iters):
        t0 = time.time()
        res = lp.solve()
        tl = time.time() - t0
        w = res['w']
        wi = int_weights(w, 1e12 / max(1e-300, float(des.Mo @ w)))
        sep = ExactSep(des, wi)
        M = sep.M
        mins, newrows = {}, []
        for j in ss + sl:
            vals = []
            for b in boxes:
                m, c, ce = sep.box_min(rows[j], b)
                if m is not None:
                    vals.append((m, c, ce))
            mins[j] = min(v[0] for v in vals)
            tgt = res['gs'] if j in ss else res['ga']
            for (m, c, ce) in vals:
                if m / M < tgt * (1 - 1e-7):
                    newrows.append((j, c, ce))
        Gs = min(mins[j] for j in ss) if ss else None
        Gl = min(mins[j] for j in sl) if sl else Gs
        Ga = min(Gs, Gl) if ss else Gl
        LB = ((a.ns * Gs if ss else 0) + a.na * Ga) / M
        rec = dict(it=it, UB=res['value'], LB=LB, gs=res['gs'] * 17, ga=res['ga'] * 17,
                   Gs=None if Gs is None else 17 * Gs / M, Gl=17 * Gl / M, new=len(newrows), rows=len(pos) - 2,
                   t_lp=round(tl, 1), t=round(time.time() - t0, 1), status=res['status'])
        P(json.dumps(rec))
        if best is None or LB > best['LB']:
            best = dict(LB=LB, UB=res['value'], it=it)
            np.savez(a.out + '_best.npz', w=w, wi=wi, LB=LB, UB=res['value'], mins=np.array([[j, mins[j]] for j in ss + sl]))
        np.savez(a.out + '_last.npz', w=w, wi=wi, LB=LB, UB=res['value'], mins=np.array([[j, mins[j]] for j in ss + sl]),
                 pos=np.array(pos[2:]), kind=np.array([k == 's' for k in lp.kind[2:]]), dual=res['row_dual'][2:])
        if not newrows:
            P('converged'); break
        for (j, c, ce) in newrows:
            F = orbit_rows_fast(des, rows[j]['theta'], float(rows[j]['B']), np.array([c]))
            lp.add(F, 's' if j in ss else 'l')
            pos.append((j, c[0], c[1]))
            exact[len(pos) - 3] = (str(ce[0]), str(ce[1]))
        json.dump(exact, open(a.out + '_exactpos.json', 'w'))
        if time.time() - t00 > a.budget_s:
            P('time budget reached'); break
        if res['value'] < a.stop_below:
            P('UB below stop threshold'); break
        if LB > a.stop_above:
            P('LB above stop threshold'); break
    P('== done', round(time.time() - t00, 1), 's; best', json.dumps(best))
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--T', default='11689/2500')
    ap.add_argument('--alpha', type=float, default=20.0)
    ap.add_argument('--ns', type=int, default=12)
    ap.add_argument('--na', type=int, default=5)
    ap.add_argument('--mode', default='split')
    ap.add_argument('--pts', type=float, default=0.0)
    ap.add_argument('--nsmall', type=int, default=24)
    ap.add_argument('--nlarge', type=int, default=24)
    ap.add_argument('--h', type=float, default=0.1)
    ap.add_argument('--iters', type=int, default=40)
    ap.add_argument('--boxes', type=int, default=3)
    ap.add_argument('--stop_below', type=float, default=-1.0)
    ap.add_argument('--swap', action='store_true')
    ap.add_argument('--stop_above', type=float, default=9.0)
    ap.add_argument('--out', required=True)
    ap.add_argument('--budget_s', type=float, default=2400)
    a = ap.parse_args()
    log = open(a.out + '.log', 'a')
    def P(*x):
        s = ' '.join(str(v) for v in x)
        print(s, flush=True); log.write(s + '\n'); log.flush()
    run(a, P)


if __name__ == '__main__':
    main()
