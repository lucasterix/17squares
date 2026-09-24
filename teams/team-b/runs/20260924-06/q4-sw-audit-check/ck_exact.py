"""q4-sw-audit-check: the CHECKER's own exact kernel (non-author of solver and of audit).

Imports neither the master's solver.py / rational_poly.py nor the auditor's
own_exact.py.  Stdlib only, Fractions, explicit raises (never run with -O).

- Q2: numbers a + b*sqrt(d) over Q (d a fixed positive non-square rational, or
  plain rationals when b == 0), exact sign.
- directed-axis separation of two closed squares (vertex projections, contact
  allowed), containment, centre box; 8-bit branch vectors in the solver's order.
- small polynomial helpers (ascending coefficients) and an exact real-root finder
  for integer polynomials whose irrational part is at most quadratic.
"""
from fractions import Fraction as F
from math import isqrt


class CheckError(Exception):
    pass


def req(cond, msg):
    if not cond:
        raise CheckError(msg)


def is_sq(r):
    r = F(r)
    return r >= 0 and isqrt(r.numerator) ** 2 == r.numerator and isqrt(r.denominator) ** 2 == r.denominator


class Q2:
    __slots__ = ('a', 'b', 'd')

    def __init__(self, a, b=0, d=0):
        self.a, self.b, self.d = F(a), F(b), F(d)
        if self.b != 0:
            req(self.d > 0 and not is_sq(self.d), 'Q2: d must be a positive non-square')

    def _co(self, o):
        if not isinstance(o, Q2):
            o = Q2(o)
        if self.b == 0 and o.b == 0:
            return o, max(self.d, o.d)
        if self.b == 0:
            return o, o.d
        if o.b == 0:
            return o, self.d
        req(self.d == o.d, 'Q2: mixed fields')
        return o, self.d

    def __add__(self, o):
        o, d = self._co(o)
        return Q2(self.a + o.a, self.b + o.b, d)
    __radd__ = __add__

    def __neg__(self):
        return Q2(-self.a, -self.b, self.d)

    def __sub__(self, o):
        return self + (-(o if isinstance(o, Q2) else Q2(o)))

    def __rsub__(self, o):
        return Q2(o) - self

    def __mul__(self, o):
        o, d = self._co(o)
        return Q2(self.a * o.a + self.b * o.b * d, self.a * o.b + self.b * o.a, d)
    __rmul__ = __mul__

    def __truediv__(self, o):
        o, d = self._co(o)
        n = o.a * o.a - o.b * o.b * d
        req(n != 0, 'Q2: division by zero')
        return self * Q2(o.a / n, -o.b / n, d)

    def __rtruediv__(self, o):
        return Q2(o) / self

    def sgn(self):
        a, b = self.a, self.b
        sa, sb = (a > 0) - (a < 0), (b > 0) - (b < 0)
        if sb == 0:
            return sa
        if sa == 0 or sa == sb:
            return sb
        t = a * a - b * b * self.d            # a and b of opposite signs
        st = (t > 0) - (t < 0)
        req(st != 0, 'Q2: impossible zero')
        return sa * st

    def __repr__(self):
        return str(self.a) if self.b == 0 else '%s%+s*sqrt(%s)' % (self.a, self.b, self.d)


def Z(x):
    return x if isinstance(x, Q2) else Q2(x)


def ge0(x):
    return Z(x).sgn() >= 0


def rot(v):
    return (-v[1], v[0])


def dot(n, z):
    return n[0] * z[0] + n[1] * z[1]


def corners(c, u, k):
    h = F(k) / 2
    w = rot(u)
    return [(c[0] + i * h * u[0] + j * h * w[0], c[1] + i * h * u[1] + j * h * w[1])
            for i in (-1, 1) for j in (-1, 1)]


def zmax(xs):
    m = Z(xs[0])
    for x in xs[1:]:
        if (Z(x) - m).sgn() > 0:
            m = Z(x)
    return m


def zmin(xs):
    m = Z(xs[0])
    for x in xs[1:]:
        if (Z(x) - m).sgn() < 0:
            m = Z(x)
    return m


def directed_sep(n, mov, obs):
    """True iff min over obstacle of n.w  >=  max over moving square of n.v (obstacle on +n side)."""
    return ge0(zmin([dot(n, w) for w in corners(*obs)]) - zmax([dot(n, v) for v in corners(*mov)]))


def branch_bits(mov, obs):
    """8 directed separations in the SOLVER'S ROW ORDER:
    fixed-owned  n = -u_o, +u_o, -J u_o, +J u_o ; moving-owned n = +u, +v, -u, -v (v = J u)."""
    uo = obs[1]
    u = mov[1]
    v = rot(u)
    ns = [(-uo[0], -uo[1]), (uo[0], uo[1]), (-rot(uo)[0], -rot(uo)[1]), rot(uo),
          u, v, (-u[0], -u[1]), (-v[0], -v[1])]
    return [directed_sep(n, mov, obs) for n in ns]


def compatible(mov, obs):
    return any(branch_bits(mov, obs))


def inside(sq, L):
    return all(ge0(z) and ge0(Z(L) - z) for v in corners(*sq) for z in v)


def in_box(c, box):
    if box is None:
        return True
    x0, x1, y0, y1 = map(F, box)
    return ge0(Z(c[0]) - x0) and ge0(Z(x1) - c[0]) and ge0(Z(c[1]) - y0) and ge0(Z(y1) - c[1])


def obstacle(o):
    u = (F(o['cos']), F(o['sin']))
    req(u[0] ** 2 + u[1] ** 2 == 1, 'non-unit obstacle frame')
    k = F(o.get('side', '1'))
    req(k > 0, 'side')
    return ((F(o['x']), F(o['y'])), u, k)


def frame(q):
    q = Z(q)
    den = 1 + q * q
    return ((1 - q * q) / den, (2 * q) / den)


def admissible(inst, q, centre):
    a = F(inst.get('moving_side', '1'))
    mov = ((Z(centre[0]), Z(centre[1])), frame(q), a)
    return (inside(mov, F(inst['L'])) and in_box(mov[0], inst.get('centre_box'))
            and all(compatible(mov, obstacle(o)) for o in inst['obstacles']))


# ---------------- polynomials (ascending coefficients) ----------------

def peval(p, x):
    acc = Z(0) if isinstance(x, Q2) else F(0)
    for c in reversed(p):
        acc = acc * x + F(c)
    return acc


def trim(p):
    p = [F(c) for c in p]
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p


def pmul(p, q):
    out = [F(0)] * (len(p) + len(q) - 1)
    for i, x in enumerate(p):
        for j, y in enumerate(q):
            out[i + j] += F(x) * F(y)
    return trim(out)


def div_lin(p, r):
    """exact division of p by (x - r); raises if r is not a root."""
    desc = [F(c) for c in reversed(p)]
    out = [desc[0]]
    for c in desc[1:]:
        out.append(c + out[-1] * r)
    req(out.pop() == 0, 'div_lin: not a root')
    return list(reversed(out))


def _divs(n):
    n = abs(n)
    req(0 < n < 10 ** 10, 'divisor range')
    return sorted({i for i in range(1, isqrt(n) + 1) if n % i == 0} |
                  {n // i for i in range(1, isqrt(n) + 1) if n % i == 0})


def real_roots(p):
    """Distinct real roots (Q2) of a rational polynomial whose non-rational part has degree <= 2."""
    p = trim(p)
    req(len(p) > 1, 'constant polynomial')
    out = []
    while len(p) > 1:
        if p[0] == 0:
            out.append(F(0))
            p = p[1:]
            continue
        den = 1
        for c in p:
            den = den * c.denominator // __import__('math').gcd(den, c.denominator)
        z = [int(c * den) for c in p]
        found = None
        for a in _divs(z[0]):
            for b in _divs(z[-1]):
                for r in (F(a, b), F(-a, b)):
                    if peval(p, r) == 0:
                        found = r
                        break
                if found is not None:
                    break
            if found is not None:
                break
        if found is None:
            break
        out.append(found)
        p = div_lin(p, found)
    res = [Q2(r) for r in sorted(set(out))]
    if len(p) == 1:
        return res
    req(len(p) == 3, 'irrational factor of degree %d not supported' % (len(p) - 1))
    c0, c1, c2 = p
    disc = c1 * c1 - 4 * c0 * c2
    if disc < 0:
        return res
    req(not is_sq(disc), 'rational roots left in quadratic')
    return res + [Q2(-c1 / (2 * c2), -1 / (2 * c2), disc), Q2(-c1 / (2 * c2), 1 / (2 * c2), disc)]
