"""FLOAT: min L over sub-packings K of Burns (basin labelling) in a trust box (pos rp, angle ra deg), options fixed
(for parallel pairs: choice bit 0 = first listed option). Reports min over a few choices/starts."""
import sys, itertools, math, json
import numpy as np
import bgeom as g
from rigid_nlp import run, setup
P, L = g.load_basin_burns(0)
rp = float(sys.argv[1]); ra = math.radians(float(sys.argv[2]))
sets = [s for s in sys.argv[3:]]
for sname in sets:
    S = list(range(17)) if sname == 'all' else [int(v) for v in sname.split(',')]
    pairs = setup(P, L, S)
    par = [(a, b) for a, b, top in pairs if len(top) > 1]
    res = []
    rng = np.random.default_rng(1)
    for trial in range(4):
        choice = {pp: int(rng.integers(2)) for pp in par}
        best, _ = run(P, L, S, choice, rp, ra, seed=trial, nstart=2)
        res.append(None if best is None else best[0] - L)
    print(sname, 'n', len(S), 'npar', len(par), 'minL-LB', min(r for r in res if r is not None), res, flush=True)
