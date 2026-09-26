import json, glob, os, sys
import numpy as np
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(G, 'code'))
from cases33 import CASES33
vars_ = sorted(set(os.path.basename(f)[5:].split('_n')[0] for f in glob.glob(os.path.join(G, 'results', 'real_*_n*.json'))))
summ = {}
lines = []
for v in vars_:
    rows = []
    for c in CASES33:
        f = os.path.join(G, 'results', 'real_%s_%s.json' % (v, c))
        if os.path.exists(f):
            rows.append(json.load(open(f)))
    if not rows:
        continue
    fac = np.array([r['factor'] for r in rows])
    big = [r for r in rows if r['base_nodes'] >= 1000]
    fb = np.array([r['factor'] for r in big]) if big else np.array([np.nan])
    cpu_ratio = np.array([r['base_cpu_s'] / max(r['cpu_s'], 1e-9) for r in big]) if big else np.array([np.nan])
    ctrl_ok = sum(1 for r in rows if r.get('negative_control', {}).get('ok'))
    ctrl_n = sum(1 for r in rows if 'negative_control' in r)
    complete = sum(1 for r in rows if r['complete'] and not r['packing'])
    ms = np.array([r['ms_per_node'] for r in big]) if big else np.array([np.nan])
    largest = max(rows, key=lambda r: r['base_nodes'])
    s = dict(ntrees=len(rows), complete_no_packing=complete, controls_ok=ctrl_ok, controls=ctrl_n,
             factor_min=float(fac.min()), factor_max=float(fac.max()), geomean_all=float(np.exp(np.log(fac).mean())),
             geomean_ge1000=float(np.exp(np.log(fb).mean())), min_ge1000=float(fb.min()), max_ge1000=float(fb.max()),
             cpu_speedup_geomean_ge1000=float(np.exp(np.log(cpu_ratio).mean())), ms_per_node_median_ge1000=float(np.median(ms)),
             largest=dict(case=largest['case'], base=largest['base_nodes'], nodes=largest['nodes'], factor=largest['factor']))
    summ[v] = s
    lines.append('%-18s trees %2d compl %2d ctrl %2d/%2d | factor geomean(all) %.2f  (>=1e3: geomean %.2f, min %.2f, max %.2f) | cpu speedup %.2f | ms/node %.3f | largest %s %d->%d (x%.2f)' % (
        v, s['ntrees'], s['complete_no_packing'], s['controls_ok'], s['controls'], s['geomean_all'], s['geomean_ge1000'],
        s['min_ge1000'], s['max_ge1000'], s['cpu_speedup_geomean_ge1000'], s['ms_per_node_median_ge1000'],
        largest['case'], largest['base_nodes'], largest['nodes'], largest['factor']))
json.dump(summ, open(os.path.join(G, 'results', 'real_summary.json'), 'w'), indent=1)
print('\n'.join(lines))
