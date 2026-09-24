"""kexact.py -- independent exact arithmetic in K = Q[t]/(P_t) and the algebraic E1 (worker e1-contacts).

Python 3.12 standard library only.  Never run with -O (assertions are part of the certificate).
Written independently of teams/team-b/runs/20260923-01/rti/kfield.py (not imported).

Element alpha = N(t0)/den, N an integer polynomial of degree < 18 (ascending list), den > 0 integer.
All ring operations are exact modulo the monic integer polynomial P_t of the archive.
  * zero test  : alpha is declared 0 ONLY if N is the zero polynomial (then alpha = 0 at every root).
  * sign/value : t0 is bracketed by exact bisection, t0 in [A/2^k, (A+1)/2^k] with P_t of opposite
                 strict signs at the two ends; for t in [0, 1]:
                     |N(t0) - N(A/2^k)| <= 2^-k * sum_i i*|n_i|           (mean value theorem)
                 which gives a rigorous rational enclosure of alpha.  A sign is returned only when
                 the enclosure excludes 0; otherwise RuntimeError (no guessing).  Irreducibility of
                 P_t is NOT used anywhere.
  * inverse    : extended Euclid over Q; RuntimeError unless gcd(N, P_t) = 1.
The root t0: the bracket starts at [3/8, 1/2] (strict sign change of P_t, checked), and uniqueness of
the root of P_t in [3/8, 1/2] is proved in check_root() by an exact interval bound P_t' > 0 on 64
subintervals.  The E1 formulas are NOT copied: they are executed directly from the text of
archive/legacy_workspace/root_exact2.py (the W block and the 'T2 = ...' .. 'SQ = [...]' block),
with sympy replaced by this field (K(expr) = expr, sp.Rational = Fraction).
"""
from fractions import Fraction as Fr
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
ARCH = os.path.join(ROOT, 'archive', 'legacy_workspace')

_SRC = open(os.path.join(ARCH, 'root_exact2.py'), encoding='utf-8').read()
_m = re.search(r'Pt_coeffs = \[([^\]]*)\]', _SRC)
PT_DESC = [int(x) for x in _m.group(1).split(',')]
assert PT_DESC == [1, 8, 26, 44, 92, 236, 268, 60, 190, -116, -360, -380, -20, 132, 68, 20, -7, -4, -2]
DEG = len(PT_DESC) - 1
assert DEG == 18 and PT_DESC[0] == 1
PA = list(reversed(PT_DESC))  # ascending, PA[DEG] = 1


# ----------------------------------------------------------------------------- the root t0
def _pval_scaled(poly_asc, A, k):
    """2^(k*(len-1)) * poly(A/2^k), exact integer."""
    n = len(poly_asc) - 1
    return sum(c * A ** i * (1 << (k * (n - i))) for i, c in enumerate(poly_asc))


class _Bracket:
    def __init__(self):
        self.A, self.k = 3, 3            # [3/8, 4/8]
        lo = _pval_scaled(PA, 3, 3)
        hi = _pval_scaled(PA, 4, 3)
        assert lo != 0 and hi != 0 and (lo > 0) != (hi > 0), 'P_t has no strict sign change on [3/8,1/2]'
        self.pos_at_lo = lo > 0

    def refine(self, k):
        while self.k < k:
            A2, k2 = 2 * self.A + 1, self.k + 1
            v = _pval_scaled(PA, A2, k2)
            assert v != 0, 'dyadic root of P_t'
            if (v > 0) == self.pos_at_lo:
                self.A, self.k = A2, k2
            else:
                self.A, self.k = 2 * self.A, k2

    def interval(self):
        return Fr(self.A, 1 << self.k), Fr(self.A + 1, 1 << self.k)


BR = _Bracket()
BR.refine(64)
PREC = 400        # default bracket width 2^-PREC


def check_root():
    """P_t' > 0 on [3/8, 1/2] (exact interval bound on 64 subintervals) => t0 is the unique root there."""
    dP = [i * c for i, c in enumerate(PA)][1:]
    a0, b0 = Fr(3, 8), Fr(1, 2)
    n = 64
    for j in range(n):
        a = a0 + (b0 - a0) * j / n
        b = a0 + (b0 - a0) * (j + 1) / n
        # |dP(t) - dP(a)| <= (b-a) * sum_i i*|d_i| * b^(i-1) for t in [a,b], 0 < a < b <= 1
        val = sum(c * a ** i for i, c in enumerate(dP))
        lip = sum(i * abs(c) * b ** (i - 1) for i, c in enumerate(dP) if i >= 1)
        assert val - (b - a) * lip > 0, f'P_t\' not certified positive on [{a},{b}]'
    return True


# ----------------------------------------------------------------------------- polynomial helpers
def _reduce(c):
    c = list(c)
    for k in range(len(c) - 1, DEG - 1, -1):
        a = c[k]
        if a:
            c[k] = 0
            base = k - DEG
            for j in range(DEG):
                c[base + j] -= a * PA[j]
    c = c[:DEG]
    return c + [0] * (DEG - len(c))


def _normalize(n, d):
    if d < 0:
        n, d = [-x for x in n], -d
    g = d
    for x in n:
        if x:
            g = math.gcd(g, x)
            if g == 1:
                break
    if g > 1:
        n, d = [x // g for x in n], d // g
    return n, d


def _strip(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def _qdivmod(a, b):
    a = list(a)
    q = [Fr(0)] * max(1, len(a) - len(b) + 1)
    while len(a) >= len(b) and a:
        coef = a[-1] / b[-1]
        sh = len(a) - len(b)
        q[sh] = coef
        for j, bj in enumerate(b):
            a[sh + j] -= coef * bj
        a = _strip(a)
    return _strip(q), a


def _qmul(a, b):
    if not a or not b:
        return []
    r = [Fr(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                r[i + j] += x * y
    return _strip(r)


def _qsub(a, b):
    n = max(len(a), len(b))
    return _strip([(a[i] if i < len(a) else 0) - (b[i] if i < len(b) else 0) for i in range(n)])


# ----------------------------------------------------------------------------- field elements
class K:
    __slots__ = ('n', 'd')

    def __init__(self, n, d=1):
        n = list(n) + [0] * (DEG - len(n))
        assert len(n) == DEG
        self.n, self.d = _normalize(n, d)

    @staticmethod
    def c(q):
        q = Fr(q)
        return K([q.numerator], q.denominator)

    @staticmethod
    def gen():
        return K([0, 1], 1)

    @staticmethod
    def lift(o):
        if isinstance(o, K):
            return o
        if isinstance(o, (int, Fr)):
            return K.c(o)
        raise TypeError(type(o))

    def __add__(self, o):
        o = K.lift(o)
        d = self.d * o.d // math.gcd(self.d, o.d)
        a, b = d // self.d, d // o.d
        return K([x * a + y * b for x, y in zip(self.n, o.n)], d)

    __radd__ = __add__

    def __neg__(self):
        return K([-x for x in self.n], self.d)

    def __sub__(self, o):
        return self + (-K.lift(o))

    def __rsub__(self, o):
        return K.lift(o) + (-self)

    def __mul__(self, o):
        if isinstance(o, (int, Fr)):
            o = Fr(o)
            return K([x * o.numerator for x in self.n], self.d * o.denominator)
        o = K.lift(o)
        r = [0] * (2 * DEG - 1)
        for i, x in enumerate(self.n):
            if x:
                for j, y in enumerate(o.n):
                    if y:
                        r[i + j] += x * y
        return K(_reduce(r), self.d * o.d)

    __rmul__ = __mul__

    def is_zero(self):
        return not any(self.n)

    def inv(self):
        if self.is_zero():
            raise ZeroDivisionError('exact zero in K')
        a = _strip([Fr(x) for x in self.n])
        if len(a) == 1:
            return K.c(Fr(self.d) / a[0])
        r0, r1 = [Fr(x) for x in PA], a
        s0, s1 = [], [Fr(1)]
        while len(r1) > 1:
            q, r = _qdivmod(r0, r1)
            r0, r1 = r1, r
            s0, s1 = s1, _qsub(s0, _qmul(q, s1))
            if not r1:
                raise RuntimeError('non-invertible element of Q[t]/(P_t)')
        u = [x / r1[0] for x in s1]
        den = 1
        for x in u:
            den = den * x.denominator // math.gcd(den, x.denominator)
        n = _reduce([int(x * den) for x in u])
        res = K([x * self.d for x in n], den)
        assert (res * self - 1).is_zero()
        return res

    def __truediv__(self, o):
        if isinstance(o, (int, Fr)):
            o = Fr(o)
            if o == 0:
                raise ZeroDivisionError
            return K([x * o.denominator for x in self.n], self.d * o.numerator)
        return self * K.lift(o).inv()

    def __rtruediv__(self, o):
        return K.lift(o) * self.inv()

    def __pow__(self, e):
        assert isinstance(e, int) and e >= 0
        r, b = K.c(1), self
        while e:
            if e & 1:
                r = r * b
            b = b * b
            e >>= 1
        return r

    # -- rigorous enclosure / sign
    def enclose(self, prec=None):
        """rational (lo, hi) with lo <= alpha <= hi, width <= 2^-prec * sum_i i|n_i| / d * 2."""
        prec = prec or PREC
        BR.refine(prec)
        A, k = BR.A, BR.k
        M = sum(c * A ** i * (1 << (k * (DEG - 1 - i))) for i, c in enumerate(self.n) if c)
        S = sum(i * abs(c) for i, c in enumerate(self.n))
        E = S * (1 << (k * (DEG - 2)))
        den = (1 << (k * (DEG - 1))) * self.d
        return Fr(M - E, den), Fr(M + E, den)

    def sign(self):
        if self.is_zero():
            return 0
        for prec in (PREC, 2 * PREC, 4 * PREC, 8 * PREC, 16 * PREC):
            lo, hi = self.enclose(prec)
            if lo > 0:
                return 1
            if hi < 0:
                return -1
        raise RuntimeError('sign undecided: nonzero representative whose enclosure contains 0')

    def approx(self, prec=None):
        lo, hi = self.enclose(prec)
        return (lo + hi) / 2

    def __float__(self):
        return float(self.approx(200))

    def __repr__(self):
        return f'K~{float(self):.17g}'


def dec(q, digits=25, mode='trunc'):
    """decimal string of a Fraction with `digits` decimals: mode 'down' (floor, a valid lower bound),
    'up' (ceiling, a valid upper bound) or 'trunc' (display only)."""
    q = Fr(q)
    if mode in ('down', 'up'):
        sc = 10 ** digits
        v = q * sc
        k = v.numerator // v.denominator
        if mode == 'up' and k * v.denominator != v.numerator:
            k += 1
        s = '-' if k < 0 else ''
        k = abs(k)
        return f'{s}{k // sc}.{str(k % sc).zfill(digits)}'
    s = '-' if q < 0 else ''
    q = abs(q)
    ip = q.numerator // q.denominator
    fp = q - ip
    ds = []
    for _ in range(digits):
        fp *= 10
        dgt = fp.numerator // fp.denominator
        ds.append(str(dgt))
        fp -= dgt
    return f'{s}{ip}.{"".join(ds)}'


def sci(q):
    q = Fr(q)
    if q == 0:
        return '0'
    return f'{float(q):.6e}' if abs(q) > Fr(1, 10 ** 300) else ('<1e-300' if q > 0 else '>-1e-300')


# ----------------------------------------------------------------------------- E1 from the archive text
def _block(start_pat, end_pat):
    i = _SRC.index(start_pat)
    j = _SRC.index(end_pat, i)
    return _SRC[i:j]


class _SP:
    Rational = Fr


_E1 = None


def e1():
    """E1 at L = U, exactly in K: dict(L, sq=[(cx, cy, c, s)]*17, t, W).  Indices = archive SQ order."""
    global _E1
    if _E1 is not None:
        return _E1
    wblock = _block('W = sp.Rational(1, 4958176)', '\n# ')
    pblock = _block('T2 = 1 + t**2', 'print("field embedding done"')
    assert pblock.rstrip().endswith(']'), 'SQ block not found'
    ns = {'sp': _SP, 't': K.gen(), 'K': (lambda e: K.lift(e)), 'ONE': K.c(1), 'ZERO': K.c(0),
          '__builtins__': {}}
    exec(compile(wblock, 'root_exact2.py:W', 'exec'), ns)
    exec(compile(pblock, 'root_exact2.py:SQ', 'exec'), ns)
    sq = [tuple(K.lift(v) for v in q) for q in ns['SQ']]
    assert len(sq) == 17
    _E1 = {'L': K.lift(ns['L']), 'sq': sq, 't': ns['t'], 'W': ns['W'], 'c': ns['c'], 's': ns['s']}
    return _E1


if __name__ == '__main__':
    import time
    t0 = time.time()
    check_root()
    E = e1()
    lo, hi = E['L'].enclose()
    print('L in', dec(lo, 30), dec(hi, 30))
    for q in E['sq']:
        assert (q[2] * q[2] + q[3] * q[3] - 1).is_zero()
    print('c^2+s^2=1 exactly; time %.1f s' % (time.time() - t0))
