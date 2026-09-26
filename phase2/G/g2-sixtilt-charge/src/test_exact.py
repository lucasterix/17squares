import sys, time
sys.path.insert(0, 'src')
import numpy as np
from fractions import Fraction as Fr
from design import *
from exact_sep import *
# identity design at TK: must reproduce Kleddamag minima with their weights
raw = kleddamag_raw(); AK = raw['A']; TK = raw['L'] / AK
D = (TK.denominator * 2) * 10 ** 6
f = site_map_factory('scale', TK, TK)
sites = [(round_half_even(f(x / AK), D), round_half_even(f(y / AK), D)) for (x, y) in raw['pts']]
des = Design(TK, sites, raw['images'], D=D)
w = np.array(raw['weights'], np.int64)
t0 = time.time()
sep = ExactSep(des, w)
print('M', sep.M, 'build', round(time.time() - t0, 2))
rows = interval_chain(2048)
for idx in (1207, 547, 0):
    t1 = time.time()
    m, c, ce = sep.box_min(rows[idx])
    mq = min(sep.box_min(rows[idx], b)[0] for b in quarter_boxes(des.Lc, 2))
    F = orbit_rows_fast(des, rows[idx]['theta'], float(rows[idx]['B']), np.array([c]))[0] @ w
    print(idx, 'full', m, 'quarter-boxes', mq, 'float at argmin', int(F), 'centre', c, round(time.time() - t1, 2))
