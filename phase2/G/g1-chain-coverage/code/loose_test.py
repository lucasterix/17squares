"""is the unrestricted level-0 general-direction value (grammar full) equal to the anchored extent on LOOSE packings?
random grid packings (spacing s, random rotation +-a, random shift +-e), disjointness checked by SAT (FLOAT)."""
import sys, json; sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/code')
import numpy as np
from chaincov import normalise, chain_value
from eval_all import sat_gaps
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage'
rng = np.random.default_rng(21)
rows = []
for trial in range(60):
    s = rng.choice([1.15, 1.3, 1.5]); a = rng.choice([0.05, 0.3, 0.78]); e = 0.05
    cells = [(i, j) for i in range(5) for j in range(4)]
    pick = rng.choice(len(cells), 17, replace=False)
    P = np.array([[cells[k][0] * s + rng.uniform(-e, e), cells[k][1] * s + rng.uniform(-e, e), rng.uniform(-a, a)] for k in pick])
    G = sat_gaps(P)
    if G.min() < 0:
        continue
    P, L = normalise(P)
    rf = chain_value(P, L, grid_deg=2.0, crit=True, maxsweep=15)
    rf2 = chain_value(P, L, grid_deg=2.0, crit=True, dmax=100.0, maxsweep=30)
    rr = chain_value(P, L, grid_deg=2.0, crit=False, robust=True, maxsweep=40, conv=1e-10)
    rows.append(dict(s=float(s), a=float(a), L=L, mingap=float(G.min()), slack_full=L - rf['c'], slack_full_allpairs=L - rf2['c'], slack_rob=L - rr['c']))
sf = np.array([r['slack_full'] for r in rows]); sf2 = np.array([r['slack_full_allpairs'] for r in rows]); sr = np.array([r['slack_rob'] for r in rows])
print('n', len(rows), 'L range %.2f-%.2f' % (min(r['L'] for r in rows), max(r['L'] for r in rows)))
print('full (dmax 2.3): slack max %.2e median %.2e | full (all pairs): max %.2e median %.2e | rob: median %.3f max %.3f' % (
    sf.max(), np.median(sf), sf2.max(), np.median(sf2), np.median(sr), sr.max()))
json.dump(rows, open(DIR + '/runs/loose_test.json', 'w'), indent=0)
