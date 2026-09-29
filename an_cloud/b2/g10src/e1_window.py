"""
E1 window trees (branch-and-reduce with LOCALISATION leaves), primary code path.

Window B0 = { all 17 centres within r (sup norm) of E1's, all angle offsets in [-w, w] around E1's angles }
(optionally a different half-width for the rattler 9).  Every tree node: tightening rounds under L <= U_hi
(Lemma TIGHT); a node ends as
   closed      (Farkas / empty / crossed range during tightening, or a node certificate with bound > U_hi),
   localised   (every LOCAL-E1 core square within < 1/100 of E1 on the whole tightened box), or
   split       (pair split on the root branch of the failed node tree, else angle split of the most sensitive square).
Theorem CHAIN + LOCAL-E1 Thm A: no packing in B0 has L < U (and L = U only with the core exactly at E1).
usage: e1_window.py r w [w9] [budget]
"""
import os
import sys
import json
import time
from fractions import Fraction as F
import configs
import assemble
import tighten
import window_chain
from e1_localise import e1_poses, core_deviation, CORE
assemble.Node.PARVER = 2
U = 4.675530093604551
U_hi = F(6516737830346070288263373431971037812025159, 1393796574908163946345982392040522594123776)
BASE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/g10work'
POSES = None
LOCMARGIN = 0.0099


class Bud:
    def __init__(self, n):
        self.left = n; self.evals = 0; self.closed = 0; self.localised = 0; self.open = 0; self.maxdepth = 0


def wmax(a, b):
    return [max(abs(x), abs(y)) for x, y in zip(a, b)]


def process(box, bud, choices=None, depth=0, rounds=10, max_nodes=150, log=True):
    choices = dict(choices or {})
    c, rx, ry, elo, ehi = box
    n = c.n
    bud.left -= 1; bud.evals += 1; bud.maxdepth = max(bud.maxdepth, depth)
    cert = {'kind': 'chain', 'name': 'E1-window', 'n': n, 'target': str(U_hi), 'parver': 2,
            'choices': [[i, j, [list(o) for o in grp]] for (i, j), grp in sorted(choices.items())],
            'B0': {'X': [str(v) for v in c.X], 'Y': [str(v) for v in c.Y], 't': [str(v) for v in c.t],
                   'rx': [str(v) for v in rx], 'ry': [str(v) for v in ry], 'w': [str(v) for v in wmax(elo, ehi)],
                   'elo': [str(v) for v in elo], 'ehi': [str(v) for v in ehi]},
            'steps': []}
    cur = box
    for rd in range(rounds):
        cc, rx_, ry_, elo_, ehi_ = cur
        m = tighten.measure(rx_, ry_, elo_, ehi_)
        step, nxt = tighten.tighten_round(cc, rx_, ry_, elo_, ehi_, U_hi, choices=choices)
        cert['steps'].append(step)
        if nxt is None:
            bud.closed += 1
            if log:
                print('  ' * depth + 'closed in tightening (%s) round %d' % (step['closed']['kind'], rd + 1), flush=True)
            return cert
        cur = nxt
        dev = core_deviation(cur[0], cur[1], cur[2], cur[3], cur[4], POSES)
        if dev < LOCMARGIN:
            bud.localised += 1
            cert['final'] = {'localised': {'core': CORE, 'radius': '1/100', 'reference': 'E1 exact (e1_exact.json)',
                                           'claimed_core_dev_float': dev}}
            if log:
                print('  ' * depth + 'localised round %d core dev %.5f' % (rd + 1, dev), flush=True)
            return cert
        m2 = tighten.measure(cur[1], cur[2], cur[3], cur[4])
        if (m[0] + m[1]) - (m2[0] + m2[1]) < 0.02 * (m[0] + m[1]):
            break
    # stalled: try to close with a node certificate
    cc, rx_, ry_, elo_, ehi_ = cur
    nc, cb = assemble.node_bound_tree(cc, rx_, wmax(elo_, ehi_), target=U_hi, max_nodes=max_nodes, rx=rx_, ry=ry_,
                                      elo=elo_, ehi=ehi_, choices=choices)
    if tighten.tree_status(nc, U_hi):
        bud.closed += 1
        cert['final'] = nc
        if log:
            print('  ' * depth + 'closed by node certificate', flush=True)
        return cert
    if bud.left <= 0:
        bud.open += 1
        return None
    tree = nc.get('tree', {})
    if 'branch' in tree:
        i, j = tree['branch']
        groups = window_chain.unforced_groups(cur, choices).get((i, j))
        if groups:
            if log:
                print('  ' * depth + 'pair split (%d,%d) into %d (bound-U %s, core dev %.4f)' % (
                    i, j, len(groups), (float(cb) - U) if cb is not None else None,
                    core_deviation(cc, rx_, ry_, elo_, ehi_, POSES)), flush=True)
            kids = []
            for g in groups:
                ch2 = dict(choices); ch2[(i, j)] = tuple(g)
                k = process(cur, bud, ch2, depth + 1, rounds, max_nodes, log)
                if k is None:
                    return None
                kids.append(k)
            cert['final'] = {'split_pair': [i, j], 'kids': kids}
            return cert
    s = window_chain.sensitivity(cc, cur, choices)
    i = max(range(n), key=lambda k: s[k])
    a, b = elo_[i], ehi_[i]
    mid = F(round(float((a + b) / 2) * 10 ** 12), 10 ** 12)
    if not (a < mid < b):
        mid = (a + b) / 2
    if log:
        print('  ' * depth + 'angle split sq %d at %.6f of [%.6f, %.6f] (bound-U %s, core dev %.4f)' % (
            i, float(mid), float(a), float(b), (float(cb) - U) if cb is not None else None,
            core_deviation(cc, rx_, ry_, elo_, ehi_, POSES)), flush=True)
    kids = []
    for (lo_, hi_) in ((a, mid), (mid, b)):
        e2l = list(elo_); e2h = list(ehi_)
        e2l[i] = lo_; e2h[i] = hi_
        k = process((cc, rx_, ry_, e2l, e2h), bud, choices, depth + 1, rounds, max_nodes, log)
        if k is None:
            return None
        kids.append(k)
    cert['final'] = {'split': i, 'at': str(mid), 'kids': kids}
    return cert


def main():
    global POSES
    r, w = F(sys.argv[1]), F(sys.argv[2])
    w9 = F(sys.argv[3]) if len(sys.argv) > 3 else w
    budget = int(sys.argv[4]) if len(sys.argv) > 4 else 60
    r_nc = F(sys.argv[5]) if len(sys.argv) > 5 else r      # non-core squares 2, 4, 13 (and 9) position half-width
    w_nc = F(sys.argv[6]) if len(sys.argv) > 6 else w      # non-core squares 2, 4, 13 angle half-width
    POSES = e1_poses()
    sq, L = configs.get('E1')
    cfg = assemble.Config('E1', sq, L)
    n = cfg.n
    rx = [r] * n; ry = [r] * n; elo = [-w] * n; ehi = [w] * n
    for i in (2, 4, 9, 13):
        rx[i] = r_nc; ry[i] = r_nc
    for i in (2, 4, 13):
        elo[i] = -w_nc; ehi[i] = w_nc
    elo[9] = -w9; ehi[9] = w9
    if os.environ.get('E9LO') is not None:          # asymmetric rattler range (e.g. one half of the full period)
        elo[9] = F(os.environ['E9LO']); ehi[9] = F(os.environ['E9HI'])
    bud = Bud(budget)
    t0 = time.time()
    cert = process((cfg, rx, ry, elo, ehi), bud)
    rec = {'r': str(r), 'w': str(w), 'w9': str(w9), 'r_nc': str(r_nc), 'w_nc': str(w_nc),
           'e9': [str(elo[9]), str(ehi[9])], 'ok': cert is not None, 'evals': bud.evals, 'closed': bud.closed,
           'localised': bud.localised, 'maxdepth': bud.maxdepth, 'time': time.time() - t0}
    if cert is not None:
        tag = tuple(str(v).replace('/', '_') for v in (r, w, w9))
        fn = BASE + '/certs/chain2/e1window_r%s_w%s_w9%s.json' % tag
        if os.environ.get('E9LO') is not None:
            fn = fn.replace('.json', '_e9_%s_%s.json' % (os.environ['E9LO'].replace('/', '_').replace('-', 'm'),
                                                         os.environ['E9HI'].replace('/', '_').replace('-', 'm')))
        if r_nc != r or w_nc != w:
            fn = fn.replace('.json', '_nc%s_%s.json' % (str(r_nc).replace('/', '_'), str(w_nc).replace('/', '_')))
        json.dump(cert, open(fn, 'w'))
        rec['cert'] = fn
    with open(BASE + '/logs/e1_window.jsonl', 'a') as f:
        f.write(json.dumps(rec) + '\n')
    print(json.dumps(rec), flush=True)


if __name__ == '__main__':
    main()
