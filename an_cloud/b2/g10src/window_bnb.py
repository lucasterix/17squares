"""
Adaptive angle branching: certify a WINDOW (positions +-r, all angles +-W around a basin) by splitting angle
intervals of single squares until every sub-box has an exact node bound > U (or the budget is exhausted).
Each sub-box is an ordinary node box (Pythagorean reference angles; child half-width w/2 + 1e-10 so that the
two children cover the parent; coverage re-proved with arb).  Output: leaves with their certificates' bounds.
"""
import os
for _k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMBA_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'):
    os.environ[_k] = '1'
import sys
import copy
import json
import math
import time
from fractions import Fraction as F
from flint import arb, fmpq
import configs
import assemble
from ratgeom import pyth, fq
assemble.Node.PARVER = int(os.environ.get('PARVER', '1'))

U_hi = F(6516737830346070288263373431971037812025159, 1393796574908163946345982392040522594123776)
EPSW = F(1, 10 ** 10)


def child_cfg(cfg, i, t_new):
    c = copy.copy(cfg)
    c.t = list(cfg.t); c.cs = list(cfg.cs); c.phi0 = list(cfg.phi0)
    c.t[i] = t_new; c.cs[i] = pyth(t_new); c.phi0[i] = 2 * math.atan(float(t_new))
    return c


def split(cfg, w, i):
    """two children of square i's angle interval; returns [(cfg, w_list), ...] with coverage proof"""
    t0 = cfg.t[i]
    phi0 = 2 * arb(fq(t0)).atan()
    wi = w[i]
    kids = []
    for sg in (-1, 1):
        target = 2 * math.atan(float(t0)) + sg * float(wi) / 2
        tn = F(round(math.tan(target / 2) * 10 ** 13), 10 ** 13)
        phin = 2 * arb(fq(tn)).atan()
        err = abs(phin - (phi0 + sg * arb(fq(wi)) / 2))
        assert err.upper() < fmpq(1, 10 ** 10), 'coverage error too large'
        w2 = list(w); w2[i] = wi / 2 + EPSW
        kids.append((child_cfg(cfg, i, tn), w2))
    return kids


def sensitivity(node, rows, y):
    """dual-weighted angle sensitivity per square: sum_rows y * |coef(e_i)| * w_i"""
    n = node.cfg.n
    s = [0.0] * n
    for (row, rhs, tag), v in zip(rows, y):
        if v <= 0:
            continue
        for var, a in row.items():
            if 2 * n <= var < 3 * n:
                i = var - 2 * n
                s[i] += v * abs(float(a)) * float(node.w[i])
    return s


def solve_node(cfg, r, w, max_nodes=200):
    """node bound + sensitivity of the best leaf (root LP)"""
    node = assemble.Node(cfg, r, w)
    forced, unforced, empty = node.classify()
    if empty:
        return float('inf'), None, {'empty': True}
    rows = node.wall_rows()
    for (i, j), grp in forced.items():
        rows += node.group_rows(i, j, grp)
    st, val, y, x = assemble.solve_lp(node, rows)
    sens = sensitivity(node, rows, y) if st == 'opt' else None
    res = assemble.node_bound(cfg, r, w, target=U_hi, max_nodes=max_nodes)
    b = res['bound']
    ok = res.get('ok', False)
    return (float(b) if (b is not None and not isinstance(b, str)) else float('inf')), sens, \
        {'exact_gt_U': (b is not None and not isinstance(b, str) and b > U_hi and ok), 'nodes': res.get('nodes')}


def window(name, r, W, budget=400, log=None):
    sq, L = configs.get(name)
    cfg = assemble.Config(name, sq, L)
    n = cfg.n
    stack = [(cfg, [F(W)] * n, 0)]
    closed, openleaves, evals = 0, [], 0
    t0 = time.time()
    worst = None
    while stack:
        c, w, depth = stack.pop()
        b, sens, info = solve_node(c, F(r), w)
        evals += 1
        if info.get('exact_gt_U'):
            closed += 1
            continue
        if evals >= budget or sens is None:
            openleaves.append((b, depth))
            continue
        i = max(range(n), key=lambda k: sens[k])
        for kid in split(c, w, i):
            stack.append((kid[0], kid[1], depth + 1))
        if log and evals % 20 == 0:
            print('evals', evals, 'closed', closed, 'stack', len(stack), 'last b-U', b - 4.675530093604551,
                  'split', i, round(time.time() - t0, 1), flush=True)
    return {'name': name, 'r': str(r), 'W': str(W), 'evals': evals, 'closed': closed,
            'open': len(openleaves) + len(stack), 'complete': (not openleaves and not stack),
            'time': time.time() - t0,
            'min_open_bound_minus_U': (min(b for b, d in openleaves) - 4.675530093604551) if openleaves else None}


if __name__ == '__main__':
    name, r, W = sys.argv[1], F(sys.argv[2]), F(sys.argv[3])
    budget = int(sys.argv[4]) if len(sys.argv) > 4 else 400
    res = window(name, r, W, budget, log=True)
    print(json.dumps(res))
    with open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/g10work/logs/window.jsonl', 'a') as f:
        f.write(json.dumps(res) + '\n')
