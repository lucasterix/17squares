"""certified lower bound LB(box) = the largest T (bisection) for which a chain (tightening under L <= T + node LP)
proves 'no packing in the box with L <= T'.  accuracy = Lref - LB (Lref = side of the reference basin, which lies
in the box, so LB <= Lref).  Plain = the node bound without tightening (also certified).
usage: accuracy.py NAME r w [iters] [out.jsonl]"""
import sys
import os
import json
import time
from fractions import Fraction as F
import configs
import assemble
import tighten
assemble.Node.PARVER = 2
U = 4.675530093604551
BASE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/g10work'


def run(name, r, w, iters=8, rounds=10, max_nodes=150):
    sq, L = configs.get(name)
    cfg = assemble.Config(name, sq, L)
    t0 = time.time()
    plain = assemble.node_bound(cfg, r, w, target=None, max_nodes=max_nodes)
    lo = plain['bound_f'] if plain['bound_f'] is not None else L - 0.05
    hi = L
    best = None
    tried = []
    for it in range(iters):
        T = (lo + hi) / 2
        Tq = F(round(T * 10 ** 9), 10 ** 9)
        res = tighten.chain_certify(cfg, r, w, Tq, rounds=rounds, max_nodes=max_nodes)
        tried.append({'T': float(Tq), 'ok': res['ok'], 'rounds': res['rounds']})
        if res['ok']:
            lo = float(Tq); best = float(Tq)
        else:
            hi = float(Tq)
    return {'name': name, 'r': str(r), 'w': str(w), 'Lref': L, 'plain_bound': plain['bound_f'],
            'plain_capped': plain.get('capped'), 'LB_chain': best, 'upper_fail': hi,
            'loss_plain': (L - plain['bound_f']) if plain['bound_f'] is not None else None,
            'loss_chain': (L - best) if best is not None else None, 'tried': tried, 'time': time.time() - t0}


if __name__ == '__main__':
    name, r, w = sys.argv[1], F(sys.argv[2]), F(sys.argv[3])
    iters = int(sys.argv[4]) if len(sys.argv) > 4 else 8
    out = sys.argv[5] if len(sys.argv) > 5 else BASE + '/logs/accuracy.jsonl'
    rec = run(name, r, w, iters)
    print(json.dumps({k: v for k, v in rec.items() if k != 'tried'}), flush=True)
    with open(out, 'a') as f:
        f.write(json.dumps(rec) + '\n')
