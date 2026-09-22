"""SOUND exact sign determination for algebraic numbers N(t0), t0 a root of P in [a,b].

The naive test "N has the same sign at both endpoints of the isolating interval, so that
is the sign at t0" is WRONG: a polynomial can dip between endpoints of equal sign.
Counterexample at the P_t root t0 = 0.46838...:  N(t) = (t - 2/5)(t - 49/100) is positive
at 3/8 and at 1/2 but negative at t0.

Correct method used here: evaluate N on the isolating interval by INTERVAL Horner in exact
rational arithmetic, obtaining [lo,hi] with N([a,b]) subset [lo,hi].  If lo > 0 the sign is
+1, if hi < 0 it is -1, otherwise bisect the isolating interval (keeping t0 inside via the
sign change of P) and try again.  Since N(t0) != 0 whenever N is not the zero polynomial
(P irreducible, deg N < deg P), and interval Horner converges as the interval shrinks, this
terminates and is sound.
"""
from fractions import Fraction as F


def poly_eval(coeffs_desc, x):
    r = F(0)
    for c in coeffs_desc:
        r = r * x + c
    return r


def interval_horner(coeffs_desc, a, b):
    """exact enclosure of {N(x) : x in [a,b]} by interval Horner"""
    lo = hi = F(0)
    for c in coeffs_desc:
        p1, p2, p3, p4 = lo * a, lo * b, hi * a, hi * b
        lo, hi = min(p1, p2, p3, p4), max(p1, p2, p3, p4)
        lo += c
        hi += c
    return lo, hi


class RootSigner:
    """t0 = the unique root of P in [a0,b0]; decides signs of polynomials at t0."""

    def __init__(self, P_desc, a0, b0):
        self.P = [F(c) for c in P_desc]
        self.a, self.b = F(a0), F(b0)
        fa, fb = poly_eval(self.P, self.a), poly_eval(self.P, self.b)
        assert fa != 0 and fb != 0, "endpoint is a root"
        assert (fa < 0) != (fb < 0), "P does not change sign on the isolating interval"
        self.refinements = 0

    def refine(self):
        m = (self.a + self.b) / 2
        fa = poly_eval(self.P, self.a)
        fm = poly_eval(self.P, m)
        assert fm != 0, "hit the root exactly: t0 would be rational"
        if (fa < 0) != (fm < 0):
            self.b = m
        else:
            self.a = m
        self.refinements += 1

    def sign(self, coeffs_desc, max_refine=20000):
        """exact sign of N(t0); coeffs_desc descending, Fractions/ints"""
        c = [F(x) for x in coeffs_desc]
        while all(x == 0 for x in c[:1]) and len(c) > 1:
            c = c[1:]
        if all(x == 0 for x in c):
            return 0
        for _ in range(max_refine):
            lo, hi = interval_horner(c, self.a, self.b)
            if lo > 0:
                return 1
            if hi < 0:
                return -1
            self.refine()
        raise RuntimeError("sign undecided; is N(t0) = 0?")


if __name__ == "__main__":
    PT = [1, 8, 26, 44, 92, 236, 268, 60, 190, -116, -360, -380, -20, 132, 68, 20, -7, -4, -2]
    rs = RootSigner(PT, F(3, 8), F(1, 2))
    # the counterexample that breaks the naive endpoint test
    N = [F(1), F(-89, 100), F(49, 250)]          # (t-2/5)(t-49/100)
    s = rs.sign(N)
    print("sign((t-2/5)(t-49/100)) at t0 =", s, "(must be -1)")
    assert s == -1, "FIX FAILED"
    # a couple of controls
    print("sign(t) =", rs.sign([F(1), F(0)]), "(must be +1)")
    print("sign(t-1) =", rs.sign([F(1), F(-1)]), "(must be -1)")
    print("sign(zero poly) =", rs.sign([F(0)]), "(must be 0)")
    print("refinements used:", rs.refinements)
    print("OK")
