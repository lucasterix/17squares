"""depth profile of a complete tree: base (stored S2.1 tree) vs a variant (re-run with store=True).
Reports leaf-depth histograms, mean leaf depth and node counts per depth."""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from engine6 import *            # noqa
from instrument import case_params
from realrun import build
G = os.path.dirname(HERE)


def depths(parents):
    par = np.asarray(parents)
    d = np.zeros(len(par), dtype=np.int64)
    for v in range(1, len(par)):
        d[v] = d[par[v]] + 1
    deg = np.bincount(par[1:], minlength=len(par))
    return d, deg


out = {}
for var in sys.argv[2:]:
    case = sys.argv[1]
    z = np.load(os.path.join(G, 'base', 'trees', case + '.npz'))
    db, degb = depths(z['parents'])
    ang, L, ekw = case_params(case)
    eng = build(var, Profile(ang, L, case), ekw)
    t0 = time.process_time()
    r = eng.dfs(stop_on_packing=True, store=True, max_nodes=3_000_000, time_limit=2400)
    dv, degv = depths(r['parents'])
    hb = np.bincount(db).tolist(); hv = np.bincount(dv).tolist()
    lb = np.bincount(db[degb == 0]).tolist(); lv = np.bincount(dv[degv == 0]).tolist()
    out[var] = dict(case=case, base_nodes=len(db), var_nodes=len(dv), level_base=hb, level_var=hv, leafdepth_base=lb,
                    leafdepth_var=lv, mean_leaf_depth_base=float(db[degb == 0].mean()),
                    mean_leaf_depth_var=float(dv[degv == 0].mean()), cpu_s=time.process_time() - t0,
                    level_ratio=[hb[k] / hv[k] if k < len(hv) and hv[k] else None for k in range(len(hb))])
    print(var, case, 'nodes', len(db), '->', len(dv), 'mean leaf depth %.2f -> %.2f' % (out[var]['mean_leaf_depth_base'], out[var]['mean_leaf_depth_var']), flush=True)
    print('  level base', hb, flush=True)
    print('  level var ', hv, flush=True)
json.dump(out, open(os.path.join(G, 'results', 'depthprof_%s.json' % sys.argv[1]), 'w'), indent=1)
