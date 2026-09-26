"""C4 (off-corner turns, exact mixing) on every basin below 4.70 (FLOAT); writes out/c4.json."""
import sys, json, glob, numpy as np
sys.dont_write_bytecode = True
from run_census import load_items
from cclib import normalize
import multichain_exact as C4
items = [it for it in load_items(4.70) if it['id'][0] == 'B' and it['id'][1:].isdigit()]
R = [json.loads(l) for f in sorted(glob.glob('../out/archcheck_w*.jsonl')) for l in open(f)]
new = sorted([r for r in R if r.get('dist_to_catalogue', 1) > 1e-6 and r.get('kkt')], key=lambda r: r['L'])
for q, r in enumerate(new):
    items.append(dict(id='X%03d' % q, L=r['L'], P=r['sq']))
out = []
for it in items:
    P, L, w, h = normalize(np.array(it['P'], float))
    r = C4.multichain(P, L)
    out.append(dict(id=it['id'], L=L, slack=r['slack'], converged=r['converged'], nsq=len(r['squares']), n_turn=r['n_turn'], nonaxis=r['nonaxis']))
json.dump(out, open('../out/c4.json', 'w'), indent=1)
sl = [o['slack'] for o in out]
print('n', len(out), 'max slack %.3e' % max(sl), 'not tight (>1e-6):', [(o['id'], round(o['L'], 6), '%.2e' % o['slack']) for o in out if o['slack'] > 1e-6],
      'nonconverged', [o['id'] for o in out if not o['converged']], 'min slack %.2e' % min(sl))
