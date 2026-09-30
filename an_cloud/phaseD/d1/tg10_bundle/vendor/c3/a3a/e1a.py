"""PATH A: E1 data with python-flint (fmpq_poly for exact K arithmetic, arb balls for signs).

t0 is located independently of the JSON isolating interval: the real roots of P_t are isolated by
flint (fmpz_poly.complex_roots, certified balls); the unique real root in (3/8, 1/2] is taken and
checked to lie inside the JSON interval.  K-elements are evaluated with arb_poly at that ball.
Rational inputs are parsed with sympy.Rational (path B uses fractions.Fraction).
"""
import json
import sympy
from flint import arb, fmpq, fmpq_poly, fmpz_poly, arb_poly, ctx

import os as _os
E1_JSON = _os.environ.get('E1_EXACT_JSON') or _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'data', 'e1_exact.json')  # c3-adapter: path only
CORE = (0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16)


def q(s):
    """exact rational from a string/int via sympy.Rational -> fmpq."""
    r = sympy.Rational(s)
    return fmpq(int(r.p), int(r.q))


def kpoly(lst):
    return fmpq_poly([q(s) for s in lst]) if lst else fmpq_poly([])


class E1A:
    def __init__(self, path=E1_JSON, prec=400):
        ctx.prec = prec
        self.prec = prec
        d = json.load(open(path))
        Pt = fmpz_poly(list(reversed([int(c) for c in d['P_t_desc']])))
        self.Pt = fmpq_poly(Pt)
        roots = [z for z, m in Pt.complex_roots()]
        real = [z for z in roots if z.imag.contains(0) and abs(z.imag).upper() < arb('1e-100')]
        cand = [z.real for z in real if z.real > arb(fmpq(3, 8)) and z.real < arb(fmpq(1, 2))]
        # exactly one root of P_t with real part in (3/8, 1/2) (degree 18, all roots isolated by flint)
        assert len(cand) == 1, 'root isolation of P_t in (3/8,1/2) failed'
        t0 = cand[0]
        ta, tb = (q(s) for s in d['t0_isolating_interval'])
        assert t0 > arb(ta) and t0 < arb(tb), 't0 ball not inside JSON interval'
        # the ball returned by complex_roots may carry an imaginary radius; take real part only
        self.t0 = t0
        self.K = {k: kpoly(v) for k, v in d['K'].items()}
        self.sq = {}
        for s in d['squares']:
            self.sq[s['i']] = dict(x=kpoly(s['x']), y=kpoly(s['y']), c=kpoly(s['cos']), s=kpoly(s['sin']))
        self.Lk = self.K['L']
        self.U = self.ev(self.Lk)
        cU, dU = (q(s) for s in d['U_isolating_interval'])
        assert self.U > arb(cU) and self.U < arb(dU), 'U ball not inside JSON interval'
        # P_L(U) = 0 in K (exact, reduced mod P_t)
        PL = fmpq_poly(list(reversed([int(c) for c in d['P_L_desc']])))
        assert self.red(PL(self.Lk)) == 0

    def red(self, p):
        return p % self.Pt

    def ev(self, p):
        """arb enclosure of the K-element p (fmpq_poly) at t0."""
        coeffs = [arb(c) for c in p.coeffs()] if p.degree() >= 0 else [arb(0)]
        return arb_poly(coeffs)(self.t0)

    def sign(self, p):
        p = self.red(p)
        if p == 0:
            return 0
        v = self.ev(p)
        if v > 0:
            return 1
        if v < 0:
            return -1
        raise ArithmeticError('undecided arb sign for non-zero K-element')

    def pose(self, i):
        """(x, y, theta) arb for square i; theta = atan2(sin, cos) (exact 0 when sin is the zero element)."""
        s = self.sq[i]
        x, y = self.ev(s['x']), self.ev(s['y'])
        if self.red(s['s']) == 0:
            assert self.red(s['c'] - 1) == 0
            th = arb(0)
        else:
            th = arb.atan2(self.ev(s['s']), self.ev(s['c']))
        return x, y, th
