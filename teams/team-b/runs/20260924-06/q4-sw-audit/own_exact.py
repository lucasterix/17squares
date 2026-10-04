"""q4-sw-audit: the auditor's OWN exact arithmetic and geometry.

Written by the non-author auditor. It imports neither solver.py nor
rational_poly.py.  Stdlib only, exact Fractions, explicit raises.

Contents
- Ext: numbers a + b*sqrt(d) (d a fixed positive rational non-square, or b = 0).
- vertex-projection SAT compatibility of two closed squares (contact allowed),
  containment in [0,L]^2 and centre-box membership, all over Ext.
- parsing and exact verification of a solver witness (rational q, or q a root
  of an integer polynomial that splits over Q into linear and quadratic factors).
"""
from fractions import Fraction as F
from math import isqrt, gcd


class AuditError(Exception):
    pass


def need(cond, msg):
    if not cond:
        raise AuditError(msg)


def is_rational_square(r):
    r = F(r)
    if r < 0:
        return False
    n, m = r.numerator, r.denominator
    return isqrt(n) ** 2 == n and isqrt(m) ** 2 == m


class Ext:
    """a + b*sqrt(d). d is None for plain rationals."""
    __slots__ = ('a', 'b', 'd')

    def __init__(self, a, b=0, d=None):
        self.a = F(a)
        self.b = F(b)
        self.d = None if d is None else F(d)
        if self.d is None:
            need(self.b == 0, 'Ext without d must have b = 0')
        else:
            need(self.d > 0 and not is_rational_square(self.d), 'd must be a positive non-square')

    @staticmethod
    def lift(x, d):
        if isinstance(x, Ext):
            return x
        return Ext(x, 0, d)

    def _d(self, o):
        if self.d is None:
            return o.d
        if o.d is None:
            return self.d
        need(self.d == o.d, 'mixed quadratic fields')
        return self.d

    def __add__(self, o):
        o = Ext.lift(o, self.d)
        d = self._d(o)
        return Ext(self.a + o.a, self.b + o.b, d)
    __radd__ = __add__

    def __neg__(self):
        return Ext(-self.a, -self.b, self.d)

    def __sub__(self, o):
        return self + (-Ext.lift(o, self.d))

    def __rsub__(self, o):
        return Ext.lift(o, self.d) - self

    def __mul__(self, o):
        o = Ext.lift(o, self.d)
        d = self._d(o)
        dd = d if d is not None else 0
        return Ext(self.a * o.a + self.b * o.b * dd, self.a * o.b + self.b * o.a, d)
    __rmul__ = __mul__

    def norm(self):
        return self.a * self.a - self.b * self.b * (self.d or 0)

    def __truediv__(self, o):
        o = Ext.lift(o, self.d)
        d = self._d(o)
        n = o.norm()
        need(n != 0, 'division by zero in Ext')
        conj = Ext(o.a, -o.b, d)
        p = self * conj
        return Ext(p.a / n, p.b / n, d)

    def __rtruediv__(self, o):
        return Ext.lift(o, self.d) / self

    def sign(self):
        a, b = self.a, self.b
        if b == 0 or self.d is None:
            return (a > 0) - (a < 0)
        if a == 0:
            return (b > 0) - (b < 0)
        if a > 0 and b > 0:
            return 1
        if a < 0 and b < 0:
            return -1
        t = a * a - b * b * self.d
        s = (t > 0) - (t < 0)
        need(s != 0, 'impossible: sqrt(d) rational')
        return s if a > 0 else -s

    def cmp(self, o):
        return (self - o).sign()

    def approx(self):
        """Decimal string for DISPLAY ONLY (never used in a decision)."""
        if self.d is None or self.b == 0:
            return str(float(self.a))
        return str(float(self.a) + float(self.b) * float(self.d) ** 0.5)

    def __repr__(self):
        if self.d is None or self.b == 0:
            return str(self.a)
        return '(%s)+(%s)*sqrt(%s)' % (self.a, self.b, self.d)


def E(x):
    return x if isinstance(x, Ext) else Ext(x)


def maxe(xs):
    m = xs[0]
    for x in xs[1:]:
        if E(x).cmp(E(m)) > 0:
            m = x
    return m


def mine(xs):
    m = xs[0]
    for x in xs[1:]:
        if E(x).cmp(E(m)) < 0:
            m = x
    return m


# ---------------- geometry (vertex projections) ----------------

def J(v):
    return (-v[1], v[0])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def vertices(c, u, side):
    """The four vertices c +- (side/2) u +- (side/2) Ju."""
    h = F(side) / 2
    ju = J(u)
    out = []
    for s in (-1, 1):
        for t in (-1, 1):
            out.append((c[0] + h * s * u[0] + h * t * ju[0], c[1] + h * s * u[1] + h * t * ju[1]))
    return out


def separated_along(n, va, vb):
    pa = [E(dot(n, v)) for v in va]
    pb = [E(dot(n, v)) for v in vb]
    return E(maxe(pa)).cmp(E(mine(pb))) <= 0 or E(maxe(pb)).cmp(E(mine(pa))) <= 0


def compatible(sq1, sq2):
    """Closed squares (centre, unit frame, side); interiors disjoint iff some
    edge normal of either square weakly separates their vertex projections."""
    (c1, u1, k1), (c2, u2, k2) = sq1, sq2
    va, vb = vertices(c1, u1, k1), vertices(c2, u2, k2)
    for n in (u1, J(u1), u2, J(u2)):
        if separated_along(n, va, vb):
            return True
    return False


def contained(sq, L):
    for v in vertices(*sq):
        for z in v:
            if E(z).sign() < 0 or E(E(L) - z).sign() < 0:
                return False
    return True


def in_box(c, box):
    if box is None:
        return True
    x0, x1, y0, y1 = map(F, box)
    return (E(c[0] - x0).sign() >= 0 and E(x1 - c[0]).sign() >= 0 and
            E(c[1] - y0).sign() >= 0 and E(y1 - c[1]).sign() >= 0)


def parse_obstacle(o):
    c, s = F(o['cos']), F(o['sin'])
    need(c * c + s * s == 1, 'obstacle frame is not an exact unit vector')
    k = F(o.get('side', '1'))
    need(k > 0, 'nonpositive side')
    return ((F(o['x']), F(o['y'])), (c, s), k)


def frame_from_q(q):
    one = E(1)
    qq = E(q) * E(q)
    den = one + qq
    return ((one - qq) / den, (E(2) * E(q)) / den)


def full_check(inst, centre, u):
    """Exact admissibility of moving square (centre, frame u) for an instance."""
    a = F(inst.get('moving_side', '1'))
    L = F(inst['L'])
    mv = (centre, u, a)
    rep = {'contained': contained(mv, L), 'in_box': in_box(centre, inst.get('centre_box')),
           'obstacles_compatible': []}
    for o in inst['obstacles']:
        rep['obstacles_compatible'].append(compatible(mv, parse_obstacle(o)))
    rep['admissible'] = rep['contained'] and rep['in_box'] and all(rep['obstacles_compatible'])
    return rep


# ---------------- own polynomial helpers ----------------

def pev(p, x):
    """Evaluate ascending-coefficient polynomial p at x (Fraction or Ext)."""
    v = E(0) if isinstance(x, Ext) else F(0)
    for coef in reversed(p):
        v = v * x + F(coef)
    return v


def pdiv_linear(p, r):
    """Divide p by (x - r) exactly (r rational root); ascending coefficients."""
    n = len(p) - 1
    desc = list(reversed([F(c) for c in p]))
    out = [desc[0]]
    for c in desc[1:]:
        out.append(c + out[-1] * r)
    rem = out.pop()
    need(rem == 0, 'not a root')
    return list(reversed(out))


def divisors(n):
    n = abs(n)
    need(n > 0, 'zero')
    need(n < 10 ** 12, 'coefficient too large for divisor enumeration')
    ds = set()
    i = 1
    while i * i <= n:
        if n % i == 0:
            ds.add(i)
            ds.add(n // i)
        i += 1
    return ds


def real_roots_split(p):
    """All real roots of an integer polynomial that splits over Q into factors of
    degree <= 2.  Returns list of Ext (with multiplicity removed).  Raises if a
    factor of degree >= 3 without rational roots remains (unsupported)."""
    p = [F(c) for c in p]
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    roots = []
    changed = True
    while changed and len(p) > 1:
        changed = False
        if p[0] == 0:
            roots.append(F(0))
            p = p[1:]
            changed = True
            continue
        den = 1
        for c in p:
            den = den * c.denominator // gcd(den, c.denominator)
        z = [int(c * den) for c in p]
        for num in sorted(divisors(z[0])):
            for dd in sorted(divisors(z[-1])):
                for sg in (1, -1):
                    r = F(sg * num, dd)
                    if pev(p, r) == 0:
                        roots.append(r)
                        p = pdiv_linear(p, r)
                        changed = True
                        break
                if changed:
                    break
            if changed:
                break
    deg = len(p) - 1
    out = []
    for r in set(roots):
        out.append(Ext(r))
    if deg <= 0:
        return out
    if deg == 2:
        c0, c1, c2 = p
        disc = c1 * c1 - 4 * c2 * c0
        if disc < 0:
            return out
        if is_rational_square(disc):
            raise AuditError('quadratic factor with rational roots left over')
        d = disc
        out.append(Ext(-c1 / (2 * c2), F(1) / (2 * c2), d))
        out.append(Ext(-c1 / (2 * c2), F(-1) / (2 * c2), d))
        return out
    raise AuditError('unsupported: irreducible factor of degree %d' % deg)


def witness_pose(w):
    """Return (q, centre, description) as Ext values from a solver witness."""
    if 'q' in w:
        q = F(w['q'])
        centre = (F(w['x']), F(w['y']))
        need(F(w['cos']) == (1 - q * q) / (1 + q * q) and F(w['sin']) == 2 * q / (1 + q * q),
             'witness cos/sin inconsistent with q')
        return E(q), (E(centre[0]), E(centre[1])), 'rational'
    qa = w['q_algebraic']
    poly = [int(c) for c in qa['polynomial_ascending']]
    lo, hi = map(F, qa['isolating_interval'])
    rts = real_roots_split(poly)
    inside = [r for r in rts if r.cmp(E(lo)) > 0 and r.cmp(E(hi)) < 0]
    need(len(inside) == 1, 'isolating interval does not isolate exactly one root: %d' % len(inside))
    q = inside[0]
    need(pev(poly, q).sign() == 0, 'root check failed')
    den = [F(c) for c in w['coordinate_denominator']]
    xn = [F(c) for c in w['x_numerator']]
    yn = [F(c) for c in w['y_numerator']]
    dq = pev(den, q)
    need(dq.sign() != 0, 'coordinate denominator vanishes at q')
    return q, (pev(xn, q) / dq, pev(yn, q) / dq), 'algebraic (%s)' % repr(q)


def verify_witness(inst, w):
    q, centre, kind = witness_pose(w)
    need(E(q).sign() >= 0 and E(1 - q).sign() >= 0, 'q outside [0,1]')
    u = frame_from_q(q)
    rep = full_check(inst, centre, u)
    rep['q'] = repr(q)
    rep['q_display_only'] = E(q).approx()
    rep['centre'] = [repr(centre[0]), repr(centre[1])]
    rep['kind'] = kind
    return rep
