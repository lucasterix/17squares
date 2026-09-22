"""Final exact link: P_L(L(t0)) = 0 in K, and 4.6755 < L(t0) < 4.6756, all exactly."""
import sympy as sp
from fractions import Fraction

t = sp.Symbol('t')
Pt_c = [1, 8, 26, 44, 92, 236, 268, 60, 190, -116, -360, -380, -20, 132, 68, 20, -7, -4, -2]
Pt = sum(c * t**(18 - i) for i, c in enumerate(Pt_c))
Ptp = sp.Poly(Pt, t)

PL_c = [4775, -190430, 3501307, -39318012, 300416928, -1640654808, 6502333062,
        -18310153596, 32970034584, -18522084588, -93528282146, 350268230564,
        -662986732745, 808819596154, -660388959899, 358189195800, -126167814419,
        26662976550, -2631254953]           # descending, degree 18


def red(e):
    return sp.rem(sp.Poly(sp.expand(e), t), Ptp, t)


def inv(a):
    s_, _, g = sp.gcdex(a.as_expr() if hasattr(a, 'as_expr') else a, Pt, t)
    g = sp.expand(g)
    assert g.is_number and g != 0
    return red(sp.expand(s_ / g))


# L = -(t+1)(t+5)/(t^2-2t-1)  in K
num = red(-(t + 1) * (t + 5))
den = red(t**2 - 2*t - 1)
L = red((num * inv(den)).as_expr())
print("L in K, degree:", sp.Poly(L, t).degree())

# P_L(L) in K, by Horner
acc = sp.Poly(0, t)
for c in PL_c:
    acc = red((acc * L).as_expr() + c)
print("P_L(L) in K is exactly zero:", acc.is_zero)

# exact bracketing of L(t0):  L - 46755/10000 > 0 and 46756/10000 - L > 0
A0, B0 = Fraction(3, 8), Fraction(1, 2)
from exactsign import RootSigner
_PT_DESC = [1, 8, 26, 44, 92, 236, 268, 60, 190, -116, -360, -380, -20, 132, 68, 20, -7, -4, -2]
_RS = RootSigner(_PT_DESC, A0, B0)
assert Ptp.count_roots(sp.Rational(3, 8), sp.Rational(1, 2)) == 1


def cf(p):
    return [Fraction(int(sp.numer(x)), int(sp.denom(x))) for x in sp.Poly(p, t).all_coeffs()]


def sign_at(p):
    """SOUND: exact rational interval Horner on the isolating interval."""
    e = p.as_expr() if hasattr(p, 'as_expr') else p
    if sp.Poly(e, t).is_zero:
        return 0
    return _RS.sign(cf(e))


lo = red(L.as_expr() - sp.Rational(46755, 10000))
hi = red(sp.Rational(46756, 10000) - L.as_expr())
print("sign(L - 4.6755) =", sign_at(lo), "   sign(4.6756 - L) =", sign_at(hi))
print("final isolating interval for t0:", _RS.a, _RS.b, "after", _RS.refinements, "bisections")

# and: t0 is the unique root of P_t in [3/8,1/2]; P_L irreducible; P_L has one root in [4.6755,4.6756]
PLs = sum(c * t**(18 - i) for i, c in enumerate(PL_c))
print("P_L irreducible over Q:", sp.Poly(PLs, t).is_irreducible)
print("# roots of P_L in [4.6755,4.6756]:",
      sp.Poly(PLs, t).count_roots(sp.Rational(46755, 10000), sp.Rational(46756, 10000)))
print("P_t irreducible over Q:", Ptp.is_irreducible)
print("# real roots of P_t:", len(sp.Poly(Pt, t).real_roots()))
