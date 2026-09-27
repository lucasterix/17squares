"""B-g1 window trees: certify the FULL angle box (+-w for all 17 squares, centres +-r around the scaled record) by
binary angle splits (g10 window_bnb.split: Pythagorean child references, child half-width w/2 + 1e-10, coverage
asserted with arb) and a g10 tightening chain (tighten.chain_certify) on every leaf.  DFS, stops at the first leaf
that cannot be closed within the depth/attempt budget.  Every leaf certificate is a standalone chain certificate
(checked later by the independent checker); the tree file records the split structure for the coverage check.
usage: g10tree.py <k_list comma> <r> <w> <maxdepth> <budget> <out.jsonl>"""
import sys, os, json, time
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE + '/g10src')
import numpy as np
import window_bnb
import assemble, tighten
assemble.Node.PARVER = 2          # window_bnb resets PARVER from the environment; g10bg1 used 2
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le7-transit'
U = 4.675530093604551
U_hi = F(6516737830346070288263373431971037812025159, 1393796574908163946345982392040522594123776)
KS = [int(v) for v in sys.argv[1].split(',')]
R, W, MAXD, BUDGET, OUT = F(sys.argv[2]), F(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
CD = ME + '/certs/tree'
os.makedirs(CD, exist_ok=True)
d = np.load(ME + '/data/transit663.npz')
n = 17


def root_cfg(k):
    Xr = d['X'][k]
    x, y, t = Xr[:, 0].copy(), Xr[:, 1].copy(), Xr[:, 2].copy()
    h = 0.5 * (np.abs(np.cos(t)) + np.abs(np.sin(t)))
    x -= (x - h).min(); y -= (y - h).min()
    L0 = max((x + h).max(), (y + h).max())
    s = U / L0
    sq = [(float(x[i] * s), float(y[i] * s), float(t[i])) for i in range(n)]
    return assemble.Config('T%d' % k, sq, L0), L0


def root_sens(cfg, w):
    node = assemble.Node(cfg, R, w)
    forced, unforced, empty = node.classify()
    if empty:
        return None
    rows = node.wall_rows()
    for (i, j), grp in forced.items():
        rows += node.group_rows(i, j, grp)
    st, val, yv, xv = assemble.solve_lp(node, rows)
    return window_bnb.sensitivity(node, rows, yv) if st == 'opt' else None


for k in KS:
    t0 = time.process_time()
    cfg, L0 = root_cfg(k)
    state = dict(attempts=0, leaves=[], nodes=[])

    def rec(c, wl, depth, path):
        if state['attempts'] >= BUDGET:
            return False
        if depth == 0 and os.environ.get('SKIPROOT', '1') == '1':
            res = {'ok': False}          # root chain already failed in g10bg1 (runs/g10bg1.jsonl)
        else:
            state['attempts'] += 1
            res = tighten.chain_certify(c, R, wl, U_hi, rounds=10, max_nodes=150, log=False)
        nid = len(state['nodes'])
        state['nodes'].append(dict(path=path, t=[str(v) for v in c.t], w=[str(v) for v in wl], ok=bool(res['ok'])))
        if res['ok']:
            fn = CD + '/T%d_w%s_%s.json' % (k, str(W).replace('/', '_'), ''.join('%d%s' % (i, 'ab'[b]) for i, b in path) or 'root')
            json.dump(res['cert'], open(fn, 'w'))
            state['leaves'].append(dict(path=path, cert=fn))
            return True
        if depth >= MAXD:
            return False
        sens = root_sens(c, wl)
        if sens is None:
            return False
        i = max(range(n), key=lambda q: sens[q])
        kids = window_bnb.split(c, wl, i)
        state['nodes'][nid]['split'] = i
        for b, (kc, kw) in enumerate(kids):
            if not rec(kc, kw, depth + 1, path + [(i, b)]):
                return False
        return True

    ok = rec(cfg, [W] * n, 0, [])
    row = dict(k=k, L0=L0, r=str(R), w=str(W), ok=ok, attempts=state['attempts'], leaves=len(state['leaves']),
               nodes=state['nodes'], leaf_certs=[l['cert'] for l in state['leaves']], cpu=time.process_time() - t0)
    with open(OUT, 'a') as f:
        f.write(json.dumps(row) + '\n')
