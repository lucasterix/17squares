"""
Branch-and-reduce certification of a WINDOW box (positions X +- r, angle offsets [-W, W] around the fixed
Pythagorean references of a basin).  Tree node = chain (tightening under L <= T + node LP).  If the chain does
not close, the TIGHTENED box is split at the rational midpoint of one square's angle range (children partition it
exactly; references unchanged, so the parallel structure is kept) and both children are processed recursively.
Validity: the chain steps prove {packings in B with L <= T} subset of B_k; the children cover B_k.
Certificate = chain certificate whose 'final' is a node certificate or {'split': i, 'at': q, 'kids': [c1, c2]}.
usage: window_chain.py NAME r W [budget] [out.jsonl]
"""
import os
import sys
import json
import time
from fractions import Fraction as F
import configs
import assemble
import tighten
assemble.Node.PARVER = 2
U = 4.675530093604551
U_hi = F(6516737830346070288263373431971037812025159, 1393796574908163946345982392040522594123776)
BASE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/g10work'


def sensitivity(cfg, box, choices=None):
    """dual-weighted angle sensitivity of the root LP (min L) on the box: s_i = sum_rows y |a_{e_i}| (ehi-elo)"""
    _, rx, ry, elo, ehi = box
    w = [max(abs(a), abs(b)) for a, b in zip(elo, ehi)]
    node = assemble.Node(cfg, rx, w, rx=rx, ry=ry, elo=elo, ehi=ehi)
    forced, unforced, empty, rows = tighten.box_rows(node, choices)
    st, val, y, x = assemble.solve_lp(node, rows)
    n = cfg.n
    s = [0.0] * n
    if st != 'opt':
        return [float(b - a) for a, b in zip(elo, ehi)]
    for (row, rhs, tag), v in zip(rows, y):
        if v <= 0:
            continue
        for var, a in row.items():
            if 2 * n <= var < 3 * n:
                i = var - 2 * n
                s[i] += v * abs(float(a)) * float(ehi[i] - elo[i])
    return s


class Budget:
    def __init__(self, n):
        self.left = n
        self.evals = 0
        self.closed = 0
        self.min_open = None


def unforced_groups(box, choices):
    c, rx, ry, elo, ehi = box
    w = [max(abs(a), abs(b)) for a, b in zip(elo, ehi)]
    node = assemble.Node(c, rx, w, rx=rx, ry=ry, elo=elo, ehi=ehi)
    forced, unforced, empty = node.classify()
    return unforced


def solve(cfg, box, T, bud, depth=0, rounds=8, max_nodes=150, log=False, choices=None, pair_split=True):
    """returns chain certificate (dict) or None"""
    choices = dict(choices or {})
    c, rx, ry, elo, ehi = box
    bud.left -= 1; bud.evals += 1
    res = tighten.chain_certify(c, None, None, T, rounds=rounds, max_nodes=max_nodes, elo=elo, ehi=ehi, rx=rx, ry=ry,
                                choices=choices)
    if res['ok']:
        bud.closed += 1
        if log:
            print('  ' * depth + 'closed depth %d rounds %d' % (depth, res['rounds']), flush=True)
        return res['cert']
    last = res['hist'][-1]['bound'] if res['hist'] else None
    if bud.left <= 0:
        if last is not None:
            bud.min_open = last if bud.min_open is None else min(bud.min_open, last)
        return None
    cert = res['partial']
    lb = res['last_box']
    tr = res.get('last_tree') or {}
    tree = tr.get('tree', {})
    if pair_split and 'branch' in tree:
        i, j = tree['branch']
        groups = unforced_groups(lb, choices).get((i, j))
        if groups:
            if log:
                print('  ' * depth + 'pair split (%d,%d) into %d groups (last bound-U %s)' % (
                    i, j, len(groups), (last - U) if last is not None else None), flush=True)
            kids = []
            for g in groups:
                ch2 = dict(choices); ch2[(i, j)] = tuple(g)
                kc = solve(cfg, lb, T, bud, depth + 1, rounds, max_nodes, log, ch2, pair_split)
                if kc is None:
                    return None
                kids.append(kc)
            cert['final'] = {'split_pair': [i, j], 'kids': kids}
            return cert
    s = sensitivity(lb[0], lb, choices)
    i = max(range(cfg.n), key=lambda k: s[k])
    a, b = lb[3][i], lb[4][i]
    mid = F(round(float((a + b) / 2) * 10 ** 12), 10 ** 12)
    if not (a < mid < b):
        mid = (a + b) / 2
    if log:
        print('  ' * depth + 'split sq %d at %.6f [%.6f, %.6f] (last bound-U %s)' % (
            i, float(mid), float(a), float(b), (last - U) if last is not None else None), flush=True)
    kids = []
    for (lo_, hi_) in ((a, mid), (mid, b)):
        elo2 = list(lb[3]); ehi2 = list(lb[4])
        elo2[i] = lo_; ehi2[i] = hi_
        kc = solve(cfg, (lb[0], lb[1], lb[2], elo2, ehi2), T, bud, depth + 1, rounds, max_nodes, log, choices,
                   pair_split)
        if kc is None:
            return None
        kids.append(kc)
    cert['final'] = {'split': i, 'at': str(mid), 'kids': kids}
    return cert


def window(name, r, W, budget=60, log=True):
    sq, L = configs.get(name)
    cfg = assemble.Config(name, sq, L)
    n = cfg.n
    box = (cfg, [F(r)] * n, [F(r)] * n, [-F(W)] * n, [F(W)] * n)
    bud = Budget(budget)
    t0 = time.time()
    cert = solve(cfg, box, U_hi, bud, log=log)
    return cert, {'name': name, 'r': str(r), 'W': str(W), 'ok': cert is not None, 'evals': bud.evals,
                  'closed_leaves': bud.closed, 'time': time.time() - t0,
                  'min_open_bound_minus_U': (bud.min_open - U) if bud.min_open is not None else None}


if __name__ == '__main__':
    name, r, W = sys.argv[1], F(sys.argv[2]), F(sys.argv[3])
    budget = int(sys.argv[4]) if len(sys.argv) > 4 else 60
    out = sys.argv[5] if len(sys.argv) > 5 else BASE + '/logs/window2.jsonl'
    cert, rec = window(name, r, W, budget)
    if cert is not None:
        fn = BASE + '/certs/chain2/window_%s_r%s_W%s.json' % (name, str(r).replace('/', '_'), str(W).replace('/', '_'))
        json.dump(cert, open(fn, 'w'))
        rec['cert'] = fn
    print(json.dumps(rec))
    with open(out, 'a') as f:
        f.write(json.dumps(rec) + '\n')
