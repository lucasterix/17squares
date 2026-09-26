# tuple_lp.py -- g9: per-TUPLE optimal charge (how much localisation does the charge method need?).  FLOAT tool
# with an EXACT lower bound.
#
# Node = 17 squares, each with a closed centre box Z_P and an orientation set (in the fixed normal form:
# phi mod 90 in [0,45]; squares with phi mod 90 > 45 are reflected by sigma(x,y)=(y,x)).  For a bundle w:
#   value(w) = sum_P min_{I in orient(P)} min_{c in Z_P cap env_I} F_w(core_I(c))  /  M_w .
# By the localised test (tex/localized_charge.tex) value(w) <= 1 for every node that contains a packing in [0,T]^2.
# LP: max sum_P c_P  s.t.  F(x) w >= c_P (sampled x, I),  Mo.w = 1,  w >= 0, cutting planes from EXACT minima.
#   UB = LP value on the current rows (upper bound for this design given the rows; FLOAT)
#   LB = exact value(w) of the rounded integer weights (exact integer arithmetic; > 1 means the node is killed)
# Sources: E1 (control: every node containing E1 must give LB <= 1), KKT basins, catalogue entries; basins at
# L > T are mapped affinely [1/2, L-1/2] -> [1/2, T-1/2] (NOT packings at T).
import sys, os, json, time, math, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from fractions import Fraction as Fr
import highspy
from lpopt import build_design
from common import T_U, T_U2, chain, CLASSES, edges
from exact import ExactCells
from stats import e1_poses, basins, catalogue

INF = highspy.kHighsInf


def normal_form(x, y, ph):
    d = math.degrees(ph) % 90.0
    if d <= 45.0:
        return x, y, d
    return y, x, 90.0 - d


def node_of(sq, Lsrc, T, loc, orient, rows):
    """sq: list of (x,y,phi_rad) in [0,Lsrc]^2.  loc: 'cell:n' | 'box:s'.  orient: 'class' | 'int' | 'win:deg'."""
    s = (float(T) - 1) / (float(Lsrc) - 1)
    degs = [(r['lo_deg'], r['hi_deg']) for r in rows]
    node = []
    for (x, y, ph) in sq:
        X = 0.5 + (x - 0.5) * s; Y = 0.5 + (y - 0.5) * s
        X, Y, d = normal_form(X, Y, ph)
        if loc.startswith('cell:'):
            n = int(loc.split(':')[1])
            E = edges(T, n)
            h = (float(T) - 1) / n
            i = min(n - 1, max(0, int((X - 0.5) // h))); j = min(n - 1, max(0, int((Y - 0.5) // h)))
            box = (E[i], E[i + 1], E[j], E[j + 1])
        else:
            sz = float(loc.split(':')[1])
            q = lambda v: Fr(v).limit_denominator(10 ** 6)
            box = (q(X - sz / 2), q(X + sz / 2), q(Y - sz / 2), q(Y + sz / 2))
        if orient == 'class':
            c = next(k for k, (nm, lo, hi) in enumerate(CLASSES) if lo <= d <= hi)
            lo, hi = CLASSES[c][1], CLASSES[c][2]
        elif orient == 'int':
            lo = hi = d
        else:
            w = float(orient.split(':')[1])
            lo, hi = max(0.0, d - w), min(45.0, d + w)
        Is = [k for k, (a, b) in enumerate(degs) if b >= lo - 1e-12 and a <= hi + 1e-12]
        node.append(dict(box=box, Is=Is, centre=(X, Y), deg=d))
    return node


def grid(box, r, T, g):
    x0, x1, y0, y1 = [float(v) for v in box]
    rr = float(r) + 1e-9
    x0 = max(x0, rr); y0 = max(y0, rr); x1 = min(x1, float(T) - rr); y1 = min(y1, float(T) - rr)
    if not (x0 < x1 and y0 < y1):
        return np.zeros((0, 2))
    xs = np.linspace(x0, x1, g); ys = np.linspace(y0, y1, g)
    return np.array([[a, b] for a in xs for b in ys])


def solve_node(des, node, rows, T, P, iters=40, nsamp=6, g=3, tol=1e-7, scale=1e12, budget_s=600):
    t00 = time.time()
    n = des.norb
    m = len(node)
    h = highspy.Highs()
    h.setOptionValue('output_flag', False)
    h.setOptionValue('threads', 1)
    h.addVars(n + m, np.concatenate([np.zeros(n), np.full(m, -INF)]), np.full(n + m, INF))
    h.changeColsCost(n + m, np.arange(n + m, dtype=np.int32), np.concatenate([np.zeros(n), np.ones(m)]))
    h.changeObjectiveSense(highspy.ObjSense.kMaximize)
    nz = np.nonzero(des.Mo)[0]
    h.addRow(1.0, 1.0, len(nz), nz.astype(np.int32), des.Mo[nz].astype(float))
    nrows = [0]

    def add(F, p):
        starts, idx, val = [], [], []
        for r in np.atleast_2d(F):
            nzr = np.nonzero(r)[0]
            starts.append(len(idx)); idx.extend(nzr.tolist() + [n + p]); val.extend(r[nzr].tolist() + [-1.0])
        k = len(starts)
        if k:
            h.addRows(k, np.zeros(k), np.full(k, INF), len(idx), np.array(starts, np.int32), np.array(idx, np.int32),
                      np.array(val, float))
            nrows[0] += k
    # initial rows: sampled intervals per square
    active = {}
    for p, sq in enumerate(node):
        Is = sq['Is']
        pick = sorted({Is[int(round(i * (len(Is) - 1) / max(1, nsamp - 1)))] for i in range(min(nsamp, len(Is)))})
        active[p] = set(pick)
        for I in pick:
            C = grid(sq['box'], rows[I]['r'], T, g)
            if len(C):
                add(des.rows(rows[I]['theta'], float(rows[I]['B']), C), p)
    allI = sorted({I for sq in node for I in sq['Is']})
    by_I = {I: [p for p, sq in enumerate(node) if I in sq['Is']] for I in allI}
    best = None
    need_full = False
    it = 0
    while True:
        h.run()
        sol = h.getSolution()
        x = np.array(sol.col_value)
        w = np.maximum(x[:n], 0)
        cvals = x[n:]
        UB = float(np.sum(cvals))
        wi = np.floor(w * scale / float(des.Mo @ w)).astype(np.int64)
        ex = ExactCells(des, wi)
        M = ex.M
        exact = [None] * m
        viol = []
        per_p_arg = [None] * m
        Iset = allI if need_full else sorted({I for p in active for I in active[p]})
        for I in Iset:
            ps = [p for p in by_I[I] if need_full or I in active[p]]
            if not ps:
                continue
            mins, pts = ex.cell_mins(rows[I], [node[p]['box'] for p in ps])
            for p, v, pt in zip(ps, mins, pts):
                if v is None:
                    continue
                if exact[p] is None or v < exact[p]:
                    exact[p] = v
                    per_p_arg[p] = (I, pt)
                if v / M < cvals[p] - tol:
                    viol.append((p, I, pt))
        LBsum = sum(v for v in exact if v is not None)
        LB = LBsum / M
        timeout = it >= iters or time.time() - t00 > budget_s
        P(json.dumps(dict(it=it, UB=round(UB, 6), LB=round(LB, 6), full=need_full, viol=len(viol), rows=nrows[0],
                          t=round(time.time() - t00, 1))))
        if need_full:
            # exact value of the rounded weights over ALL intervals of every square (certified by exact arithmetic)
            best = dict(UB=UB, LB_exact_all=LB, LBsum=int(LBsum), M=int(M),
                        per_square_rel17=[None if v is None else round(17 * v / M, 4) for v in exact],
                        argmin=[None if q is None else [q[0], [float(q[1][0]), float(q[1][1])]] for q in per_p_arg],
                        iters=it, killed=bool(LBsum > M), wi_nnz=int((wi > 0).sum()), converged=not viol)
            if not viol or timeout:
                break
            need_full = False
        elif not viol or timeout:
            need_full = True
            it += 1
            continue
        for (p, I, pt) in viol:
            add(des.rows(rows[I]['theta'], float(rows[I]['B']), np.array([[float(pt[0]), float(pt[1])]])), p)
            active[p].add(I)
        it += 1
    best['t'] = round(time.time() - t00, 1)
    best['wi'] = None
    return best, wi


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--T', default='U', choices=['U', 'U2'])
    ap.add_argument('--hlat', type=float, default=0.1)
    ap.add_argument('--src', nargs='+', default=['E1', 'basin:1', 'basin:4'])
    ap.add_argument('--loc', nargs='+', default=['cell:6', 'cell:16', 'box:0.1'])
    ap.add_argument('--orient', nargs='+', default=['class', 'int'])
    ap.add_argument('--iters', type=int, default=40)
    ap.add_argument('--budget_s', type=float, default=400)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    T = T_U if a.T == 'U' else T_U2
    des, wK, nK, added = build_design(T, a.hlat)
    rows = chain()
    e1, Ue1 = e1_poses()
    bas = sorted(basins(), key=lambda b: b[0])
    cat = sorted(catalogue(), key=lambda b: b[0])
    log = open(a.out + '.log', 'a')

    def P(*x):
        s = ' '.join(str(v) for v in x)
        print(s, flush=True); log.write(s + '\n'); log.flush()
    res = []
    for src in a.src:
        if src == 'E1':
            Ls, sq = Ue1, e1
        elif src.startswith('basin:'):
            Ls, sq = bas[int(src.split(':')[1])]
        else:
            Ls, sq = cat[int(src.split(':')[1])]
        for loc in a.loc:
            for orient in a.orient:
                node = node_of(sq, Ls, T, loc, orient, rows)
                P('== node', src, 'L=%.6f' % Ls, loc, orient, 'nI', len({I for s_ in node for I in s_['Is']}))
                best, wi = solve_node(des, node, rows, T, P, iters=a.iters, budget_s=a.budget_s)
                best.update(src=src, Lsrc=Ls, loc=loc, orient=orient, T=str(T))
                P('RESULT', json.dumps({k: best[k] for k in ['src', 'Lsrc', 'loc', 'orient', 'UB', 'LB_exact_all', 'killed', 't']}))
                res.append(best)
                json.dump(res, open(a.out + '.json', 'w'))


if __name__ == '__main__':
    main()
