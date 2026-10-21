import sys, json, time, random
sys.path.insert(0, '../../../20260923-01/rd-area')
from flt_lib import *
import rd_kernel as K   # information only: compare float lib with producer's float integral
from fractions import Fraction as Fr
g = Grid()
J = json.load(open('../../../20260923-01/rd-area/weights/W10_T9.0.json'))
ov = {tuple(k): Fr(v) for k, v in zip(J['keys'], J['orbit_values'])}
Xe = K.weight_from_orbits(10, ov); Xf = K.to_float_weight(Xe)
random.seed(1)
mx = 0
t0 = time.time()
for _ in range(200):
    t = random.uniform(-12, 12); cx = random.uniform(1, 3); cy = random.uniform(1, 3)
    a = IW(g, Xf, t, cx, cy)
    b = K.weighted_integral(square(t, cx, cy), Xf, g.s, g.d, g.h)
    mx = max(mx, abs(a - b))
print('max diff', mx, 'time', time.time() - t0)
t0 = time.time()
for _ in range(200):
    t = random.uniform(-12, 12); cx = random.uniform(1, 3); cy = random.uniform(1, 3)
    b = K.weighted_integral(square(t, cx, cy), Xf, g.s, g.d, g.h)
print('producer float time', time.time() - t0)
