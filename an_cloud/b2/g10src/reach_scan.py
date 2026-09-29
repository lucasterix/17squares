"""reach scan (attempt 3): for KKT basins B<k> (FLOAT reference poses, work/probe-structure/basins_all.json) find the
largest symmetric angle half-width w on a geometric grid such that the tightening chain (Lemma TIGHT + node LP,
tighten.chain_certify) excludes L <= U_hi on the box (centres +-r, angles +-w, all 17 squares).
Walk: start at grid[2]; go up while ok, down while fail.  Every success writes an exact chain certificate (certs/reach).
usage: reach_scan.py K1,K2,... r out.jsonl"""
import sys
import os
import json
import time
import math
from fractions import Fraction as F
os.environ.setdefault('CERTDIR', '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/g10work/certs/reach')
import run_chain
import configs
import assemble
assemble.Node.PARVER = 2
U = 4.675530093604551
GRID = [F(1, 100), F(1, 50), F(1, 30), F(1, 20), F(1, 12), F(1, 8), F(1, 5), F(1, 3)]

ks = [int(v) for v in sys.argv[1].split(',')]
r = F(sys.argv[2])
out = sys.argv[3]
for k in ks:
    name = 'B%d' % k
    b = configs.basins()[k]
    t0 = time.time()
    res = {}
    i = 2
    while 0 <= i < len(GRID) and i not in res:
        w = GRID[i]
        try:
            rec = run_chain.run(name, r, w, rounds=10, max_nodes=150, outjsonl=None, save=True, log=False)
            ok = bool(rec.get('ok'))
            res[i] = {'ok': ok, 'rounds': rec.get('rounds'), 'time': rec.get('time'), 'cert': rec.get('cert'),
                      'last_bound': (rec.get('hist') or [{}])[-1].get('bound')}
        except Exception as ex:
            ok = False
            res[i] = {'ok': False, 'error': repr(ex)[:200]}
        if ok:
            i += 1
        else:
            i -= 1
        # stop once we have an ok directly below a fail (or hit the grid ends)
        oks = [j for j in res if res[j]['ok']]
        fails = [j for j in res if not res[j]['ok']]
        if oks and fails and min(fails) == max(oks) + 1:
            break
    oks = [j for j in res if res[j]['ok']]
    fails = [j for j in res if not res[j]['ok']]
    wstar = str(GRID[max(oks)]) if oks else '0'
    wfail = str(GRID[min(fails)]) if fails else None
    ntilt = 0
    for (x, y, a) in b['sq']:
        p = a % (math.pi / 2); p = min(p, math.pi / 2 - p)
        ntilt += p > 1e-3
    summ = {'name': name, 'k': k, 'L': b['L'], 'gap': b['L'] - U, 'ntilt': ntilt, 'n_rattler': b.get('n_rattler'),
            'n_stressed': b.get('n_stressed'), 'r': str(r), 'wstar': wstar, 'wfail': wfail,
            'runs': {str(GRID[j]): res[j] for j in sorted(res)}, 'time': time.time() - t0}
    with open(out, 'a') as f:
        f.write(json.dumps(summ) + '\n')
    print(name, 'gap %.5f' % summ['gap'], 'ntilt', ntilt, 'w*', wstar, 'wfail', wfail, 'runs', len(res),
          round(summ['time'], 1), flush=True)
