"""robg(gamma) on basins and catalogue for several gamma: size of the chain-deficient set vs positional robustness."""
import sys, json; sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/code')
import numpy as np
from chaincov import normalise, chain_value
from load_data import basins, catalogue
from dist_e1 import delta_batch
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage'
U = 4.675530093604550951634
S = [('basin', b['idx'], b['sq']) for b in basins()] + [('cat', c['idx'], c['sq']) for c in catalogue()]
out = {}
for gam in (0.002, 0.005, 0.01, 0.02, 0.03, 0.05):
    bad = []
    for src, k, X in S:
        P, L = normalise(X)
        if not (U + 1e-9 <= L <= U + 0.05):
            continue
        r = chain_value(P, L, grid_deg=2.0, crit=False, dmax=3.0, robust=True, gen_gap=gam, maxsweep=40, conv=1e-10)
        if r['c'] <= U:
            bad.append((src, int(k), round(L, 6), round(L - r['c'], 6)))
    levels = sorted(set(b[2] for b in bad))
    out[str(gam)] = dict(n_deficient=len(bad), levels=levels, items=bad)
    print('gamma %.3f: deficient %d, levels %s' % (gam, len(bad), levels), flush=True)
json.dump(out, open(DIR + '/runs/gamma_sweep.json', 'w'), indent=1)
