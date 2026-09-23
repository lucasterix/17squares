"""Discovery helper: rational C4-symmetric witness JSON from C4 parameters (checked exactly afterwards)."""
import sys, json, math
from fractions import Fraction as Fr
par = eval(sys.argv[1]); T = sys.argv[2]; out = sys.argv[3]; centre = sys.argv[4] == 'centre' if len(sys.argv) > 4 else True
den = 10 ** 5
def R(x): return Fr(round(x * den), den)
def tau(t):
    x = math.tan(math.radians(abs(t)) / 2) * (1 - 2e-6)      # |tau| slightly below tan(|t|/2)
    q = Fr(math.floor(x * 10 ** 7), 10 ** 7)
    return q if t >= 0 else -q
t0, a1, b1, t1, a2, b2, t2 = par
z1 = (R(a1), R(b1)); z2 = (R(a2), R(b2))
def rot(z, k):
    x, y = z
    for _ in range(k): x, y = -y, x
    return (x, y)
pws = []
if centre: pws.append({'cell': [2, 2], 'u': '0', 'v': '0', 'tau': str(tau(t0))})
corners = [(1, 1), (3, 1), (3, 3), (1, 3)]; edges = [(2, 1), (3, 2), (2, 3), (1, 2)]
for k in range(4):
    z = rot(z1, k); pws.append({'cell': list(corners[k]), 'u': str(z[0]), 'v': str(z[1]), 'tau': str(tau(t1))})
    z = rot(z2, k); pws.append({'cell': list(edges[k]), 'u': str(z[0]), 'v': str(z[1]), 'tau': str(tau(t2))})
json.dump({'T_deg': T, 'symmetry': 'C4 about the centre cell (2,2); offsets rotate with the cells',
           'provenance': 'float SA (disc/flt_c4.py), rationalised: offsets to 1e-5, half-angle tangents limit_denominator(1e6)',
           'params_float': par, 'pinwheels': pws}, open(out, 'w'), indent=1)
print('wrote', out)
