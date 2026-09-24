"""adv_k.py -- independent exact arithmetic in K = Q[t]/(P_t) (worker rti-flow-adv).

Written from scratch by the non-author adversary; imports nothing from the producer (rti /
rti-flow) and nothing from the archive except the DATA (P_t coefficients and the rational-function
formulas of E1), which are read as text from archive/legacy_workspace/root_exact2.py.

Element  alpha = N(t0) / d,  N in Z[t] of degree < 18 (tuple of 18 ints, ascending), d > 0.
Arithmetic is exact modulo the monic P_t; it is a ring homomorphism to R under t -> t0 for the
real root t0 of P_t in [3/8, 1/2].
  * zero test: the zero representative (complete if P_t is irreducible; irreducible() proves it
    by a mod-p argument; without it an exact zero with non-zero representative would make sign()
    raise, never guess);
  * sign: exact rational INTERVAL HORNER evaluation of N on a dyadic isolating bracket
    [A/2^k, (A+1)/2^k] of t0 (P_t has strictly opposite signs at its ends); if the interval
    contains 0 the bracket is refined; after the maximal precision a RuntimeError is raised.
    Enclosure direction: t in [A, A+1]/2^k with A > 0; for an interval [lo, hi] the product with
    [A, A+1] is [min(lo*A, lo*(A+1)), max(hi*A, hi*(A+1))] (exact integer arithmetic), so the
    computed interval contains N(t) for every t of the bracket, in particular N(t0).
Python 3.12 standard library only. Never run with -O.
"""
from fractions import Fraction as Fr
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
ARCH_FILE = os.path.join(ROOT, 'archive', 'legacy_workspace', 'root_exact2.py')

_SRC = open(ARCH_FILE, encoding='utf-8').read()
_m = re.search(r'^Pt_coeffs = \[([^\]]*)\]', _SRC, re.M)
if not _m:
    raise RuntimeError('P_t coefficients not found in the archive')
PT_DESC = [int(x) for x in _m.group(1).split(',')]
if len(PT_DESC) != 19 or PT_DESC[0] != 1:
    raise RuntimeError('unexpected P_t')
PA = list(reversed(PT_DESC))  # ascending, PA[18] = 1
DEG = 18


def _p_at_dyadic(A, k):
    """2^(18k) * P_t(A/2^k)."""
    s = 0
    for i, c in enumerate(PA):
        s += c * A ** i * (1 << (k * (DEG - i)))
    return s


class _Bracket:
    def __init__(self):
        self.A, self.k = 3, 3  # [3/8, 4/8]
        lo, hi = _p_at_dyadic(3, 3), _p_at_dyadic(4, 3)
        if lo == 0 or hi == 0 or (lo > 0) == (hi > 0):
            raise RuntimeError('no strict sign change of P_t on [3/8, 1/2]')
        self.lo_pos = lo > 0
        self.cache = {}

    def get(self, k):
        """(A, k) with t0 in [A/2^k, (A+1)/2^k] (a bisection bracket or a truncation of a finer one)."""
        if k in self.cache:
            return self.cache[k]
        if k < self.k:
            # truncation of a finer bracket: [A/2^K, (A+1)/2^K] inside [a/2^k, (a+1)/2^k]
            a = self.A >> (self.k - k)
            self.cache[k] = (a, k)
            return self.cache[k]
        while self.k < k:
            A2, k2 = 2 * self.A + 1, self.k + 1
            v = _p_at_dyadic(A2, k2)
            if v == 0:
                raise RuntimeError('dyadic root of P_t')
            if (v > 0) == self.lo_pos:
                self.A = A2
            else:
                self.A = 2 * self.A
            self.k = k2
        self.cache[k] = (self.A, self.k)
        return self.cache[k]


BR = _Bracket()
BR.get(1024)
PREC = (64, 256, 1024, 4096)


def _interval_horner(n, A, k):
    """integer interval [lo, hi] containing 2^(17k) N(t) for all t in [A/2^k, (A+1)/2^k]."""
    lo = hi = n[DEG - 1]
    for i in range(DEG - 2, -1, -1):
        a1, a2 = lo * A, lo * (A + 1)
        b1, b2 = hi * A, hi * (A + 1)
        lo, hi = min(a1, a2), max(b1, b2)
        sh = n[i] << (k * (DEG - 1 - i)) if n[i] >= 0 else -((-n[i]) << (k * (DEG - 1 - i)))
        lo += sh
        hi += sh
    return lo, hi


def sign_poly(n):
    if not any(n):
        return 0
    for k in PREC:
        A, kk = BR.get(k)
        lo, hi = _interval_horner(n, A, kk)
        if lo > 0:
            return 1
        if hi < 0:
            return -1
    raise RuntimeError('sign undecided at maximal precision')


def _reduce(c):
    c = list(c)
    for k in range(len(c) - 1, DEG - 1, -1):
        a = c[k]
        if a:
            c[k] = 0
            base = k - DEG
            for j in range(DEG):
                if PA[j]:
                    c[base + j] -= a * PA[j]
    c = c[:DEG]
    if len(c) < DEG:
        c += [0] * (DEG - len(c))
    return c


def _normalize(n, d):
    if d == 0:
        raise ZeroDivisionError
    if d < 0:
        n = [-x for x in n]
        d = -d
    g = d
    for x in n:
        if x:
            g = math.gcd(g, x)
            if g == 1:
                break
    if g > 1:
        n = [x // g for x in n]
        d //= g
    return tuple(n), d


class KE:
    __slots__ = ('n', 'd')

    def __init__(self, n, d=1, raw=False):
        if raw:
            self.n, self.d = n, d
        else:
            n = list(n)
            if len(n) < DEG:
                n += [0] * (DEG - len(n))
            if len(n) != DEG:
                raise ValueError('bad length')
            self.n, self.d = _normalize(n, d)

    @staticmethod
    def of(q):
        if isinstance(q, KE):
            return q
        q = Fr(q)
        return KE((q.numerator,) + (0,) * (DEG - 1), q.denominator, raw=True)

    @staticmethod
    def gen():
        return KE((0, 1) + (0,) * (DEG - 2), 1, raw=True)

    def is_zero(self):
        return not any(self.n)

    def is_rational(self):
        return not any(self.n[1:])

    def sign(self):
        return sign_poly(self.n)

    def __add__(self, o):
        if not isinstance(o, KE):
            o = KE.of(o)
        if self.d == o.d:
            return KE([a + b for a, b in zip(self.n, o.n)], self.d)
        g = math.gcd(self.d, o.d)
        d = self.d // g * o.d
        a, b = d // self.d, d // o.d
        return KE([x * a + y * b for x, y in zip(self.n, o.n)], d)

    __radd__ = __add__

    def __neg__(self):
        return KE(tuple(-x for x in self.n), self.d, raw=True)

    def __sub__(self, o):
        if not isinstance(o, KE):
            o = KE.of(o)
        return self + (-o)

    def __rsub__(self, o):
        return KE.of(o) - self

    def __mul__(self, o):
        if not isinstance(o, KE):
            if isinstance(o, (int, Fr)):
                o = Fr(o)
                return KE([x * o.numerator for x in self.n], self.d * o.denominator)
            return NotImplemented
        if o.is_rational():
            q = o.n[0]
            return KE([x * q for x in self.n], self.d * o.d)
        if self.is_rational():
            q = self.n[0]
            return KE([x * q for x in o.n], self.d * o.d)
        a, b = self.n, o.n
        r = [0] * (2 * DEG - 1)
        for i, x in enumerate(a):
            if x:
                for j, y in enumerate(b):
                    if y:
                        r[i + j] += x * y
        return KE(_reduce(r), self.d * o.d)

    __rmul__ = __mul__

    def inv(self):
        if self.is_zero():
            raise ZeroDivisionError('exact zero')
        if self.is_rational():
            return KE.of(Fr(self.d, self.n[0]))
        # extended Euclid over Q:  u * N = g (mod P), g constant
        a = [Fr(x) for x in self.n]
        while a and a[-1] == 0:
            a.pop()
        P = [Fr(x) for x in PA]
        r0, r1 = P, a
        s0, s1 = [], [Fr(1)]
        while len(r1) > 1:
            q, r = _pdivmod(r0, r1)
            r0, r1 = r1, r
            s0, s1 = s1, _psub(s0, _pmul(q, s1))
            if not r1:
                raise RuntimeError('non-invertible element')
        g = r1[0]
        u = [x / g for x in s1]
        den = 1
        for x in u:
            den = den * x.denominator // math.gcd(den, x.denominator)
        nn = _reduce([int(x * den) for x in u])
        return KE([x * self.d for x in nn], den)

    def __truediv__(self, o):
        if not isinstance(o, KE):
            o = Fr(o)
            if o == 0:
                raise ZeroDivisionError
            return KE([x * o.denominator for x in self.n], self.d * o.numerator)
        return self * o.inv()

    def __rtruediv__(self, o):
        return KE.of(o) * self.inv()

    def __pow__(self, e):
        if not (isinstance(e, int) and e >= 0):
            raise ValueError('bad exponent')
        r = KE.of(1)
        b = self
        while e:
            if e & 1:
                r = r * b
            b = b * b
            e >>= 1
        return r

    def eq(self, o):
        return (self - o).is_zero()

    def approx(self, k=256):
        A, kk = BR.get(k)
        t = Fr(A, 1 << kk)
        s = Fr(0)
        for c in reversed(self.n):
            s = s * t + c
        return s / self.d

    def __float__(self):
        return float(self.approx(128))

    def __repr__(self):
        return f'KE~{float(self):.15g}'

    def key(self):
        return (self.n, self.d)


def kabs(x):
    return -x if x.sign() < 0 else x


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
    r = [(a[i] if i < len(a) else 0) - (b[i] if i < len(b) else 0) for i in range(n)]
    r = [Fr(x) for x in r]
    while r and r[-1] == 0:
        r.pop()
    return r


# ----------------------------------------------------------------------------- irreducibility
def _fp_polymod(a, m, p):
    """a mod m over F_p (lists ascending, m monic)."""
    a = [x % p for x in a]
    dm = len(m) - 1
    for k in range(len(a) - 1, dm - 1, -1):
        c = a[k]
        if c:
            for j in range(dm + 1):
                a[k - dm + j] = (a[k - dm + j] - c * m[j]) % p
    a = a[:dm]
    while a and a[-1] == 0:
        a.pop()
    return a


def _fp_mulmod(a, b, m, p):
    if not a or not b:
        return []
    r = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                r[i + j] += x * y
    return _fp_polymod(r, m, p)


def _fp_gcd(a, b, p):
    a = [x % p for x in a]
    b = [x % p for x in b]
    while a and a[-1] == 0:
        a.pop()
    while b and b[-1] == 0:
        b.pop()
    while b:
        inv = pow(b[-1], p - 2, p)
        bm = [(x * inv) % p for x in b]
        a = _fp_polymod(a, bm, p) if len(a) >= len(bm) else a
        a, b = b, a
    return a


def _fp_powmod_x(e, m, p):
    """x^e mod m over F_p."""
    r = [1]
    base = [0, 1]
    while e:
        if e & 1:
            r = _fp_mulmod(r, base, m, p)
        base = _fp_mulmod(base, base, m, p)
        e >>= 1
    return r


def irreducibility_certificate(primes=(3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61,
                                       67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113)):
    """Return a prime p such that P_t mod p is irreducible (monic of degree 18), which proves P_t
    irreducible over Q; or None. Test: gcd(P, x^(p^i) - x) = 1 for 1 <= i <= 9 (distinct-degree)."""
    for p in primes:
        m = [x % p for x in PA]
        if m[-1] != 1:
            continue
        xp = [0, 1]
        ok = True
        for i in range(1, DEG // 2 + 1):
            # xp = x^(p^i) mod m

            # compute xp^p mod m by square-and-multiply on polynomial xp
            base = xp[:]
            e = p
            acc = [1]
            while e:
                if e & 1:
                    acc = _fp_mulmod(acc, base, m, p)
                base = _fp_mulmod(base, base, m, p)
                e >>= 1
            xp = acc
            diff = xp[:] + [0] * max(0, 2 - len(xp))
            diff[1] = (diff[1] - 1) % p
            while diff and diff[-1] == 0:
                diff.pop()
            g = _fp_gcd(m, diff, p)
            if len(g) > 1:
                ok = False
                break

        if ok:
            return p
    return None


if __name__ == '__main__':
    p = irreducibility_certificate()
    print('P_t irreducible mod', p)
    t = KE.gen()
    x = (t * t + 3) / (t - 1)
    print(float(x), float(Fr(1) / float(1)), x.sign())
