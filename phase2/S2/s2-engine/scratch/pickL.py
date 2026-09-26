# internal helper: choose L far below the optimum where the exact tree is exhaustible (~1e4..1e6).
# The rough numbers printed here are NOT reported (validation-internal only).
import sys, os, json, time
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine')
import numpy as np
from engine import Profile, Engine
prof = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine/profiles.json'))
for nm, Ls in [('Trump11', [3.55, 3.62, 3.68, 3.73, 3.77]), ('E1', [4.30, 4.38, 4.45, 4.50, 4.55])]:
    for L in Ls:
        E = Engine(Profile(prof[nm]['angles_deg'], L, nm))
        rng = np.random.default_rng(5)
        xs = []
        for t in range(400):
            ds, pn, cpu, lp, o = E.dive(rng)
            prod = 1.0; est = 1.0
            for d in ds[:-1]:
                prod *= d; est += prod
            xs.append(est)
        print(nm, L, 'rough', '%.2e' % np.mean(xs), flush=True)
