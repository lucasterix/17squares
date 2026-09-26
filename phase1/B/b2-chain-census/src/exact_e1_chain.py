"""Exact check (sympy, rational functions in t modulo P_t) that Bidwell's E1 contains the diagonal chain
   BL corner -> axis 2-stack {2,6} -> 3 -> 8 -> 0 -> axis corner square 14 -> TR corner
with all links tight along u = (cos th, sin th), th = 2 atan t, i.e. that the four link equations hold in K = Q[t]/(P_t):
  (i)   u.C3 - 1/2 = u.(1,2)            (corner (1,2) of square 6 on the lower u-face of 3)
  (ii)  u.C8 - u.C3 = 1                 (3,8 face to face)
  (iii) u.C0 - u.C8 = 1                 (8,0 face to face)
  (iv)  u.C0 + 1/2 = u.(L-1,L-1)        (inner corner of 14 on the upper u-face of 0)
Summing: L(c+s) = 3 + 2c + 3s.  Also prints the tangential positions (inequalities; checked at 80 digits).
Formulas for the centres are those of work/probe-local-e1/e1.py (copied to src/e1_copy.py), which transcribes
archive/.../SOLUTION_20260922_2045.tex.  Exit code 0 iff all four identities vanish in K."""
import sys
import sympy as sp

t = sp.symbols('t')
PT = [1, 8, 26, 44, 92, 236, 268, 60, 190, -116, -360, -380, -20, 132, 68, 20, -7, -4, -2]
Pt = sp.Poly(PT, t)


def P(desc):
    return sp.Poly(desc, t).as_expr()


T = t ** 2 + 1
D = t ** 2 - 2 * t - 1
L = (t + 1) * (t + 5) / (1 + 2 * t - t ** 2)
c = (1 - t ** 2) / T
s = 2 * t / T
x3 = P([1, -12, -9, 0, -13, -4, -3]) / (2 * T ** 2 * D)
y3 = -P([1, 12, -9, 16, 11, 4, 5]) / (2 * T ** 2 * D)
x8 = -P([1, 4, 7, 24, 11, 4, 5]) / (2 * T ** 2 * D)
y8 = P([1, -8, -13, -16, -5, -8, -7]) / (2 * T ** 2 * D)
x0 = -P([3, 0, -8, 56, 30, 32, 16, 8, 7]) / (2 * T ** 3 * D)
y0 = P([1, 4, -36, -36, -18, -20, -20, -12, -7]) / (2 * T ** 3 * D)
half = sp.Rational(1, 2)

eqs = {
    '(i)   u.C3 - 1/2 - u.(1,2)': c * x3 + s * y3 - half - (c * 1 + s * 2),
    '(ii)  u.C8 - u.C3 - 1': c * x8 + s * y8 - (c * x3 + s * y3) - 1,
    '(iii) u.C0 - u.C8 - 1': c * x0 + s * y0 - (c * x8 + s * y8) - 1,
    '(iv)  u.C0 + 1/2 - u.(L-1,L-1)': c * x0 + s * y0 + half - (c + s) * (L - 1),
    'sum   L(c+s) - (3+2c+3s)': L * (c + s) - (3 + 2 * c + 3 * s),
}
allok = True
for name, e in eqs.items():
    num, den = sp.fraction(sp.together(e))
    num = sp.Poly(sp.expand(num), t)
    den = sp.Poly(sp.expand(den), t)
    ident = num.is_zero
    r = num.rem(Pt)
    dr = den.rem(Pt)
    ok = r.is_zero and not dr.is_zero
    allok &= ok
    print('%-34s identically zero: %-5s  numerator mod P_t == 0: %-5s  denominator mod P_t != 0: %s' %
          (name, ident, r.is_zero, not dr.is_zero))

# tangential positions at 80 digits (contact points inside the faces)
import mpmath as mp
mp.mp.dps = 80
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import e1_copy as E
tt = E.t
cc, ss = E.c, E.s
v = (-ss, cc)


def tang(px, py, cx, cy):
    return v[0] * (px - cx) + v[1] * (py - cy)


print('tangential offset of corner (1,2) on face of 3:', mp.nstr(tang(1, 2, E.x3, E.y3), 20), '(|.|<=1/2 required)')
print('tangential offset of corner (L-1,L-1) on face of 0:', mp.nstr(tang(E.L - 1, E.L - 1, E.x0, E.y0), 20))
print('face overlap 3/8: centre offset along v:', mp.nstr(tang(E.x8, E.y8, E.x3, E.y3), 20), '(overlap = 1-|.|)')
print('face overlap 8/0: centre offset along v:', mp.nstr(tang(E.x0, E.y0, E.x8, E.y8), 20))
print('L - U(80 digits):', mp.nstr(E.L - E.U, 5), ' L =', mp.nstr(E.L, 30))
print('ALL_OK' if allok else 'FAIL')
sys.exit(0 if allok else 1)
