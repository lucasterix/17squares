"""PATH B: E1 data in pure Python rationals (fractions.Fraction), no flint, no floats in decisions.

K = Q[t]/(P_t), P_t monic of degree 18 (e1_exact.json, 'P_t_desc').  A K-element is a list of
Fraction coefficients in ascending powers of t (length <= 18).  Since P_t is irreducible
(e1_exact.json checks; LOCAL-E1 Prop. 3.3(a)), 1, t, ..., t^17 are Q-linearly independent, so a
K-element is zero iff all its coefficients are zero.

Signs of non-zero K-elements are decided by exact rational interval Horner evaluation on the
isolating interval [ta, tb] of t0 (P_t(ta) < 0 < P_t(tb) re-checked here), optionally refined by
exact bisection.  Every enclosure below is a closed rational interval (lo, hi) with lo <= hi.
"""
import json
import os
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
E1_JSON = os.environ.get('E1_EXACT_JSON') or os.path.join(HERE, '..', 'data', 'e1_exact.json')  # c3-adapter: path only
CORE = (0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16)
NONCORE = (2, 4, 9, 13)


# ---------------------------------------------------------------- polynomial / K arithmetic
def kparse(lst):
    return [Fr(s) for s in lst]


def ktrim(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def kadd(p, q, cp=Fr(1), cq=Fr(1)):
    n = max(len(p), len(q))
    out = []
    for k in range(n):
        a = p[k] if k < len(p) else Fr(0)
        b = q[k] if k < len(q) else Fr(0)
        out.append(cp * a + cq * b)
    return ktrim(out)


def kscale(p, c):
    return ktrim([c * a for a in p])


def kconst(c):
    return ktrim([Fr(c)])


def pmul(p, q):
    if not p or not q:
        return []
    out = [Fr(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        if a == 0:
            continue
        for j, b in enumerate(q):
            out[i + j] += a * b
    return ktrim(out)


def preduce(p, mod):
    """remainder of p modulo the monic polynomial mod (ascending coefficient lists)."""
    p = list(p)
    d = len(mod) - 1
    assert mod[-1] == 1
    for k in range(len(p) - 1, d - 1, -1):
        c = p[k]
        if c == 0:
            continue
        for j in range(d + 1):
            p[k - d + j] -= c * mod[j]
        assert p[k] == 0
    return ktrim(p[:d])


def kiszero(p):
    return all(c == 0 for c in p)


# ---------------------------------------------------------------- rational interval arithmetic
def imul(x, y):
    ps = (x[0] * y[0], x[0] * y[1], x[1] * y[0], x[1] * y[1])
    return (min(ps), max(ps))


def iadd(x, y):
    return (x[0] + y[0], x[1] + y[1])


def ineg(x):
    return (-x[1], -x[0])


def isub(x, y):
    return iadd(x, ineg(y))


def iscal(x, c):
    c = Fr(c)
    return (x[0] * c, x[1] * c) if c >= 0 else (x[1] * c, x[0] * c)


def idiv(x, y):
    assert y[0] > 0 or y[1] < 0, 'division by interval containing 0'
    return imul(x, (1 / y[1], 1 / y[0]) if y[0] > 0 else (1 / y[1], 1 / y[0]))


def ihorner(p, t):
    """enclosure of sum p_k t^k over the rational interval t (interval Horner)."""
    if not p:
        return (Fr(0), Fr(0))
    acc = (p[-1], p[-1])
    for c in reversed(p[:-1]):
        acc = iadd(imul(acc, t), (c, c))
    return acc


def peval(p, x):
    acc = Fr(0)
    for c in reversed(p):
        acc = acc * x + c
    return acc


# ---------------------------------------------------------------- E1 model
class E1B:
    def __init__(self, path=E1_JSON, refine=0):
        d = json.load(open(path))
        self.raw = d
        desc = [Fr(int(c)) for c in d['P_t_desc']]
        self.Pt = list(reversed(desc))                     # ascending, monic
        assert self.Pt[-1] == 1 and len(self.Pt) == 19
        self.PL = list(reversed([Fr(int(c)) for c in d['P_L_desc']]))
        ta, tb = (Fr(s) for s in d['t0_isolating_interval'])
        # exact sign change of P_t on [ta, tb] (re-checked here), inside (3/8, 1/2)
        assert Fr(3, 8) < ta < tb < Fr(1, 2)
        assert peval(self.Pt, ta) < 0 < peval(self.Pt, tb)
        for _ in range(refine):                            # exact bisection keeps the sign change
            m = (ta + tb) / 2
            v = peval(self.Pt, m)
            assert v != 0
            if v < 0:
                ta = m
            else:
                tb = m
        self.t = (ta, tb)
        K = d['K']
        self.K = {k: kparse(v) for k, v in K.items()}
        self.sq = {}
        for s in d['squares']:
            i = s['i']
            self.sq[i] = dict(x=kparse(s['x']), y=kparse(s['y']), c=kparse(s['cos']), s=kparse(s['sin']),
                              vertices=[(kparse(v[0]), kparse(v[1])) for v in s['vertices']])
        self.L = self.K['L']
        cU, dU = (Fr(s) for s in d['U_isolating_interval'])
        self.U_iso = (cU, dU)
        # U enclosure: Horner of the K-element L on the t0 interval, intersected with the isolating interval
        uh = ihorner(self.L, self.t)
        # P_L sign change on [cU, dU] (exact)
        assert peval(self.PL, cU) * peval(self.PL, dU) < 0
        # consistency only: the Horner enclosure (the value used) must meet the JSON isolating interval
        assert max(uh[0], cU) <= min(uh[1], dU), 'U enclosures disagree'
        self.U = uh

    def enc(self, p):
        """rational enclosure of the K-element p at t0."""
        return ihorner(p, self.t)

    def sign(self, p):
        """exact sign of a K-element: 0 iff zero polynomial; else decided by the enclosure."""
        if kiszero(p):
            return 0
        lo, hi = self.enc(p)
        if lo > 0:
            return 1
        if hi < 0:
            return -1
        raise ArithmeticError('undecided sign (enclosure contains 0) for a non-zero K-element')

    def kmul(self, p, q):
        return preduce(pmul(p, q), self.Pt)


def tan_lower(x):
    """rational lower bound of tan(x) for 0 < x <= 1 (all Taylor coefficients of tan are positive)."""
    x = Fr(x)
    assert 0 < x <= 1
    return x + x ** 3 / 3 + 2 * x ** 5 / 15


def tan_upper(x):
    """rational upper bound of tan(x) for 0 < x <= 1: (tan x - x - x^3/3)/x^5 is increasing on (0, pi/2)
    (positive Taylor coefficients) and at x = 1 equals tan 1 - 4/3 <= 0.2245 < 1/4
    (tan 1 <= (1 - 1/6 + 1/120)/(1 - 1/2 + 1/24 - 1/720) = 0.84167/0.54028 < 1.5578 by alternating series)."""
    x = Fr(x)
    assert 0 < x <= 1
    return x + x ** 3 / 3 + x ** 5 / 4
