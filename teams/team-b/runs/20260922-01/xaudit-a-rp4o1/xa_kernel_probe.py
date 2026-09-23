"""xa_kernel_probe.py -- Team B xaudit-a-rp4o1: exact validation of Team A's
rp4-audit-replay/my_kernel.py (producer commit dc6dba0d) on the operations the
replay record actually uses, against this worker's own kernel (xa_o1_check.py:
Euler-arctan pi, Taylor/Lagrange sin/cos of 2t, width via w^2 = 1 + sin 2t).

Logic: if my enclosure [m_lo, m_hi] of a quantity is valid and Team A's
enclosure [k_lo, k_hi] satisfies k_lo <= m_lo and m_hi <= k_hi, then Team A's
enclosure is valid at that argument.  For the width w (a square root) the
comparison is done on squares: k_lo <= w <= k_hi follows from
k_lo^2 <= 1 + s_lo and k_hi^2 >= 1 + s_hi (k_lo, k_hi > 0), where
[s_lo, s_hi] is my enclosure of sin 2t.

This is corroboration at the arguments listed (all 30 (delta, beta) angles of
the 25 rows and 5 parameter controls, the 101-point threshold grid, the E1 tilt
brackets used with tan_enclosure, and random rationals); validity for every
argument rests on the analytic review in AUDIT.md.
my_kernel.py is imported read-only (bytecode writing disabled).
Replay: python xa_kernel_probe.py <dir containing my_kernel.py> [e1_control.json]
"""
import sys, os, json, random
sys.dont_write_bytecode = True
from fractions import Fraction as Fr
from xa_o1_check import PI_LO, PI_HI, sin_bounds, cos_bounds, sin2t, cos2t

kdir = sys.argv[1]
sys.path.insert(0, kdir)
import my_kernel as K   # noqa: E402

res = {'pi_contains_mine': K.PI_LO <= PI_LO and PI_HI <= K.PI_HI,
       'pi_width_teamA': f'{float(K.PI_HI - K.PI_LO):.3e}'}

ANGLES = [('1/64', 'rad')] + [(d, 'deg') for d in
          ('1/2', '2', '3', '7/2', '4', '41/10', '21/5', '43/10', '22/5', '9/2', '23/5', '47/10', '24/5', '49/10', '5',
           '207/25', '827/100', '206/25', '823/100', '821/100', '41/5', '204/25', '203/25', '202/25', '201/25',
           '407/50', '801/100', '799/100', '797/100', '157/20', '194/25', '773/100', '38/5', '373/50', '829/100')]
ANGLES += [(str(Fr(8) + Fr(i, 100)), 'deg') for i in range(101)]          # threshold_scan grid
rng = random.Random(20260923)
ANGLES += [(str(Fr(rng.randrange(1, 44 * 10 ** 6), 10 ** 6)), 'deg') for _ in range(40)]

def w_valid(v, u):
    lo, hi = K.w_enclosure(Fr(v), u)
    s_lo, s_hi = sin2t(v, u)
    return lo > 0 and lo * lo <= 1 + s_lo and hi > 0 and hi * hi >= 1 + s_hi

bad_w = [a for a in ANGLES if not w_valid(*a)]
res['w_enclosure_checked'] = len(ANGLES); res['w_enclosure_invalid'] = bad_w

bad_sc = []
for x in [Fr(rng.randrange(0, 12 * 10 ** 6), 10 ** 7) for _ in range(60)] + [Fr(0), Fr(6, 5), Fr(1, 64)]:
    (s_lo, s_hi), (c_lo, c_hi) = K.sincos_enclosure(x)
    ms, mc = sin_bounds(x), cos_bounds(x)
    if not (s_lo <= ms[0] and ms[1] <= s_hi and c_lo <= mc[0] and mc[1] <= c_hi): bad_sc.append(str(x))
res['sincos_enclosure_invalid_at'] = bad_sc

def tan_valid(v):
    lo, hi = K.tan_enclosure(Fr(v), 'deg')
    s, c = sin2t(v, 'deg'), cos2t(v, 'deg')          # tan t = sin 2t / (1 + cos 2t)
    return lo <= s[0] / (1 + c[1]) and s[1] / (1 + c[0]) <= hi
tan_args = []
if len(sys.argv) > 2:
    e1 = json.load(open(sys.argv[2], encoding='utf-8'))
    for sq in e1['squares']:
        tan_args += [a for a in sq['tilt_deg_bracket'] if Fr(a) > 0]
tan_args += [str(Fr(rng.randrange(1, 44 * 10 ** 6), 10 ** 6)) for _ in range(20)]
res['tan_checked'] = len(tan_args)
res['tan_enclosure_invalid'] = [a for a in tan_args if not tan_valid(a)]

bad_sqrt = []
for _ in range(200):
    r = Fr(rng.randrange(0, 10 ** 12), rng.randrange(1, 10 ** 9))
    lo, hi = K.sqrt_enclosure(r, 30)
    if not (lo >= 0 and lo * lo <= r <= hi * hi): bad_sqrt.append(str(r))
res['sqrt_enclosure_invalid'] = bad_sqrt

bad_round = []
for _ in range(200):
    x = Fr(rng.randrange(-10 ** 15, 10 ** 15), rng.randrange(1, 10 ** 12))
    d = rng.randrange(0, 12)
    a, b = K.rdown(x, d), K.rup(x, d)
    if not (a <= x <= b and (a * 10 ** d).denominator == 1 and (b * 10 ** d).denominator == 1 and b - a <= Fr(1, 10 ** d)):
        bad_round.append(str(x))
res['rdown_rup_invalid'] = bad_round

# edge case (not used by any replay row): the guard in w_enclosure admits x_hi slightly above pi/4
lo45, hi45 = K.w_enclosure(Fr(45), 'deg')
res['edge_45deg_hi_ge_sqrt2'] = hi45 * hi45 >= 2
res['edge_45deg_note'] = 'w_enclosure(45 deg) upper end squared minus 2 = %.3e' % float(hi45 * hi45 - 2)

res['ALL_VALID_AT_USED_ARGUMENTS'] = (res['pi_contains_mine'] and not bad_w and not bad_sc and not res['tan_enclosure_invalid']
                                      and not bad_sqrt and not bad_round)
for k, v in res.items(): print(k, ':', v)
here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, 'xa_kernel_probe.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump({k: (v if not isinstance(v, Fr) else str(v)) for k, v in res.items()}, f, indent=1); f.write('\n')
