"""validation against b4 (D+ level-0) and rev-b1-b4 (grids) numbers for L3 (B004) and Cantrell (B006)."""
import sys, json; sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/code')
import numpy as np
from chaincov import *
from load_data import basins
U = 4.675530093604550951634
B = sorted(basins(), key=lambda e: e['L'])
ref = {4: dict(Dplus=0.010075, g10=0.004755, g5=0.002314, g2_5=0.001975), 6: dict(Dplus=0.026349, g10=0.005576, g2_5=0.002428)}
out = {}
for b in (4, 6):
    P, L = normalise(B[b]['sq'])
    row = {}
    for name, g in (('Dplus', 0), ('g10', 10.0), ('g5', 5.0), ('g2_5', 2.5)):
        r = chain_value(P, L, grid_deg=g, crit=False, bend=False, corner=True, maxsweep=400, conv=1e-13)
        row[name] = r['slack']
    r = chain_value(P, L, grid_deg=2.0, crit=True, bend=False, corner=True, maxsweep=400, conv=1e-13)
    row['crit_g2'] = r['slack']
    r = chain_value(P, L, grid_deg=0, crit=False, bend=False, corner=True, maxsweep=400, conv=1e-13, robust=True)
    row['robust_Dplus'] = r['slack']
    r = chain_value(P, L, grid_deg=2.0, crit=False, bend=True, corner=True, maxsweep=400, conv=1e-13, robust=True)
    row['robust_g2_bend'] = r['slack']
    out[b] = row
    print('B%03d L=%.9f' % (b, L), {k: '%.6f' % v for k, v in row.items()}, 'ref', ref[b])
json.dump(out, open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/runs/val_b4.json', 'w'), indent=1)
