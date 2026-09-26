"""Global 2-parameter scan of the Cantrell arch sub-word (9 squares, groups +-37.05 deg) found by atlas_words.py (FLOAT)."""
import sys, json, math
import numpy as np
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/code')
from atlaslib import *
from cclib import rows_within
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2'
W = [json.loads(l) for l in open(ME + '/data/atlas_words.jsonl')]
cfg = {}
for l in open(ME + '/data/atlas_configs.jsonl'):
    d = json.loads(l); cfg.setdefault('%.6f' % d['L'], []).append(d)
out = {}
for Lk in ('4.680125', '4.681980', '4.681990', '4.682716'):
    w = [x for x in W if '%.6f' % x['L'] == Lk][0]
    r = [c for c in cfg[Lk] if c['ids'][0] == w['rep']][0]
    P = np.array(r['P']); L = r['L']
    rows, lam, pos, tol, vv = analyse_stress(P, L)
    s = max(w['structs'], key=lambda s: s['min10'])
    nonvv = np.array([k for k in range(len(rows)) if not rows[k]['vv']], int)
    mask = np.zeros(len(rows), bool); mask[rows_within(rows, s['S'], nonvv)] = True
    Wd = WordLP(P, L, rows, mask)
    p0 = Wd.params0()
    best = (math.inf, None)
    grid = np.linspace(-44.5, 44.5, 90)
    for x in grid:
        for y in grid:
            v = Wd.G([x, y])
            if v < best[0]:
                best = (v, (x, y))
    out[Lk] = dict(S=s['S'], params0=p0, global_grid_min=best[0], at=best[1], min10=s['min10'])
    print('%s arch-structure %s params0=%s  grid min over [-44.5,44.5]^2 (1 deg) = %.7f at %s ; box min10 = %.7f' % (Lk, s['S'], [round(v, 3) for v in p0], best[0], best[1], s['min10']), flush=True)
json.dump(out, open(ME + '/runs/arch_scan.json', 'w'), indent=1)
