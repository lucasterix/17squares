"""ak.py -- rti-adv's own exact arithmetic (independent of the producer's kfield.py / cap_kernel.py).

Python 3.12 standard library only.  Never run with -O is irrelevant here: every certificate check
raises CertFail / RuntimeError explicitly (no assert-only certificates).

1. Number field K = Q[t]/(P_t).  P_t is read from archive/legacy_workspace/root_exact2.py
   (line 'Pt_coeffs = [...]', descending, monic, degree 18).  An element is (num, den):
   num = tuple of 18 ints (ascending powers of t), den > 0 int, gcd-normalised.
   * zero test: num == 0 (then the value is 0 exactly).
   * sign test (a DIFFERENT enclosure from the producer's mean-value bound): monotone split.
     With t0 in [a, b] = [A/2^k, (A+1)/2^k], 0 < a:  N = N+ - N- (N+/N- non-negative coefficients),
     both increasing on (0, inf), so  N+(a) - N-(b) <= N(t0) <= N+(b) - N-(a).
     The bracket comes from exact bisection of P_t (strict opposite signs at both ends).
     Uniqueness of the root in [3/8, 1/2] is proved in root_unique() by showing P_t' has no zero
     there (monotone-split enclosures on a dyadic subdivision), so t0 is the archive's t0.
     If the enclosure never excludes 0 at the maximal precision: RuntimeError (never a guess).
   * inverse: extended Euclid over Q (RuntimeError if gcd(N, P_t) is not constant).
2. Jet p + q*tau (p, q rational or in K) for EXACT translation families on (0, TAU0]:
   every sign must agree at tau -> 0+ (lexicographic) and at tau = TAU0, else StructBreak.
   An affine function with the same strict sign at 0+ and TAU0 keeps it on (0, TAU0];
   p = q = 0 is identically zero.  Products/quotients are only allowed with a tau-free factor
   (explicit raise otherwise), so every derived quantity stays exactly affine in tau.
"""
from fractions import Fraction as Fr
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
ARCH = os.path.join(ROOT, 'archive', 'legacy_workspace')


class CertFail(Exception):
    pass


def need(cond, msg):
    if not cond:
        raise CertFail(msg)


def _read_pt():
    src = open(os.path.join(ARCH, 'root_exact2.py'), encoding='utf-8').read()
    m = re.search(r'^Pt_coeffs\s*=\s*\[([^\]]*)\]', src, re.M)
    need(m is not None, 'Pt_coeffs not found in archive')
    desc = [int(x) for x in m.group(1).split(',')]
    need(len(desc) == 19 and desc[0] == 1, 'P_t not monic of degree 18')
    return desc


PT_DESC = _read_pt()
PA = tuple(reversed(PT_DESC))  # ascending, PA[18] = 1
DEG = 18

# t^k mod P_t for k = 18..34 (integer vectors, P_t monic)
_RED = {}
_cur = [-c for c in PA[:DEG]]  # t^18 = -sum_{i<18} PA[i] t^i
_RED[DEG] = tuple(_cur)
for _k in range(DEG + 1, 2 * DEG - 1):
    prev = _RED[_k - 1]
    top = prev[DEG - 1]
    nxt = [0] + list(prev[:DEG - 1])
    if top:
        for i in range(DEG):
            nxt[i] += top * _RED[DEG][i]
    _RED[_k] = tuple(nxt)


def _pval_scaled(A, k, coeffs_asc):
    """2^(k*(n-1)) * p(A/2^k) for p of degree n-1 (exact integer)."""
    n = len(coeffs_asc)
    s = 0
    for i, c in enumerate(coeffs_asc):
        if c:
            s += c * A ** i * (1 << (k * (n - 1 - i)))
    return s


class _Bracket:
    """t0 in [A/2^k, (A+1)/2^k]; P_t has strict opposite signs at the two ends."""

    def __init__(self):
        self.A, self.k = 3, 3  # [3/8, 4/8]
        lo = _pval_scaled(3, 3, PA)
        hi = _pval_scaled(4, 3, PA)
        need(lo != 0 and hi != 0 and (lo > 0) != (hi > 0), 'no sign change of P_t on [3/8,1/2]')
        self.slo = lo > 0
        self.tables = {}

    def refine_to(self, k):
        while self.k < k:
            A2, k2 = 2 * self.A + 1, self.k + 1
            v = _pval_scaled(A2, k2, PA)
            if v == 0:
                raise RuntimeError('dyadic root of P_t')
            if (v > 0) == self.slo:
                self.A = A2
            else:
                self.A = 2 * self.A
            self.k = k2

    def table(self, k):
        """(k, PAtab, PBtab): 2^(17k) a^i and 2^(17k) b^i, a = A/2^k, b = (A+1)/2^k."""
        if k not in self.tables:
            self.refine_to(k)
            A = self.A >> (self.k - k)  # coarser bracket containing the fine one
            # [A/2^k, (A+1)/2^k] contains [self.A/2^self.k, (self.A+1)/2^self.k]
            ta = tuple(A ** i * (1 << (k * (DEG - 1 - i))) for i in range(DEG))
            tb = tuple((A + 1) ** i * (1 << (k * (DEG - 1 - i))) for i in range(DEG))
            self.tables[k] = (A, ta, tb)
        return self.tables[k]


BR = _Bracket()
PRECS = (64, 192, 512, 1536, 4608)


def poly_sign(num):
    """exact sign of sum num_i t0^i (num: ints)."""
    if not any(num):
        return 0
    for k in PRECS:
        A, ta, tb = BR.table(k)
        lo = 0
        hi = 0
        for c, a, b in zip(num, ta, tb):
            if c > 0:
                lo += c * a
                hi += c * b
            elif c < 0:
                lo += c * b
                hi += c * a
        if lo > 0:
            return 1
        if hi < 0:
            return -1
    raise RuntimeError('sign undecided at maximal precision (value 0 with non-zero representative?)')


def poly_enclosure(num, k=512):
    A, ta, tb = BR.table(k)
    lo = hi = 0
    for c, a, b in zip(num, ta, tb):
        if c > 0:
            lo += c * a
            hi += c * b
        elif c < 0:
            lo += c * b
            hi += c * a
    s = 1 << (k * (DEG - 1))
    return Fr(lo, s), Fr(hi, s)


def root_unique():
    """P_t' has no zero on [3/8, 1/2] => P_t strictly monotone there => unique root."""
    dP = [i * PA[i] for i in range(1, len(PA))]  # ascending, degree 17
    # subdivide [3/8,1/2] into 2^m dyadic pieces; enclose P' on each by monotone split
    m = 6
    k = 3 + m
    sgn = None
    for j in range(3 << m, (4 << m)):
        a, b = j, j + 1  # a/2^k .. b/2^k
        lo = hi = 0
        n = len(dP)
        for i, c in enumerate(dP):
            wa = a ** i * (1 << (k * (n - 1 - i)))
            wb = b ** i * (1 << (k * (n - 1 - i)))
            if c > 0:
                lo += c * wa
                hi += c * wb
            elif c < 0:
                lo += c * wb
                hi += c * wa
        if lo > 0:
            s = 1
        elif hi < 0:
            s = -1
        else:
            return False
        if sgn is None:
            sgn = s
        elif s != sgn:
            return False
    return True


def _norm(num, den):
    if den < 0:
        num = [-x for x in num]
        den = -den
    g = den
    for x in num:
        if x:
            g = math.gcd(g, x)
            if g == 1:
                break
    if g > 1:
        num = [x // g for x in num]
        den //= g
    return tuple(num), den


class KE:
    __slots__ = ('n', 'd')

    def __init__(self, num, den=1, raw=False):
        if raw:
            self.n, self.d = num, den
        else:
            num = list(num) + [0] * (DEG - len(num))
            self.n, self.d = _norm(num, den)

    @staticmethod
    def c(q):
        q = Fr(q)
        return KE((q.numerator,) + (0,) * (DEG - 1), q.denominator, raw=True)

    @staticmethod
    def t():
        return KE((0, 1) + (0,) * (DEG - 2), 1, raw=True)

    def _k(self, o):
        if isinstance(o, KE):
            return o
        if isinstance(o, (int, Fr)):
            return KE.c(o)
        return None

    def __add__(self, o):
        o2 = self._k(o)
        if o2 is None:
            return NotImplemented
        if self.d == o2.d:
            return KE([x + y for x, y in zip(self.n, o2.n)], self.d)
        g = math.gcd(self.d, o2.d)
        a, b = o2.d // g, self.d // g
        return KE([x * a + y * b for x, y in zip(self.n, o2.n)], self.d * a)

    __radd__ = __add__

    def __neg__(self):
        return KE(tuple(-x for x in self.n), self.d, raw=True)

    def __sub__(self, o):
        o2 = self._k(o)
        if o2 is None:
            return NotImplemented
        return self + (-o2)

    def __rsub__(self, o):
        return (-self) + o

    def __mul__(self, o):
        if isinstance(o, int):
            return KE([x * o for x in self.n], self.d)
        if isinstance(o, Fr):
            return KE([x * o.numerator for x in self.n], self.d * o.denominator)
        if not isinstance(o, KE):
            return NotImplemented
        a, b = self.n, o.n
        r = [0] * (2 * DEG - 1)
        for i, x in enumerate(a):
            if x:
                for j, y in enumerate(b):
                    if y:
                        r[i + j] += x * y
        out = r[:DEG]
        for k in range(DEG, 2 * DEG - 1):
            c = r[k]
            if c:
                red = _RED[k]
                for i in range(DEG):
                    if red[i]:
                        out[i] += c * red[i]
        return KE(out, self.d * o.d)

    __rmul__ = __mul__

    def inv(self):
        if self.is_zero():
            raise ZeroDivisionError('KE: inverse of exact zero')
        a = [Fr(x) for x in self.n]
        while a and a[-1] == 0:
            a.pop()
        if len(a) == 1:
            return KE.c(Fr(self.d) / a[0])
        P = [Fr(x) for x in PA]
        r0, r1 = P, a
        s0, s1 = [], [Fr(1)]
        while len(r1) > 1:
            q, r = _pdivmod(r0, r1)
            r0, r1 = r1, r
            s0, s1 = s1, _psub(s0, _pmul(q, s1))
            if not r1:
                raise RuntimeError('KE: non-invertible (gcd with P_t non-constant)')
        u = [x / r1[0] for x in s1]
        den = 1
        for x in u:
            den = den * x.denominator // math.gcd(den, x.denominator)
        num = [int(x * den) for x in u] + [0] * (DEG - len(u))
        if len(num) > DEG:
            num = _reduce_long(num)
        return KE([x * self.d for x in num], den)

    def __truediv__(self, o):
        if isinstance(o, (int, Fr)):
            o = Fr(o)
            if o == 0:
                raise ZeroDivisionError
            return KE([x * o.denominator for x in self.n], self.d * o.numerator)
        if not isinstance(o, KE):
            return NotImplemented
        return self * inv_cached(o)

    def __rtruediv__(self, o):
        return KE.c(o) * inv_cached(self)

    def __pow__(self, e):
        r = KE.c(1)
        b = self
        while e:
            if e & 1:
                r = r * b
            b = b * b
            e >>= 1
        return r

    def is_zero(self):
        return not any(self.n)

    def sign(self):
        return poly_sign(self.n)

    def key(self):
        return (self.n, self.d)

    def enclosure(self, k=512):
        lo, hi = poly_enclosure(self.n, k)
        return lo / self.d, hi / self.d

    def approx(self, k=512):
        lo, hi = self.enclosure(k)
        return (lo + hi) / 2

    def __float__(self):
        return float(self.approx(192))

    def floor(self):
        g = math.floor(self.approx(192))
        for cand in (g - 1, g, g + 1):
            if (self - cand).sign() >= 0 and (self - (cand + 1)).sign() < 0:
                return cand
        raise RuntimeError('KE.floor')

    def __repr__(self):
        return f'KE~{float(self):.15g}'


def _reduce_long(num):
    num = list(num)
    out = num[:DEG] + [0] * max(0, DEG - len(num))
    for k in range(DEG, len(num)):
        c = num[k]
        if c:
            for i in range(DEG):
                out[i] += c * _RED[k][i]
    return out


def _pdivmod(a, b):
    a = a[:]
    q = [Fr(0)] * max(1, len(a) - len(b) + 1)
    while len(a) >= len(b) and a:
        coef = a[-1] / b[-1]
        sh = len(a) - len(b)
        q[sh] = coef
        for j, bj in enumerate(b):
            a[sh + j] -= coef * bj
        while a and a[-1] == 0:
            a.pop()
    return q, a


def _pmul(a, b):
    if not a or not b:
        return []
    r = [Fr(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                r[i + j] += x * y
    while r and r[-1] == 0:
        r.pop()
    return r


def _psub(a, b):
    n = max(len(a), len(b))
    r = [(a[i] if i < len(a) else Fr(0)) - (b[i] if i < len(b) else Fr(0)) for i in range(n)]
    while r and r[-1] == 0:
        r.pop()
    return r


_INV = {}


def inv_cached(x):
    if isinstance(x, KE):
        k = x.key()
        if k not in _INV:
            _INV[k] = x.inv()
        return _INV[k]
    return 1 / Fr(x)


# ----------------------------------------------------------------------------- generic base ops
def bsign(x):
    if isinstance(x, KE):
        return x.sign()
    x = Fr(x)
    return (x > 0) - (x < 0)


def bzero(x):
    if isinstance(x, KE):
        return x.is_zero()
    return x == 0


def bfloor(x):
    if isinstance(x, KE):
        return x.floor()
    return math.floor(Fr(x))


def bfloat(x):
    return float(x)


# ----------------------------------------------------------------------------- jets
class StructBreak(Exception):
    pass


class J:
    """p + q*tau on (0, TAU0] (exact translation family)."""
    __slots__ = ('p', 'q', 'T')

    def __init__(self, p, q, T):
        self.p, self.q, self.T = p, q, T

    def _j(self, o):
        if isinstance(o, J):
            if o.T != self.T:
                raise CertFail('mixed TAU0')
            return o
        return J(o, 0, self.T)

    def __add__(self, o):
        o = self._j(o)
        return J(self.p + o.p, self.q + o.q, self.T)

    __radd__ = __add__

    def __neg__(self):
        return J(-self.p, -self.q, self.T)

    def __sub__(self, o):
        o = self._j(o)
        return J(self.p - o.p, self.q - o.q, self.T)

    def __rsub__(self, o):
        return self._j(o) - self

    def __mul__(self, o):
        if isinstance(o, J):
            if not bzero(o.q):
                if not bzero(self.q):
                    raise CertFail('jet*jet with both tau-dependent')
                return J(self.p * o.p, self.p * o.q, self.T)
            o = o.p
        return J(self.p * o, self.q * o, self.T)

    __rmul__ = __mul__

    def __truediv__(self, o):
        if isinstance(o, J):
            if not bzero(o.q):
                raise CertFail('division by tau-dependent jet')
            o = o.p
        io = inv_cached(o) if isinstance(o, KE) else 1 / Fr(o)
        return J(self.p * io, self.q * io, self.T)

    def at(self, tau):
        return self.p + self.q * tau

    def taufree(self):
        return bzero(self.q)

    def sign(self):
        s0 = bsign(self.p)
        if s0 == 0:
            s0 = bsign(self.q)
            if s0 == 0:
                return 0
        s1 = bsign(self.p + self.q * self.T)
        if s1 != s0:
            raise StructBreak(('sign', self))
        return s0

    def floor(self):
        f0 = bfloor(self.p)
        if bzero(self.p - f0) and bsign(self.q) < 0:
            f0 -= 1
        f1 = bfloor(self.p + self.q * self.T)
        if f1 != f0:
            raise StructBreak(('floor', self))
        return f0

    def __float__(self):
        return float(self.p)

    def __repr__(self):
        return f'J({float(self.p):.12g} {float(self.q):+.6g} tau)'


def sign(x):
    if isinstance(x, J):
        return x.sign()
    return bsign(x)


def floor_(x):
    if isinstance(x, J):
        return x.floor()
    return bfloor(x)


def iszero(x):
    if isinstance(x, J):
        return bzero(x.p) and bzero(x.q)
    return bzero(x)


def taufree_val(x):
    """the tau-free base value of x (raises if x depends on tau)."""
    if isinstance(x, J):
        if not bzero(x.q):
            raise CertFail('expected tau-free quantity')
        return x.p
    return x


def inv_tf(x):
    x = taufree_val(x)
    if isinstance(x, KE):
        return inv_cached(x)
    return 1 / Fr(x)
