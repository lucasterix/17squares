"""chk_kfield.py -- independent arithmetic for the e1-contacts check (worker e1-contacts-check).

Stdlib only.  Written without reading or importing the producer's kexact.py.

Two independent representations of E1 (archive root_exact2.py formulas, parsed with an own AST
evaluator -- no exec/eval of the archive text):

  * EXACT: K = Q[t]/(P_t) with elements stored as (integer coefficient list, positive integer
    denominator).  P_t is monic with integer coefficients, so reduction keeps integers.
    An element is declared ZERO only if its reduced numerator is the zero polynomial (this is
    sound: then its value at t0 is 0 whatever the factorisation of P_t).
  * ENCLOSURE: fixed-point interval arithmetic with outward rounding at scale 2^-S
    (integers lo <= value * 2^S <= hi).  Used (a) by interval Horner on the K representative and
    (b) by direct interval evaluation of the ORIGINAL rational formulas (no reduction mod P_t),
    as a cross-check of the exact reduction and inversion.

t0: the root of P_t in [3/8, 1/2]; uniqueness proved by an exact Sturm sequence (Fractions),
enclosure by exact integer bisection to width 2^-S.
"""
import ast
import os
from fractions import Fraction as Fr
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
ARCH = os.path.join(ROOT, 'archive', 'legacy_workspace')

S = 1400          # fixed-point scale (bits)
ONE_S = 1 << S


# ============================================================ fixed-point intervals
def _fdiv(a, b):          # floor(a / b), b > 0
    return a // b


def _cdiv(a, b):          # ceil(a / b), b > 0
    return -((-a) // b)


class I:
    """closed interval [lo, hi] * 2^-S, lo <= hi integers; outward rounding everywhere."""
    __slots__ = ('lo', 'hi')

    def __init__(self, lo, hi):
        assert lo <= hi
        self.lo, self.hi = lo, hi

    @staticmethod
    def const(q):
        q = Fr(q)
        return I(_fdiv(q.numerator << S, q.denominator), _cdiv(q.numerator << S, q.denominator))

    def __add__(self, o):
        if not isinstance(o, I):
            o = I.const(o)
        return I(self.lo + o.lo, self.hi + o.hi)

    __radd__ = __add__

    def __neg__(self):
        return I(-self.hi, -self.lo)

    def __sub__(self, o):
        if not isinstance(o, I):
            o = I.const(o)
        return I(self.lo - o.hi, self.hi - o.lo)

    def __rsub__(self, o):
        return (-self) + o

    def __mul__(self, o):
        if not isinstance(o, I):
            o = I.const(o)
        p = (self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi)
        return I(min(p) >> S, _cdiv(max(p), ONE_S))

    __rmul__ = __mul__

    def inv(self):
        assert self.lo > 0 or self.hi < 0, 'interval division by an interval containing 0'
        a, b = self.lo, self.hi
        s2 = 1 << (2 * S)
        # 1/x decreasing on each sign branch
        return I(_fdiv(s2, b), _cdiv(s2, a))

    def __truediv__(self, o):
        if not isinstance(o, I):
            o = I.const(o)
        return self * o.inv()

    def __rtruediv__(self, o):
        return I.const(o) * self.inv()

    def __pow__(self, n):
        r = I.const(1)
        for _ in range(n):
            r = r * self
        return r

    def sign(self):
        if self.lo > 0:
            return 1
        if self.hi < 0:
            return -1
        return None

    def width(self):
        return Fr(self.hi - self.lo, ONE_S)

    def lo_f(self):
        return Fr(self.lo, ONE_S)

    def hi_f(self):
        return Fr(self.hi, ONE_S)

    def mid(self):
        return Fr(self.lo + self.hi, 2 * ONE_S)

    def contains0(self):
        return self.lo <= 0 <= self.hi

    def meets(self, o):
        return self.lo <= o.hi and o.lo <= self.hi

    def __repr__(self):
        return '[%.20e, %.20e]' % (float(self.lo_f()), float(self.hi_f()))


def imax(a, b):
    return I(max(a.lo, b.lo), max(a.hi, b.hi))


def imin(a, b):
    return I(min(a.lo, b.lo), min(a.hi, b.hi))


def dec(q, digits=22):
    """decimal string of a Fraction, truncated toward -inf (only for display)."""
    q = Fr(q)
    neg = q < 0
    q = abs(q)
    ip = q.numerator // q.denominator
    fp = q - ip
    ds = str((fp * 10 ** digits).numerator // (fp * 10 ** digits).denominator).rjust(digits, '0')
    return ('-' if neg else '') + str(ip) + '.' + ds


# ============================================================ parse the archive formulas
def load_archive_source():
    with open(os.path.join(ARCH, 'root_exact2.py'), encoding='utf-8') as fh:
        return fh.read()


def archive_assignments(src):
    """top-level simple assignments name -> AST value (last wins)."""
    tree = ast.parse(src)
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            out[node.targets[0].id] = node.value
    return out


class Evaluator:
    """evaluates the archive's sympy-style expressions in a given backend (no exec/eval)."""

    def __init__(self, backend, env):
        self.B = backend
        self.env = env

    def ev(self, n):
        B = self.B
        if isinstance(n, ast.Constant):
            assert isinstance(n.value, int)
            return B.const(Fr(n.value))
        if isinstance(n, ast.Name):
            return self.env[n.id]
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            return B.neg(self.ev(n.operand))
        if isinstance(n, ast.BinOp):
            if isinstance(n.op, ast.Pow):
                assert isinstance(n.right, ast.Constant) and isinstance(n.right.value, int)
                return B.pow(self.ev(n.left), n.right.value)
            a, b = self.ev(n.left), self.ev(n.right)
            if isinstance(n.op, ast.Add):
                return B.add(a, b)
            if isinstance(n.op, ast.Sub):
                return B.sub(a, b)
            if isinstance(n.op, ast.Mult):
                return B.mul(a, b)
            if isinstance(n.op, ast.Div):
                return B.div(a, b)
            raise ValueError('op')
        if isinstance(n, ast.Call):
            f = n.func
            if isinstance(f, ast.Attribute) and f.attr == 'Rational':
                p, q = n.args
                return B.const(Fr(p.value, q.value))
            if isinstance(f, ast.Name) and f.id == 'K':
                return self.ev(n.args[0])
            raise ValueError('call %s' % ast.dump(f))
        if isinstance(n, (ast.Tuple, ast.List)):
            return [self.ev(e) for e in n.elts]
        raise ValueError('node %s' % ast.dump(n))


FORMULA_ORDER = ['T2', 'D', 'L', 'c', 's', 'c7', 's7', 'x3', 'y3', 'x8', 'y8', 'x0', 'y0', 'x5', 'y5',
                 'x13', 'y13', 'x4', 'y4', 'x7', 'y7', 'y15', 'x10', 'H']


def build_e1(backend, tval):
    """returns dict with L, sq = [(x, y, c, s)] * 17 and W in the backend."""
    src = load_archive_source()
    A = archive_assignments(src)
    env = {'t': tval, 'ONE': backend.const(Fr(1)), 'ZERO': backend.const(Fr(0))}
    E = Evaluator(backend, env)
    env['W'] = E.ev(A['W'])
    for nm in FORMULA_ORDER:
        env[nm] = E.ev(A[nm])
    sq = E.ev(A['SQ'])
    assert len(sq) == 17 and all(len(q) == 4 for q in sq)
    return {'L': env['L'], 'sq': [tuple(q) for q in sq], 'W': env['W'], 'env': env}


def archive_pt_coeffs():
    A = archive_assignments(load_archive_source())
    desc = ast.literal_eval(A['Pt_coeffs'])
    desc2 = ast.literal_eval(A['_PT_DESC'])
    assert desc == desc2
    return desc


# ============================================================ K = Q[t]/(P_t)
PT_DESC = archive_pt_coeffs()
DEG = len(PT_DESC) - 1
assert DEG == 18 and PT_DESC[0] == 1
PT = list(reversed(PT_DESC))        # ascending, PT[18] = 1


def _norm(a, d):
    g = d
    for x in a:
        if x:
            g = gcd(g, x)
            if g == 1:
                break
    if g != 1:
        a = [x // g for x in a]
        d //= g
    return a, d


class Kel:
    __slots__ = ('a', 'd', '_enc')

    def __init__(self, a, d=1):
        if d < 0:
            a, d = [-x for x in a], -d
        a = list(a) + [0] * (DEG - len(a))
        self.a, self.d = _norm(a, d)
        self._enc = None

    @staticmethod
    def const(q):
        q = Fr(q)
        return Kel([q.numerator], q.denominator)

    def is_zero(self):
        return not any(self.a)

    def __add__(self, o):
        if not isinstance(o, Kel):
            o = Kel.const(o)
        return Kel([x * o.d + y * self.d for x, y in zip(self.a, o.a)], self.d * o.d)

    __radd__ = __add__

    def __neg__(self):
        return Kel([-x for x in self.a], self.d)

    def __sub__(self, o):
        if not isinstance(o, Kel):
            o = Kel.const(o)
        return Kel([x * o.d - y * self.d for x, y in zip(self.a, o.a)], self.d * o.d)

    def __rsub__(self, o):
        return (-self) + o

    def __mul__(self, o):
        if not isinstance(o, Kel):
            o = Fr(o)
            return Kel([x * o.numerator for x in self.a], self.d * o.denominator)
        r = [0] * (2 * DEG - 1)
        for i, x in enumerate(self.a):
            if x:
                for j, y in enumerate(o.a):
                    if y:
                        r[i + j] += x * y
        for k in range(2 * DEG - 2, DEG - 1, -1):
            cf = r[k]
            if cf:
                base = k - DEG
                for i in range(DEG):
                    if PT[i]:
                        r[base + i] -= cf * PT[i]
                r[k] = 0
        return Kel(r[:DEG], self.d * o.d)

    __rmul__ = __mul__

    def inv(self):
        return kinv(self)

    def __truediv__(self, o):
        if not isinstance(o, Kel):
            o = Fr(o)
            return Kel([x * o.denominator for x in self.a], self.d * o.numerator)
        return self * o.inv()

    def enc(self):
        """interval enclosure of the value at t0 (interval Horner on the representative)."""
        if self._enc is None:
            self._enc = horner_enc(self.a, self.d)
        return self._enc

    def sign(self):
        if self.is_zero():
            return 0
        sg = self.enc().sign()
        if sg is None:
            raise ArithmeticError('nonzero K element with enclosure containing 0 (increase S)')
        return sg

    def approx(self):
        return self.enc().mid()


# ---- polynomial helpers over Q (Fractions, ascending lists) for inversion and Sturm
def _ptrim(p):
    while p and p[-1] == 0:
        p.pop()
    return p


def _pdivmod(a, b):
    a = [Fr(x) for x in a]
    b = _ptrim([Fr(x) for x in b])
    q = [Fr(0)] * max(1, len(a) - len(b) + 1)
    a = _ptrim(a)
    while len(a) >= len(b) and a:
        cf = a[-1] / b[-1]
        sh = len(a) - len(b)
        q[sh] = cf
        for i, y in enumerate(b):
            a[sh + i] -= cf * y
        a.pop()
        _ptrim(a)
    return _ptrim(q), a


def _pmul(a, b):
    if not a or not b:
        return []
    r = [Fr(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            r[i + j] += x * y
    return _ptrim(r)


def _psub(a, b):
    n = max(len(a), len(b))
    return _ptrim([(a[i] if i < len(a) else 0) - (b[i] if i < len(b) else 0) for i in range(n)])


def kinv(x):
    """inverse in Q[t]/(P_t) by the extended Euclidean algorithm; asserts gcd(x, P_t) = 1."""
    a = _ptrim([Fr(v, x.d) for v in x.a])
    assert a, 'inverse of zero'
    r0, r1 = [Fr(v) for v in PT], a
    s0, s1 = [], [Fr(1)]          # coefficients of x: r_i = s_i * x mod P_t
    while len(r1) > 1:
        q, r = _pdivmod(r0, r1)
        r0, r1 = r1, r
        s0, s1 = s1, _psub(s0, _pmul(q, s1))
        assert r1, 'x shares a factor with P_t (not invertible)'
    c = r1[0]
    inv_poly = [v / c for v in s1]
    _, rem = _pdivmod(inv_poly, PT)
    den = 1
    for v in rem:
        den = den * v.denominator // gcd(den, v.denominator)
    out = Kel([int(v * den) for v in rem], den)
    chk = out * x - Kel.const(1)
    assert chk.is_zero(), 'inverse check failed'
    return out


# ============================================================ t0
def pt_sign_at(q):
    q = Fr(q)
    num, den = q.numerator, q.denominator
    v = 0
    for k, cf in enumerate(PT_DESC):
        v = v * num + cf * den ** k
    return (v > 0) - (v < 0)


def sturm_count(a, b):
    """number of distinct real roots of P_t in (a, b] via an exact Sturm sequence."""
    p0 = [Fr(v) for v in PT]
    p1 = _ptrim([Fr(i * v) for i, v in enumerate(PT)][1:])
    seq = [p0, p1]
    while len(seq[-1]) > 1:
        _, r = _pdivmod(seq[-2], seq[-1])
        if not r:
            break
        seq.append([-v for v in r])

    def ev(p, x):
        v = Fr(0)
        for cf in reversed(p):
            v = v * x + cf
        return v

    def changes(x):
        sg = [ev(p, x) for p in seq]
        sg = [v for v in sg if v != 0]
        return sum(1 for u, w in zip(sg, sg[1:]) if (u > 0) != (w > 0))

    return changes(Fr(a)) - changes(Fr(b)), len(seq)


def t0_enclosure():
    a, b = Fr(3, 8), Fr(1, 2)
    sa, sb = pt_sign_at(a), pt_sign_at(b)
    assert sa * sb < 0, 'no sign change on [3/8, 1/2]'
    lo = (a.numerator << S) // a.denominator
    hi = (b.numerator << S) // b.denominator

    pw = [ONE_S ** k for k in range(DEG + 1)]

    def sg(m):
        v = 0
        for k, cf in enumerate(PT_DESC):
            v = v * m + cf * pw[k]
        return (v > 0) - (v < 0)

    slo = sg(lo)
    assert slo == sa
    while hi - lo > 1:
        mid = (lo + hi) // 2
        sm = sg(mid)
        if sm == 0:
            return I(mid, mid), sa, sb
        if sm == slo:
            lo = mid
        else:
            hi = mid
    return I(lo, hi), sa, sb


T0, _SA, _SB = t0_enclosure()


def horner_enc(a, d):
    """enclosure of (sum a_i t0^i) / d by interval Horner at T0 (t0 > 0)."""
    tl, th = T0.lo, T0.hi
    assert tl > 0
    lo = hi = 0
    for cf in reversed(a):
        # [lo, hi] * [tl, th] with t > 0
        if lo >= 0:
            nlo, nhi = lo * tl, hi * th
        elif hi <= 0:
            nlo, nhi = lo * th, hi * tl
        else:
            nlo, nhi = lo * th, hi * th
        lo = (nlo >> S) + (cf << S)
        hi = _cdiv(nhi, ONE_S) + (cf << S)
    return I(_fdiv(lo, d), _cdiv(hi, d))


# ============================================================ backends for the evaluator
class KBackend:
    @staticmethod
    def const(q):
        return Kel.const(q)

    @staticmethod
    def add(a, b):
        return a + b

    @staticmethod
    def sub(a, b):
        return a - b

    @staticmethod
    def mul(a, b):
        return a * b

    @staticmethod
    def div(a, b):
        return a * kinv(b)

    @staticmethod
    def neg(a):
        return -a

    @staticmethod
    def pow(a, n):
        r = Kel.const(1)
        for _ in range(n):
            r = r * a
        return r


class IBackend:
    @staticmethod
    def const(q):
        return I.const(q)

    @staticmethod
    def add(a, b):
        return a + b

    @staticmethod
    def sub(a, b):
        return a - b

    @staticmethod
    def mul(a, b):
        return a * b

    @staticmethod
    def div(a, b):
        return a / b

    @staticmethod
    def neg(a):
        return -a

    @staticmethod
    def pow(a, n):
        return a ** n


def e1_exact():
    return build_e1(KBackend, Kel([0, 1], 1))


def e1_direct_interval():
    return build_e1(IBackend, T0)
