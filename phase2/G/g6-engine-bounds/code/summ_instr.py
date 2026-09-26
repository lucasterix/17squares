import json, glob, os, sys
import numpy as np
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(G, 'code'))
from cases33 import CASES33
rows = []
for c in CASES33:
    f = os.path.join(G, 'results', 'instr_%s_f0-f-fg-g.json' % c)
    if not os.path.exists(f):
        continue
    r = json.load(open(f))
    cb = r['combos']
    rows.append(dict(case=c, nodes=r['nodes'], same=r['identical_to_stored'], relvar=r['relvar'],
                     f0=cb['f0']['factor'], f=cb['f']['factor'], fg=cb['fg']['factor'], g=cb['g']['factor'],
                     fg_g=cb['fg+g']['factor'], f_g=cb['f+g']['factor'], relvar_f=cb['f']['relvar'],
                     base_ms=r['base_ms_per_node'], ms_f=r['test_ms_per_eval']['f'], ms_fg=r['test_ms_per_eval']['fg'],
                     ms_g=r['test_ms_per_eval']['g'], fires_f=r['fires']['f'], fires_g=r['fires']['g'], evals=r['evals']))
out = dict(rows=rows, all_identical=all(x['same'] for x in rows), ntrees=len(rows))
big = [x for x in rows if x['nodes'] >= 1000]
for k in ['f0', 'f', 'fg', 'g', 'f_g', 'fg_g']:
    v = [x[k] for x in rows]
    vb = [x[k] for x in big]
    out[k] = dict(min=min(v), max=max(v), geomean=float(np.exp(np.mean(np.log(v)))),
                  geomean_ge1000=float(np.exp(np.mean(np.log(vb)))), min_ge1000=min(vb), max_ge1000=max(vb))
for k in ['base_ms', 'ms_f', 'ms_fg', 'ms_g']:
    v = [x[k] for x in big]
    out[k] = dict(median_ge1000=float(np.median(v)), max_ge1000=float(max(v)))
json.dump(out, open(os.path.join(G, 'results', 'instr_summary.json'), 'w'), indent=1)
L = ['| tree | nodes | f0 | f | fg | g | f+g | relvar -> relvar(f) | test ms/eval f / fg / g | base ms/node |', '|' + '---|' * 10]
for x in rows:
    L.append('| %s | %d | %.3f | %.3f | %.3f | %.3f | %.3f | %.3g -> %.3g | %.3f / %.3f / %.3f | %.3f |' % (
        x['case'], x['nodes'], x['f0'], x['f'], x['fg'], x['g'], x['f_g'], x['relvar'], x['relvar_f'], x['ms_f'], x['ms_fg'], x['ms_g'], x['base_ms']))
open(os.path.join(G, 'results', 'instr_summary.md'), 'w').write('\n'.join(L) + '\n')
print('trees', len(rows), 'all identical', out['all_identical'])
for k in ['f0', 'f', 'fg', 'g', 'f_g', 'fg_g']:
    print(k, {a: round(b, 3) for a, b in out[k].items()})
for k in ['base_ms', 'ms_f', 'ms_fg', 'ms_g']:
    print(k, out[k])
