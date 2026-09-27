"""Exact check: the Burns pocket function h(b) = 1 + (sc + s^2 + 3s + 2c^2 + 2c)/(1 + cs) satisfies
h(b) > Uplus := 46755301/10^7 (> U = 4.67553009360455...) for every b in [0, pi/2].
Path 1 (sympy, exact rationals): t = tan(b/2) in [0,1]; h - Uplus = N(t)/Dn(t); Dn has no root in [0,1];
          N has no real root in [0,1] (Sturm / real_roots count 0) and N(1/2) > 0.
Path 2 (python-flint, independent): fmpq_poly arithmetic for N, root count via fmpz_poly complex roots
          isolation (arb) restricted to [0,1], plus arb interval evaluation of h on 2000 subintervals.
Negative control: Ubad = 4.6756569 (> min h) must FAIL in both paths.
Also reports min h (FLOAT, mpmath) and the argmin.  Exit code 0 iff all checks behave as required."""
import sys
import sympy as sp
from fractions import Fraction
import mpmath as mp
import flint

t = sp.symbols('t')
c = (1 - t**2)/(1 + t**2); s = 2*t/(1 + t**2)
h = 1 + (s*c + s**2 + 3*s + 2*c**2 + 2*c)/(1 + c*s)
U_STR = '4.675530093604550951634'


def path1(Ubound):
    num, den = sp.fraction(sp.factor(sp.together(h - Ubound)))
    Pn = sp.Poly(sp.expand(num), t); Pd = sp.Poly(sp.expand(den), t)
    rn = [r for r in sp.real_roots(Pn) if 0 <= r <= 1]
    rd = [r for r in sp.real_roots(Pd) if 0 <= r <= 1]
    sgn = sp.sign((Pn.as_expr()/Pd.as_expr()).subs(t, sp.Rational(1, 2)))
    return len(rn), len(rd), int(sgn), Pn, Pd


def path2(Ubound_frac, Pn_sym):
    # independent: rebuild N with flint from the sympy-free definition via fmpq_poly
    T = flint.fmpq_poly([0, 1])
    one = flint.fmpq_poly([1])
    C_num = one - T*T; S_num = 2*T; W = one + T*T          # c = C_num/W, s = S_num/W
    # h - U = 1 - U + (S C + S^2 + 3 S W + 2 C^2 + 2 C W)/ (W^2 + C S)   (multiply num and den by W^2)
    Uq = flint.fmpq(Ubound_frac.numerator, Ubound_frac.denominator)
    numer = (one*(1) - one*Uq)*(W*W + C_num*S_num) + (S_num*C_num + S_num*S_num + 3*S_num*W + 2*C_num*C_num + 2*C_num*W)
    denom = W*W + C_num*S_num
    # count possible real roots of numer in [0,1]: conservative over the arb root enclosures
    zn = numer.numer(); zd = denom.numer()
    def count01(zp):
        cnt = 0
        for r, m in zp.complex_roots():
            re, im = r.real, r.imag
            if not im.contains(0):
                continue                                    # certainly non-real
            lo_ok = not (re < 0)                            # not certainly < 0
            hi_ok = not (re > 1)                            # not certainly > 1
            if lo_ok and hi_ok:
                cnt += m
        return cnt
    n1, d1 = count01(zn), count01(zd)
    # arb interval evaluation of h - U with adaptive bisection in t (depth <= 40); counts boxes
    flint.ctx.prec = 120
    Uarb = flint.arb(Uq)
    def hv(tb):
        cc = (1 - tb*tb)/(1 + tb*tb); ss = 2*tb/(1 + tb*tb)
        return 1 + (ss*cc + ss*ss + 3*ss + 2*cc*cc + 2*cc)/(1 + cc*ss) - Uarb
    stack = [(flint.fmpq(k, 64), flint.fmpq(k + 1, 64), 0) for k in range(64)]
    ok_eval = True; nbox = 0; minlow = None
    while stack:
        lo, hi, dep = stack.pop()
        tb = flint.arb(lo).union(flint.arb(hi))
        val = hv(tb); nbox += 1
        if val > 0:
            lw = float(val.lower().mid()); minlow = lw if minlow is None or lw < minlow else minlow
            continue
        if dep >= 40 or (hv(flint.arb(lo)) < 0):          # certainly negative at a point, or too deep
            ok_eval = False; break
        mid = (lo + hi)/2
        stack.append((lo, mid, dep + 1)); stack.append((mid, hi, dep + 1))
    print("   arb adaptive boxes:", nbox)
    return n1, d1, ok_eval, minlow


def run(Ubound_str, expect_ok):
    Uf = Fraction(Ubound_str)
    n1, d1, sg, Pn, Pd = path1(sp.Rational(Uf.numerator, Uf.denominator))
    ok1 = (n1 == 0 and d1 == 0 and sg == 1)
    n2, d2, ok_eval, minlow = path2(Uf, Pn)
    ok2 = (n2 == 0 and d2 == 0)
    print("U-bound %s: path1 roots(N in [0,1])=%d roots(D)=%d sign(1/2)=%d -> %s | path2 roots=%d/%d, "
          "arb eval on 2000 boxes positive=%s (min lower %s) -> %s" %
          (Ubound_str, n1, d1, sg, ok1, n2, d2, ok_eval, minlow, ok2 and ok_eval))
    return (ok1 and ok2 and ok_eval) == expect_ok


if __name__ == "__main__":
    mp.mp.dps = 30
    hh = lambda b: 1 + (mp.sin(b)*mp.cos(b) + mp.sin(b)**2 + 3*mp.sin(b) + 2*mp.cos(b)**2 + 2*mp.cos(b))/(1 + mp.cos(b)*mp.sin(b))
    bmin = mp.findroot(lambda b: mp.diff(hh, b), mp.radians(53.4))
    print("FLOAT: min h = %s at b = %s deg; min h - U = %s" % (mp.nstr(hh(bmin), 15), mp.nstr(mp.degrees(bmin), 12),
          mp.nstr(hh(bmin) - mp.mpf(U_STR), 6)))
    good = run('4.6755301', True)        # Uplus > U
    neg = run('4.6756569', False)        # above min h: must fail
    print("EXIT", 0 if (good and neg) else 1)
    sys.exit(0 if (good and neg) else 1)
