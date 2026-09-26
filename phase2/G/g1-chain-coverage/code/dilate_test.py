"""dilation test: positions of a basin scaled by (1+kappa) about the container centre (angles kept) -> loose feasible
packing; compare slack of grammars full / rob / robg (FLOAT)."""
import sys, json; sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/code')
import numpy as np
from chaincov import normalise, chain_value
from load_data import basins
from eval_all import sat_gaps
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage'
U = 4.675530093604550951634
B = sorted(basins(), key=lambda e: e['L'])
rows = []
for b in list(range(0, 40, 3)):
    P0, L0 = normalise(B[b]['sq'])
    for kap in (0.0, 0.002, 0.01, 0.05):
        P = P0.copy(); c = np.array([L0 / 2, L0 / 2]); P[:, :2] = c + (1 + kap) * (P[:, :2] - c)
        P, L = normalise(P)
        mg = float(sat_gaps(P).min())
        rf = chain_value(P, L, grid_deg=2.0, crit=True, maxsweep=15)
        rr = chain_value(P, L, grid_deg=2.0, crit=False, robust=True, maxsweep=40, conv=1e-10)
        rg = chain_value(P, L, grid_deg=2.0, crit=False, dmax=3.0, robust=True, gen_gap=0.01, maxsweep=40, conv=1e-10)
        rows.append(dict(basin=b, L0=L0, kappa=kap, L=L, mingap=mg, slack_full=L - rf['c'], slack_rob=L - rr['c'], slack_robg=L - rg['c']))
json.dump(rows, open(DIR + '/runs/dilate_test.json', 'w'), indent=0)
for kap in (0.0, 0.002, 0.01, 0.05):
    r = [x for x in rows if x['kappa'] == kap]
    print('kappa %.3f n %d  slack full max %.2e | rob median %.4f | robg median %.4f | min gap %.4f' % (
        kap, len(r), max(x['slack_full'] for x in r), np.median([x['slack_rob'] for x in r]), np.median([x['slack_robg'] for x in r]), min(x['mingap'] for x in r)))
