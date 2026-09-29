"""
g10 box tightening under the target cut L <= T  (OBBT; primary code path).

Lemma TIGHT (see tex).  Let B be a node box (centres X_i, Y_i, half-widths rx_i, ry_i, Pythagorean reference
angles phi_i0 with |e_i| <= w_i) and T rational.  Every packing in B with L <= T satisfies the node rows R(B)
(wall rows + rows of FORCED pairs; unforced pairs are omitted, which only enlarges the polyhedron).  Hence for
every variable v and multipliers y >= 0 (Neumaier-Shcherbina, exact in Fractions):
      v >= y.b + sum_k min(r_k lo_k, r_k hi_k),   r = e_v - A^T y,   bounds of B with L in [0, T].
The proven ranges define B' with  {packings in B with L <= T}  subset of  B'.
Positions are re-centred (X', rx'); angle offsets keep the SAME Pythagorean reference and get the proven
asymmetric range [elo', ehi'] (Lemmas PAIR-LIN / PAR2 in their asymmetric form), so the parallel-pair structure
(Lemma PAR2) is kept.
Chain certificate: B0 -> B1 -> ... -> Bk plus a node certificate on Bk with target T  (or a Farkas step).
Conclusion: no packing in B0 has side L <= T.
"""
import os
for _k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
           'NUMBA_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'):
    os.environ[_k] = '1'
import copy
import json
import math
import time
from fractions import Fraction as F
import numpy as np
import highspy
import assemble
from assemble import Node

GRID = 10 ** 9      # outward rounding grid for positions
GRIDW = 10 ** 12    # outward rounding grid for angle half-widths


def floor_q(x, den):
    return F(math.floor(x * den), den)


def ceil_q(x, den):
    return F(-math.floor(-x * den), den)


def solve_lp_obj(node, rows, cost):
    """minimise sum cost[v] x_v over rows (row >= rhs) and node bounds; cost: dict var -> float"""
    lo, hi = node.bounds()
    nv = node.nv
    h = highspy.Highs()
    h.setOptionValue('output_flag', False)
    h.setOptionValue('threads', 1)
    h.setOptionValue('presolve', 'off')
    h.setOptionValue('primal_feasibility_tolerance', 1e-10)
    h.setOptionValue('dual_feasibility_tolerance', 1e-10)
    lp = highspy.HighsLp()
    lp.num_col_ = nv
    lp.num_row_ = len(rows)
    c = np.zeros(nv)
    for v, a in cost.items():
        c[v] = float(a)
    lp.col_cost_ = c
    lp.col_lower_ = np.array([float(v) for v in lo])
    lp.col_upper_ = np.array([float(v) for v in hi])
    lp.row_lower_ = np.array([float(r[1]) for r in rows])
    lp.row_upper_ = np.full(len(rows), highspy.kHighsInf)
    starts, idx, vals = [0], [], []
    for (row, rhs, tag) in rows:
        for v, q in sorted(row.items()):
            idx.append(v); vals.append(float(q))
        starts.append(len(idx))
    lp.a_matrix_.format_ = highspy.MatrixFormat.kRowwise
    lp.a_matrix_.start_ = np.array(starts, dtype=np.int32)
    lp.a_matrix_.index_ = np.array(idx, dtype=np.int32)
    lp.a_matrix_.value_ = np.array(vals)
    lp.a_matrix_.num_col_ = nv
    lp.a_matrix_.num_row_ = len(rows)
    h.passModel(lp)
    h.run()
    st = h.getModelStatus()
    if st == highspy.HighsModelStatus.kOptimal:
        sol = h.getSolution()
        return 'opt', h.getInfo().objective_function_value, list(sol.row_dual), list(sol.col_value)
    if st == highspy.HighsModelStatus.kInfeasible:
        _r = h.getDualRay()
        has, ray = _r[-2], _r[-1]
        return 'inf', None, list(ray) if has else None, None
    return str(st), None, None, None


def safe_obj(node, rows, y, cost):
    """exact lower bound of sum cost[v] x_v from multipliers y (only y > 0 used); cost values exact (Fraction)"""
    lo, hi = node.bounds()
    r = [F(0)] * node.nv
    for v, a in cost.items():
        r[v] = F(a)
    val = F(0)
    used = {}
    for (row, rhs, tag), yv in zip(rows, y):
        if not (yv > 0):
            continue
        q = F(float(yv))          # exact dyadic value of the stored float (checker reads the same number)
        if q == 0:
            continue
        used[json.dumps(list(tag))] = float(yv)
        val += q * rhs
        for v, a in row.items():
            r[v] -= q * a
    for k in range(node.nv):
        val += min(r[k] * lo[k], r[k] * hi[k])
    return val, used


def box_rows(node, choices=None):
    forced, unforced, empty = node.classify()
    choices = choices or {}
    for pr in choices:
        forced.pop(pr, None); unforced.pop(pr, None)
    rows = node.wall_rows()
    for (i, j), grp in forced.items():
        rows += node.group_rows(i, j, grp)
    for (i, j), grp in choices.items():
        rows += node.group_rows(i, j, grp)
    return forced, unforced, empty, rows


def box_record(cfg, node, forced):
    return {'X': [str(v) for v in cfg.X], 'Y': [str(v) for v in cfg.Y], 't': [str(v) for v in cfg.t],
            'rx': [str(v) for v in node.rx], 'ry': [str(v) for v in node.ry], 'w': [str(v) for v in node.w],
            'elo': [str(v) for v in node.elo], 'ehi': [str(v) for v in node.ehi],
            'forced': [[i, j, [list(o) for o in grp]] for (i, j), grp in sorted(forced.items())],
            'wall_lines': {str(i): [[str(a), str(b)] for (a, b) in L] for i, L in node.WLINES.items()},
            'H_lines': {'%d,%d' % k: [[str(a), str(b)] for (a, b) in L]
                        for k, L in getattr(node, 'HLINES', {}).items()}}


def tighten_round(cfg, rx, ry, elo, ehi, T, only=None, choices=None):
    """one OBBT round on the box; returns (step_record, new_box or None if closed);
    new_box = (cfg', rx', ry', elo', ehi')"""
    n = cfg.n
    w = [max(abs(a), abs(b)) for a, b in zip(elo, ehi)]
    node = Node(cfg, rx, w, Lmax=T, rx=rx, ry=ry, elo=elo, ehi=ehi)
    forced, unforced, empty, rows = box_rows(node, choices)
    step = {'nforced': len(forced), 'nunforced': len(unforced)}
    if empty:
        step.update(box_record(cfg, node, forced))
        step['closed'] = {'kind': 'empty', 'pair': list(empty[0])}
        return step, None
    lo, hi = node.bounds()
    tights = []
    newlo, newhi = list(lo), list(hi)
    vars_ = [v for i in range(n) for v in (node.ix(i), node.iy(i), node.ie(i))]
    if only is not None:
        vars_ = [v for v in vars_ if v in only]
    for v in vars_:
        for sense in (1, -1):
            st, val, y, x = solve_lp_obj(node, rows, {v: sense})
            if st == 'inf':
                fb = assemble.exact_bound(node, rows, y, farkas=True) if y is not None else None
                if fb is not None and fb > 0:
                    # store the certifying sign's multipliers
                    best = None
                    for sgn in (1, -1):
                        yy = [max(0.0, sgn * float(u)) for u in y]
                        rr = [F(0)] * node.nv
                        vv = F(0)
                        mult = {}
                        for (row, rhs, tag), u in zip(rows, yy):
                            if u <= 0:
                                continue
                            q = F(float(u))
                            mult[json.dumps(list(tag))] = float(u)
                            vv += q * rhs
                            for kk, a in row.items():
                                rr[kk] -= q * a
                        for kk in range(node.nv):
                            vv += min(rr[kk] * lo[kk], rr[kk] * hi[kk])
                        if best is None or vv > best[0]:
                            best = (vv, mult)
                    step.update(box_record(cfg, node, forced))
                    step['closed'] = {'kind': 'farkas', 'mult': best[1], 'value': str(best[0])}
                    return step, None
                continue
            if st != 'opt':
                continue
            sb, used = safe_obj(node, rows, y, {v: sense})
            if sense == 1:
                if sb > newlo[v]:
                    newlo[v] = sb
                    tights.append({'var': v, 'sense': 1, 'bound': str(sb), 'mult': used})
            else:
                if -sb < newhi[v]:
                    newhi[v] = -sb
                    tights.append({'var': v, 'sense': -1, 'bound': str(sb), 'mult': used})
    step.update(box_record(cfg, node, forced))
    step['tight'] = tights
    # proven-empty range => closed
    for v in range(node.nv):
        if newlo[v] > newhi[v]:
            step['closed'] = {'kind': 'crossed', 'var': v}
            return step, None
    # new box
    X2, Y2, rx2, ry2, elo2, ehi2 = [], [], [], [], [], []
    for i in range(n):
        a, b = newlo[node.ix(i)], newhi[node.ix(i)]
        a2, b2 = floor_q(a, GRID), ceil_q(b, GRID)
        a2, b2 = max(a2, lo[node.ix(i)]), min(b2, hi[node.ix(i)])
        X2.append((a2 + b2) / 2); rx2.append((b2 - a2) / 2)
        a, b = newlo[node.iy(i)], newhi[node.iy(i)]
        a2, b2 = floor_q(a, GRID), ceil_q(b, GRID)
        a2, b2 = max(a2, lo[node.iy(i)]), min(b2, hi[node.iy(i)])
        Y2.append((a2 + b2) / 2); ry2.append((b2 - a2) / 2)
        a, b = newlo[node.ie(i)], newhi[node.ie(i)]
        a2, b2 = max(floor_q(a, GRIDW), lo[node.ie(i)]), min(ceil_q(b, GRIDW), hi[node.ie(i)])
        elo2.append(a2); ehi2.append(b2)
    w2 = [max(abs(a), abs(b)) for a, b in zip(elo2, ehi2)]
    cfg2 = copy.copy(cfg)
    cfg2.X = X2; cfg2.Y = Y2
    step['next'] = {'X': [str(v) for v in X2], 'Y': [str(v) for v in Y2], 't': [str(v) for v in cfg.t],
                    'rx': [str(v) for v in rx2], 'ry': [str(v) for v in ry2], 'w': [str(v) for v in w2],
                    'elo': [str(v) for v in elo2], 'ehi': [str(v) for v in ehi2]}
    return step, (cfg2, rx2, ry2, elo2, ehi2)


def measure(rx, ry, elo, ehi):
    return float(sum(rx) + sum(ry)), float(sum(b - a for a, b in zip(elo, ehi)) / 2)


def tree_status(nc, T):
    """True iff the node certificate closes: every leaf opt with exact bound > T, or inf with Farkas value > 0"""
    tr = nc.get('tree')
    if tr is None:
        return False
    if tr.get('leaf') == 'empty':
        return True
    ok = [True]

    def walk(nd):
        if 'leaf' in nd:
            if nd['leaf'] == 'opt':
                if not (F(nd['bound']) > T):
                    ok[0] = False
            elif nd['leaf'] == 'inf':
                fv = nd.get('farkas_value')
                if fv is None or not (F(fv) > 0):
                    ok[0] = False
            else:
                ok[0] = False
            return
        for kid in nd['kids']:
            walk(kid['sub'])
    walk(tr)
    return ok[0]


def chain_certify(cfg, r, w, T, rounds=10, max_nodes=200, log=False, try_every=1, min_shrink=0.02,
                  elo=None, ehi=None, rx=None, ry=None, choices=None):
    """returns dict(ok, cert, hist, last_box).  cert = {'kind':'chain', B0, steps, final}.
    Box: centres cfg.X, cfg.Y, half-widths rx, ry (default r), angle offsets [elo, ehi] (default [-w, w])."""
    n = cfg.n
    if rx is None:
        rx = [F(r)] * n if not isinstance(r, (list, tuple)) else [F(v) for v in r]
    if ry is None:
        ry = list(rx)
    if elo is None:
        ww = [F(w)] * n if not isinstance(w, (list, tuple)) else [F(v) for v in w]
        elo = [-v for v in ww]; ehi = list(ww)
    elo = [F(v) for v in elo]; ehi = [F(v) for v in ehi]
    wmax = lambda a, b: [max(abs(x), abs(y)) for x, y in zip(a, b)]
    choices = dict(choices or {})
    cert = {'kind': 'chain', 'name': cfg.name, 'n': n, 'target': str(T), 'parver': Node.PARVER,
            'choices': [[i, j, [list(o) for o in grp]] for (i, j), grp in sorted(choices.items())],
            'B0': {'X': [str(v) for v in cfg.X], 'Y': [str(v) for v in cfg.Y], 't': [str(v) for v in cfg.t],
                   'rx': [str(v) for v in rx], 'ry': [str(v) for v in ry], 'w': [str(v) for v in wmax(elo, ehi)],
                   'elo': [str(v) for v in elo], 'ehi': [str(v) for v in ehi]},
            'steps': []}
    hist = []
    t0 = time.time()
    cur = (cfg, rx, ry, elo, ehi)
    last_tree = [None]

    def attempt(cur, rd, stalled=False):
        c, rx_, ry_, elo_, ehi_ = cur
        m = measure(rx_, ry_, elo_, ehi_)
        nc, cb = assemble.node_bound_tree(c, rx_, wmax(elo_, ehi_), target=T, max_nodes=max_nodes, rx=rx_, ry=ry_,
                                          elo=elo_, ehi=ehi_, choices=choices)
        last_tree[0] = nc
        h = {'round': rd, 'pos_sum': m[0], 'w_sum': m[1], 'bound': float(cb) if cb is not None else None,
             'nodes': nc.get('stats', {}).get('nodes'), 'time': time.time() - t0}
        if stalled:
            h['stalled'] = True
        hist.append(h)
        if log:
            print('round', rd, 'pos_sum %.5f w_sum %.5f' % m, 'bound-T',
                  (float(cb) - float(T)) if cb is not None else 'inf', 'nodes', h['nodes'],
                  round(time.time() - t0, 1), flush=True)
        return nc, tree_status(nc, T)

    for rd in range(rounds + 1):
        c, rx_, ry_, elo_, ehi_ = cur
        m = measure(rx_, ry_, elo_, ehi_)
        if rd % try_every == 0 or rd == rounds:
            nc, ok = attempt(cur, rd)
            if ok:
                cert['final'] = nc
                return {'ok': True, 'cert': cert, 'hist': hist, 'rounds': rd, 'time': time.time() - t0,
                        'last_box': cur}
        if rd == rounds:
            break
        step, nxt = tighten_round(c, rx_, ry_, elo_, ehi_, T, choices=choices)
        cert['steps'].append(step)
        if nxt is None:
            if log:
                print('closed in tightening:', step['closed']['kind'], flush=True)
            return {'ok': True, 'cert': cert, 'hist': hist, 'rounds': rd + 1, 'time': time.time() - t0,
                    'last_box': None}
        m2 = measure(nxt[1], nxt[2], nxt[3], nxt[4])
        cur = nxt
        if (m[0] + m[1]) - (m2[0] + m2[1]) < min_shrink * (m[0] + m[1]):
            nc, ok = attempt(cur, rd + 1, stalled=True)
            if ok:
                cert['final'] = nc
                return {'ok': True, 'cert': cert, 'hist': hist, 'rounds': rd + 1, 'time': time.time() - t0,
                        'last_box': cur}
            return {'ok': False, 'cert': None, 'partial': cert, 'hist': hist, 'rounds': rd + 1,
                    'time': time.time() - t0, 'last_box': cur, 'last_tree': last_tree[0]}
    return {'ok': False, 'cert': None, 'partial': cert, 'hist': hist, 'rounds': rounds, 'time': time.time() - t0,
            'last_box': cur, 'last_tree': last_tree[0]}
