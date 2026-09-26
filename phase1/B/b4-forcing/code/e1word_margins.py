"""Independent interval check that E1 satisfies the hypotheses (H1)-(H4) of the E1-word forcing theorem (tex Thm 3.6)
with the stated margins, and that the chain equality holds at E1.  Own code path (not B1's local_forcing.py):
t0 = tan(theta0/2) is enclosed in a rational interval [a,b] on which the degree-18 polynomial PT changes sign
(checked EXACTLY with Fractions), and every slack is evaluated with mpmath interval arithmetic over [a,b], using the
exact rational-function coordinates of squares 2,6,3,8,0,14 from SOLUTION_20260922_2045.tex (as transcribed in
b2-chain-census/src/e1_copy.py).  Exit code 0 iff all slacks are certified positive and the identity residual encloses 0."""
import sys
from fractions import Fraction as Fr
import mpmath as mp
from mpmath import iv
mp.mp.dps = 90
iv.dps = 90
PT = [1, 8, 26, 44, 92, 236, 268, 60, 190, -116, -360, -380, -20, 132, 68, 20, -7, -4, -2]


def hor(c, x):
    r = 0
    for a in c:
        r = r * x + a
    return r


t_f = mp.findroot(lambda x: hor(PT, x), mp.mpf('0.46838145952353194'))
eps = Fr(1, 10 ** 70)
tq = Fr(int(t_f * 10 ** 85), 10 ** 85)
a, b = tq - eps, tq + eps
pa, pb = hor(PT, a), hor(PT, b)
assert pa * pb < 0, 'no sign change'
assert Fr(3, 8) < a and b < Fr(1, 2)
t = iv.mpf([mp.mpf(a.numerator) / a.denominator, mp.mpf(b.numerator) / b.denominator])
# outward safety: widen by 1e-80
t = iv.mpf([t.a - mp.mpf('1e-80'), t.b + mp.mpf('1e-80')])
T = t * t + 1
D = t * t - 2 * t - 1
L = (t + 1) * (t + 5) / (1 + 2 * t - t * t)
c = (1 - t * t) / T
s = 2 * t / T
P = lambda desc: hor(desc, t)
x3 = P([1, -12, -9, 0, -13, -4, -3]) / (2 * T ** 2 * D)
y3 = -P([1, 12, -9, 16, 11, 4, 5]) / (2 * T ** 2 * D)
x8 = -P([1, 4, 7, 24, 11, 4, 5]) / (2 * T ** 2 * D)
y8 = P([1, -8, -13, -16, -5, -8, -7]) / (2 * T ** 2 * D)
x0 = -P([3, 0, -8, 56, 30, 32, 16, 8, 7]) / (2 * T ** 3 * D)
y0 = P([1, 4, -36, -36, -18, -20, -20, -12, -7]) / (2 * T ** 3 * D)
h = iv.mpf(1) / 2
if 'nc' in sys.argv:  # negative control: move square 3 right by 0.06 > margin 0.0558 of (H2)
    x3 = x3 + iv.mpf('0.06')
z = {2: (h, h), 6: (h, 3 * h), 3: (x3, y3), 8: (x8, y8), 0: (x0, y0), 14: (L - h, L - h)}
rho = (1 + c + s) / 2
u = (c, s); v = (-s, c)
dot = lambda p, q: p[0] * q[0] + p[1] * q[1]
sub = lambda i, j: (z[i][0] - z[j][0], z[i][1] - z[j][1])
out = {}
d = sub(6, 2)
out['H1 1-|dx|'] = 1 - abs(d[0]); out['H1 dy+1'] = d[1] + 1
for name, (i, j) in (('H2', (3, 6)), ('H4', (14, 0))):
    d = sub(i, j)
    out[name + ' rho-|dx|'] = rho - abs(d[0]); out[name + ' rho-|dy|'] = rho - abs(d[1])
    out[name + ' rho-|v.d|'] = rho - abs(dot(v, d)); out[name + ' u.d+rho'] = dot(u, d) + rho
for name, (i, j) in (('H3a', (8, 3)), ('H3b', (0, 8))):
    d = sub(i, j)
    out[name + ' 1-|v.d|'] = 1 - abs(dot(v, d)); out[name + ' u.d+1'] = dot(u, d) + 1
ok = True
for k, val in out.items():
    pos = val.a > 0
    ok &= bool(pos)
    print('%-18s in [%s, %s]  %s' % (k, mp.nstr(val.a, 10), mp.nstr(val.b, 10), 'POS' if pos else 'NOT CERTIFIED'))
# gaps of the five chain separations and the identity
gaps = {'2<e2 6': sub(6, 2)[1] - 1, '6<u 3': dot(u, sub(3, 6)) - rho, '3<u 8': dot(u, sub(8, 3)) - 1,
        '8<u 0': dot(u, sub(0, 8)) - 1, '0<u 14': dot(u, sub(14, 0)) - rho}
for k, g in gaps.items():
    print('gap %-8s in [%s, %s]' % (k, mp.nstr(g.a, 5), mp.nstr(g.b, 5)))
    ok &= bool(g.a <= 0 <= g.b)
res = L * (c + s) - (3 + 2 * c + 3 * s)
print('identity residual L(c+s)-(3+2c+3s) in [%s, %s]' % (mp.nstr(res.a, 5), mp.nstr(res.b, 5)))
ok &= bool(res.a <= 0 <= res.b)
mins = {'H1': min(out['H1 1-|dx|'].a, out['H1 dy+1'].a),
        'H2': min(out[k].a for k in out if k.startswith('H2')), 'H3a': min(out[k].a for k in out if k.startswith('H3a')),
        'H3b': min(out[k].a for k in out if k.startswith('H3b')), 'H4': min(out[k].a for k in out if k.startswith('H4'))}
print('certified minimal slacks:', {k: mp.nstr(v, 8) for k, v in mins.items()})
print('E1WORD_MARGINS_OK' if ok else 'E1WORD_MARGINS_FAIL')
sys.exit(0 if ok else 1)
