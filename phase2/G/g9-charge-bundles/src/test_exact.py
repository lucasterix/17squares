# test_exact.py -- g9: pipeline validation. Kleddamag weights, 'scale' transport at T_K = 232001/50000 must
# reproduce the S8/Kleddamag receipts (interval minima over the whole envelope).
import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as Fr
from design import kleddamag_design
from common import chain, D_SITES
from exact import ExactCells
TK = Fr(232001, 50000)
t0 = time.time()
des, wK = kleddamag_design(TK, D_SITES, mode='scale')
des.check_d4()
print('design', des.nsites, len(des.images), des.norb, 'M', int((des.Mo * wK).sum()), round(time.time() - t0, 1), 's')
rows = chain()
ex = ExactCells(des, wK)
exp = {1207: 998727933, 547: 998797422, 0: 1000000031}
fails = 0
for k, v in exp.items():
    ts = time.time()
    m, p = ex.cell_mins(rows[k], [(0, TK, 0, TK)])
    print(k, m[0], v, m[0] == v, round(time.time() - ts, 2), 's', [float(z) for z in p[0]])
    fails += (m[0] != v)
sys.exit(1 if fails else 0)
