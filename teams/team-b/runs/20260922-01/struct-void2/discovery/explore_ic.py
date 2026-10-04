"""DISCOVERY (exact arithmetic, exploratory): corner data of Lemma IC on E1V."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from fractions import Fraction as F
from sv2_kernel import *
from sv2_regions import *
sq = load_e1v()
for (i1, i2, sx, sy) in [(6, 9, 1, 1), (16, 12, -1, 1)]:
    cs = corner_setup(sq, i1, i2, sx, sy)
    print('corner', (i1, i2), 'c=', tuple(float(x) for x in cs['c']), 'alpha', float(cs['alpha']), 'beta', float(cs['beta']),
          'alpha*', float(cs['alpha_s']), 'beta*', float(cs['beta_s']), 'p', float(cs['p']), 'q', float(cs['q']),
          'w1', float(cs['w1']), 'w2', float(cs['w2']))
    B, meet, tmin = ic_min_tilt(sq, cs)
    print('  squares meeting box:', [q['i'] for q in meet], 'min tan tilt', float(tmin))
    q3 = [q for q in meet if tan_tilt(q) == tmin][0]
    S, C = SC(q3)
    K, aK, aK0 = ic_region(sq and cs, S, C)
    print('  |K| =', float(aK), ' |K0| =', float(aK0), ' meets:', [q['i'] for q in sq if inter_area(verts(q), K) > 0])
    S2, C2 = F(3, 5), F(4, 5)
    K2, aK2, _ = ic_region(cs, S2, C2)
    print('  t0=36.87: |K| =', float(aK2))
