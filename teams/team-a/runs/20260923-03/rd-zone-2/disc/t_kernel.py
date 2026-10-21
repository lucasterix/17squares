import sys, random, math
sys.path.insert(0, '..')
from fractions import Fraction as Fr
import rdz_kernel as K
from flt_lib import Grid, IW, square
from flt_pinwheel import n_t
g = Grid(m=4)
random.seed(5)
X = [[Fr(random.randint(0, 9)) for _ in range(4)] for _ in range(4)]
tot = sum(sum(r) for r in X); X = [[v * 16 / tot for v in r] for r in X]
Xf = [[float(v) for v in r] for r in X]
mx = 0
for _ in range(30):
    u = Fr(random.randint(-2000, 2000), 20000)
    c, sn = K.rot_from_u(u)
    cx = Fr(random.randint(10000, 40000), 10000); cy = Fr(random.randint(10000, 40000), 10000)
    ex = K.band_integral(K.square_poly(cx, cy, c, sn), X)
    t = math.degrees(math.atan2(float(sn), float(c)))
    fl = IW(g, Xf, t, float(cx), float(cy))
    mx = max(mx, abs(float(ex) - fl))
print('band_integral exact vs float max diff', mx)
bad = 0
for _ in range(3000):
    u = Fr(random.randint(-1100, 1100), 10000); c, sn = K.rot_from_u(u)
    y = (Fr(random.randint(-3400, 3400), 10000), Fr(random.randint(-3400, 3400), 10000))
    t = math.degrees(math.atan2(float(sn), float(c)))
    if K.n_count(y, c, sn) != n_t(t, (float(y[0]), float(y[1]))): bad += 1
print('n_count exact vs float mismatches', bad)
for dgs in (9, 10, 11.18, 45):
    print(dgs, float(K.tan_lo(Fr(dgs))), math.tan(math.radians(dgs)), float(K.tan_hi(Fr(dgs))), float(K.w_lo(Fr(dgs))), float(K.w_hi(Fr(dgs))))
