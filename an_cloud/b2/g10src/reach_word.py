"""WORD-FIXED reach (attempt 3; FLOAT study, certificates are CONDITIONAL on the word and are not exported).
For a scaled basin reference B<k>s and a box (centres +-r, angles +-w), every pair that is UNFORCED on the root box
(several separating options possible) is fixed to the option group that contains the basin's best separating option
(largest reference margin).  Then one tightening chain is run with these choices (single LP per node, no branching).
w*_word = largest w on the grid for which the chain closes.  Compare with the unconditional w* (reach_scan2.py):
the difference is the part of the reach that is lost to pair-option (word) ambiguity.
usage: reach_word.py K1,K2,... r out.jsonl"""
import sys
import os
import json
import time
import math
from fractions import Fraction as F
import configs
import assemble
import tighten
assemble.Node.PARVER = 2
U = 4.675530093604551
U_hi = F(6516737830346070288263373431971037812025159, 1393796574908163946345982392040522594123776)
GRID = [F(1, 100), F(1, 50), F(1, 30), F(1, 20), F(1, 12), F(1, 8), F(1, 5), F(1, 3), F(1, 2)]


def word_choices(cfg, r, w):
    n = cfg.n
    rx = [F(r)] * n
    node = assemble.Node(cfg, rx, [F(w)] * n, rx=rx, ry=list(rx), elo=[-F(w)] * n, ehi=[F(w)] * n)
    forced, unforced, empty = node.classify()
    ch = {}
    for (i, j), groups in unforced.items():
        best = max(assemble.options(i, j), key=lambda o: cfg.ref_margin(i, j, *o))
        g = None
        for gg in groups:
            if tuple(best) in [tuple(o) for o in gg]:
                g = gg
                break
        if g is None:   # best option already impossible on the box: take the group with the best reference margin
            g = max(groups, key=lambda gg: max(cfg.ref_margin(i, j, *o) for o in gg))
        ch[(i, j)] = g
    return ch, len(forced), len(unforced), len(empty)


ks = [int(v) for v in sys.argv[1].split(',')]
r = F(sys.argv[2])
out = sys.argv[3]
for k in ks:
    name = 'B%ds' % k
    sq, L = configs.get(name)
    cfg = assemble.Config(name, sq, L)
    t0 = time.time()
    res = {}
    i = 3
    while 0 <= i < len(GRID) and i not in res:
        w = GRID[i]
        try:
            ch, nf, nu, ne = word_choices(cfg, r, w)
            rr = tighten.chain_certify(cfg, r, w, U_hi, rounds=10, max_nodes=150, choices=ch)
            ok = bool(rr['ok'])
            res[i] = {'ok': ok, 'nforced': nf, 'nfixed': nu, 'nempty': ne, 'rounds': rr.get('rounds'),
                      'time': rr.get('time'), 'last_bound': (rr.get('hist') or [{}])[-1].get('bound')}
        except Exception as ex:
            ok = False
            res[i] = {'ok': False, 'error': repr(ex)[:200]}
        i = i + 1 if ok else i - 1
        oks = [j for j in res if res[j]['ok']]
        fails = [j for j in res if not res[j]['ok']]
        if oks and fails and min(fails) == max(oks) + 1:
            break
    oks = [j for j in res if res[j]['ok']]
    fails = [j for j in res if not res[j]['ok']]
    b = configs.basins()[k]
    summ = {'name': name, 'k': k, 'gap': b['L'] - U, 'r': str(r), 'wstar_word': str(GRID[max(oks)]) if oks else '0',
            'wfail_word': str(GRID[min(fails)]) if fails else None,
            'runs': {str(GRID[j]): res[j] for j in sorted(res)}, 'time': time.time() - t0}
    with open(out, 'a') as f:
        f.write(json.dumps(summ) + '\n')
    print(name, 'gap %.5f' % summ['gap'], 'w*_word', summ['wstar_word'], 'fail', summ['wfail_word'],
          'fixed pairs', [res[j].get('nfixed') for j in sorted(res)], round(summ['time'], 1), flush=True)
