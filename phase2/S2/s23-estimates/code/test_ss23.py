"""SS tests: (1) with one stratum per node the probe enumerates the whole tree -> total == exact DFS size;
(2) unbiasedness: mean of 300 probes within 4 standard errors of the exact size (n7 4x0+3x30 and n6 3x0+3x45)."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import ss23
from engine import Profile
from engine23 import Engine23
fails = []
for ang, L in (([0.0] * 3 + [45.0] * 3, 3.013689271), ([0.0] * 4 + [30.0] * 3, 3.137114317)):
    e = Engine23(Profile(ang, L), branch='failfirst_viol')
    exact = e.dfs_from([], stop_on_packing=False)['nodes']
    e.reset(); lo = e.lo0.copy(); hi = e.hi0.copy()
    out, kids, lo, hi = e.eval_node(lo, hi, first=True)
    root = e.save_state(lo, hi, kids, e.branch_pair)
    cnt = [0]
    old = ss23.bucket
    def uniq(t):
        cnt[0] += 1
        return cnt[0]
    ss23.bucket = uniq
    tot, ne, dep, mw, pk = ss23.probe(e, np.random.default_rng(1), root)
    ss23.bucket = old
    ok1 = int(round(tot)) == exact
    print(('PASS' if ok1 else 'FAIL'), 'full-enumeration probe', tot, 'exact', exact, 'evals', ne + 1)
    if not ok1: fails.append('enum')
    rng = np.random.default_rng(7)
    vals = []; evs = []
    for k in range(300):
        v, ne, dep, mw, pk = ss23.probe(e, rng, root)
        vals.append(v); evs.append(ne)
    v = np.array(vals); m = v.mean(); se = v.std(ddof=1) / np.sqrt(len(v))
    z = (m - exact) / se
    ok2 = abs(z) < 4
    print(('PASS' if ok2 else 'FAIL'), 'SS mean %.1f exact %d z=%.2f relvar %.3f evals/probe %.1f' % (m, exact, z, v.var(ddof=1) / m ** 2, np.mean(evs)))
    if not ok2: fails.append('bias')
sys.exit(1 if fails else 0)
