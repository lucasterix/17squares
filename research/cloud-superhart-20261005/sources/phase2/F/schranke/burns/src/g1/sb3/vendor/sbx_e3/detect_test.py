"""Can the untied charge system detect the overlaps of a basin configuration squeezed to side T?
(exact positions; detection <=> some untied rule image is used above its budget)"""
import json, math, sys
import numpy as np
from fractions import Fraction as F
from untied_lp import untied_systems
T = float(F(4675530093604551, 10**15))
fn = '/tmp/claude-0/-home-user-17squares/7696c40a-9d1f-598b-bbc7-bb5643162789/scratchpad/astra/astra/20260927/workspace/baseline-solo/phase2/G/g5-kkt-enum/data/basins_all.json'
d = json.load(open(fn))
S, Sm, par = untied_systems(T, None)
print('untied vars', len(S.orbits))
for idx in [int(a) for a in sys.argv[1:]]:
    b = d[idx]; L = float(b['L']); s = T / L
    tot = np.zeros(len(S.orbits))
    for x, y, t in b['sq']:
        tot += S.row((x * s, y * s, t), 0.4999)
    ex = tot - S.cost
    over = np.nonzero(ex > 1e-9)[0]
    kinds = {}
    for o in over:
        kinds[S.orbits[o]['kind']] = kinds.get(S.orbits[o]['kind'], 0) + 1
    print('basin', idx, 'L %.5f' % L, 'scale %.5f' % s, 'rules over budget:', len(over), kinds, 'max excess', float(ex.max()), flush=True)
