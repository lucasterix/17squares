"""per variant and branching rule: log-log fit log10 T_var = beta log10 T_base + c over trees with T_base >= 1000
(FLOAT data; any extrapolation is VERMUTUNG).  Also per-profile factors at the largest eps."""
import json, glob, os, sys
import numpy as np
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(G, 'code'))
from cases33 import CASES33
res = {}
for f in sorted(glob.glob(os.path.join(G, 'results', 'real_*_n*.json'))):
    r = json.load(open(f))
    v = r['var']
    rule = 'viol' if r['case'].endswith('_v') else 'ff'
    res.setdefault((v, rule), []).append(r)
out = {}
for (v, rule), rows in sorted(res.items()):
    rows = [r for r in rows if r['base_nodes'] >= 1000 and r['complete']]
    if len(rows) < 3:
        continue
    x = np.log10([r['base_nodes'] for r in rows]); y = np.log10([r['nodes'] for r in rows])
    A = np.vstack([x, np.ones_like(x)]).T
    beta, c = np.linalg.lstsq(A, y, rcond=None)[0]
    # cpu version
    xc = np.log10([r['base_cpu_s'] for r in rows]); yc = np.log10([max(r['cpu_s'], 1e-3) for r in rows])
    bc, cc = np.linalg.lstsq(np.vstack([xc, np.ones_like(xc)]).T, yc, rcond=None)[0]
    out['%s|%s' % (v, rule)] = dict(ntrees=len(rows), beta=float(beta), c=float(c), beta_cpu=float(bc), c_cpu=float(cc),
                                    Tbase_range=[int(min(r['base_nodes'] for r in rows)), int(max(r['base_nodes'] for r in rows))],
                                    pred_1e15=float(10 ** (beta * 15 + c)))
    print('%-22s %-4s n=%2d beta=%.3f c=%+.2f  (cpu beta %.3f)  pred(T_base=1e15)=%.2e  T_base in %s' % (
        v, rule, len(rows), beta, c, bc, 10 ** (beta * 15 + c), out['%s|%s' % (v, rule)]['Tbase_range']))
json.dump(out, open(os.path.join(G, 'results', 'scaling.json'), 'w'), indent=1)
