"""Exact data of E1 (from SOLUTION_20260922_2045.tex, as transcribed in work/probe-local-e1/e1.py):
t0 = tan(th0/2) is the unique root of PT in (3/8,1/2); w0 = tan(phi0/2) = W_NUM(t0)/4958176.
Provides a rational isolating interval for t0 (exact sign check with Fractions)."""
from fractions import Fraction as Fr
PT = [1, 8, 26, 44, 92, 236, 268, 60, 190, -116, -360, -380, -20, 132, 68, 20, -7, -4, -2]  # descending
W_NUM = [-600151, -4615129, -14153279, -21798257, -47351642, -123731249, -115522594,
         14421191, -89151527, 138987791, 209111141, 188406773, -23764236, -94078031,
         -52665380, -8098075, 14926500, 3689786]
W_DEN = 4958176
def hor(c, x):
    r = 0
    for a in c: r = r*x + a
    return r
def isolate(lo=Fr(3, 8), hi=Fr(1, 2), bits=200):
    flo, fhi = hor(PT, lo), hor(PT, hi)
    assert flo*fhi < 0
    for _ in range(bits):
        m = (lo + hi)/2; fm = hor(PT, m)
        if fm == 0: return m, m
        if (fm < 0) == (flo < 0): lo, flo = m, fm
        else: hi, fhi = m, fm
    return lo, hi
def sturm_count(lo, hi):
    """number of distinct real roots of PT in (lo,hi] via Sturm sequence (exact)."""
    import sympy as sp
    x = sp.symbols('x')
    P = sp.Poly(PT, x)
    seq = sp.sturm(P)
    def sgn_changes(v):
        vals = [s.eval(v) for s in seq]
        vals = [a for a in vals if a != 0]
        return sum(1 for a, b in zip(vals, vals[1:]) if (a < 0) != (b < 0))
    return sgn_changes(sp.Rational(lo.numerator, lo.denominator)) - sgn_changes(sp.Rational(hi.numerator, hi.denominator))
if __name__ == "__main__":
    lo, hi = isolate()
    print("t0 in [", float(lo), ",", float(hi), "] width", float(hi - lo))
    print("Sturm: roots of PT in (3/8,1/2]:", sturm_count(Fr(3, 8), Fr(1, 2)))
