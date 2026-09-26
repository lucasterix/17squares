"""M2 forked-chain word bound F(b) = (2 + 3c + 2s + 2cs + s^2)/(1 + cs), c = cos b, s = sin b, b in [0, pi/2].
Claims checked here:
  (E1) F(b) = h(pi/2 - b) identically, h = B3's Burns pocket 1 + (sc + s^2 + 3s + 2c^2 + 2c)/(1 + cs)   [sympy]
  (E2) F(b) > K for all b in [0, pi/2], for K = V = 11689/2500 (hence > U)                              [two paths]
       path 1: sympy, tangent half-angle t = tan(b/2) in [0,1], numerator polynomial, Sturm count = 0, sign at t=1/2
       path 2: python-flint arb, adaptive mean-value enclosures of F on a partition of [0, pi/2] (independent code;
               no sympy, derivative coded by hand)
  negative control: K = 4.6756569 (> min F) must FAIL in both paths.
  (E3) F(b_M2) = L_M2 at the catalogued M2 angle (FLOAT, mpmath 50 digits).
Exit code 0 iff all checks behave as required.
"""
import sys, json, math
import sympy as sp
from fractions import Fraction
import flint
from flint import arb, ctx

ctx.prec = 200
ok = True


def path1(K):
    t = sp.symbols('t')
    c = (1 - t**2) / (1 + t**2)
    s = 2 * t / (1 + t**2)
    expr = sp.together((2 + 3*c + 2*s + 2*c*s + s**2) - K * (1 + c*s))
    num, den = sp.fraction(expr)
    num = sp.Poly(sp.expand(num), t)
    den = sp.Poly(sp.expand(den), t)
    # den = (1+t^2)^2 > 0 ; count real roots of num in [0,1]
    nroots = num.count_roots(0, 1)
    sign_mid = sp.sign(num.eval(sp.Rational(1, 2)))
    dsign = sp.sign(den.eval(sp.Rational(1, 2)))
    return nroots, int(sign_mid * dsign), num


def F_arb(b):
    c, s = b.cos(), b.sin()
    return (2 + 3*c + 2*s + 2*c*s + s*s) / (1 + c*s)


def dF_arb(b):
    c, s = b.cos(), b.sin()
    N = 2 + 3*c + 2*s + 2*c*s + s*s
    D = 1 + c*s
    dN = -3*s + 2*c + 2*(c*c - s*s) + 2*s*c
    dD = c*c - s*s
    return (dN*D - N*dD) / (D*D)


def path2(K, max_boxes=200000):
    """adaptive partition of [0, pi/2]; each box proved by F(mid) + dF(box)*[-r, r] > K; returns (ok, #boxes)."""
    Ka = arb(K.numerator) / arb(K.denominator)
    lo0, hi0 = arb(0), arb.pi() / 2
    stack = [(lo0, hi0)]
    nbox = 0
    while stack:
        lo, hi = stack.pop()
        nbox += 1
        if nbox > max_boxes:
            return False, nbox
        mid = (lo + hi) / 2
        rad = (hi - lo) / 2
        box = mid + arb(0, rad.upper())       # ball containing [lo, hi]
        enc = F_arb(mid) + dF_arb(box) * arb(0, rad.upper())
        if enc.lower() > Ka.upper():
            continue
        if (hi - lo).upper() < 1e-12:
            return False, nbox
        stack.append((lo, mid)); stack.append((mid, hi))
    return True, nbox


if __name__ == '__main__':
    b = sp.symbols('b')
    c, s = sp.cos(b), sp.sin(b)
    F = (2 + 3*c + 2*s + 2*c*s + s**2) / (1 + c*s)
    h = lambda cc, ss: 1 + (ss*cc + ss**2 + 3*ss + 2*cc**2 + 2*cc) / (1 + cc*ss)
    ident = sp.simplify(sp.expand_trig(F - h(sp.sin(b), sp.cos(b))))
    print('(E1) F(b) - h(pi/2-b) simplifies to', ident)
    ok &= (ident == 0)
    V = Fraction(11689, 2500)
    NC = Fraction(46756569, 10000000)
    for K, want in ((V, True), (NC, False)):
        nr, sg, num = path1(sp.Rational(K.numerator, K.denominator))
        p1 = (nr == 0 and sg > 0)
        p2, nb = path2(K)
        print('K=%s (%.7f): path1 roots in [0,1]=%d sign(1/2)=%d -> %s ; path2 %s (%d boxes)' % (K, float(K), nr, sg, p1, p2, nb))
        ok &= (p1 == want) and (p2 == want)
        if K == V:
            print('   numerator degree', num.degree(), 'coeffs', num.all_coeffs())
    # (E3) numerical: minimum and M2 angle
    import mpmath as mp
    mp.mp.dps = 50
    Fm = lambda bb: (2 + 3*mp.cos(bb) + 2*mp.sin(bb) + 2*mp.cos(bb)*mp.sin(bb) + mp.sin(bb)**2) / (1 + mp.cos(bb)*mp.sin(bb))
    bmin = mp.findroot(lambda bb: mp.diff(Fm, bb), mp.radians(36.6))
    print('(E3) min F = %s at b = %s deg' % (mp.nstr(Fm(bmin), 15), mp.nstr(mp.degrees(bmin), 12)))
    B = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/data/basins_all.json'))
    m2 = [x for x in B if abs(x['L'] - 4.678926432) < 1e-8][0]
    bm = mp.mpf(m2['sq'][3][2])  # square 3 = block square
    bm = bm % (mp.pi / 2)
    print('     M2 block angle %s deg; F(b_M2) = %s; L_M2 = %.15f; diff = %s' % (mp.nstr(mp.degrees(bm), 12), mp.nstr(Fm(bm), 15), m2['L'], mp.nstr(Fm(bm) - m2['L'], 3)))
    ok &= abs(float(Fm(bm)) - m2['L']) < 1e-9
    print('ALL_OK' if ok else 'FAILED')
    sys.exit(0 if ok else 1)
