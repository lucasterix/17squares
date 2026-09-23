# kfield.py -- COPY with attribution (unchanged below this header).
# Source: teams/team-b/runs/20260923-01/rti/kfield.py by Team B worker rti (run 20260923-01),
# committed bytes in WIP snapshot 8688fb6 (origin/codex/team-b-wip),
# sha256 00b51ed98520a727a8a1f6da20776278c1643a25b2be5b1788125d9edf94a5df.
# ROOT below resolves to the repository root from this directory as well (same depth).
"""kfield.py -- exact arithmetic in K = Q[t]/(P_t) and the exact E1 packing at L = U (worker rti).

Python 3.12 standard library only.  Never run with -O (assertions are part of the certificate).

K-element  alpha = N(t0)/den,  N in Z[t] of degree < 18 (list of 18 ints, ascending), den > 0.
Arithmetic is exact modulo P_t (monic, integer).  It is valid for ANY root of P_t; we fix the real
root t0 bracketed by exact bisection (P_t has opposite strict signs at the two ends of every
bracket used).  Irreducibility of P_t is NOT used:
  * zero test: alpha == 0 is declared only when N is the zero polynomial (then alpha = 0 exactly);
  * sign test: for N != 0 the sign of N(t0) is decided by an exact enclosure
      |N(t0) - N(a)| <= 2^-k * sum_i i*|n_i|   for t0 in [a, a + 2^-k] subset [0, 1]
    (mean value theorem; |t| <= 1 on the bracket).  If the enclosure never excludes 0 up to the
    maximal precision, a RuntimeError is raised (no guess is ever made);
  * inversion: extended Euclid over Q; asserted gcd(N, P_t) = 1 (else RuntimeError).
E1 (archive/legacy_workspace/root_exact2.py, committed with c317736) is rebuilt here from the
archived rational-function formulas, which are copied verbatim and asserted to occur verbatim in
the archive file.  Its admissibility is re-verified exactly in check_e1_exact().
"""
from fractions import Fraction as Fr
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
ARCH = os.path.join(ROOT, 'archive', 'legacy_workspace')

PT_DESC = [1, 8, 26, 44, 92, 236, 268, 60, 190, -116, -360, -380, -20, 132, 68, 20, -7, -4, -2]
PA = list(reversed(PT_DESC))          # ascending, PA[18] = 1
DEG = 18


# ----------------------------------------------------------------------------- root bracket
def _P_scaled(A, k):
    """2^(18k) * P_t(A / 2^k) as an exact integer."""
    s = 0
    for i, c in enumerate(PA):
        s += c * A ** i * (1 << (k * (DEG - i)))
    return s


class _Root:
    def __init__(self):
        # start from [3/8, 1/2] = [3*2^-3, 4*2^-3]
        self.k = 3
        self.A = 3
        lo, hi = _P_scaled(3, 3), _P_scaled(4, 3)
        assert lo != 0 and hi != 0 and (lo > 0) != (hi > 0), 'no sign change of P_t on [3/8,1/2]'
        self.slo = lo > 0
        self.refine(300)

    def refine(self, kk):
        while self.k < kk:
            A2, k2 = 2 * self.A + 1, self.k + 1
            v = _P_scaled(A2, k2)
            assert v != 0, 'P_t has a dyadic rational root (impossible for this monic P_t)'
            if (v > 0) == self.slo:
                self.A, self.k = A2, k2
            else:
                self.A, self.k = 2 * self.A, k2
            # invariant: P_t(A/2^k) and P_t((A+1)/2^k) have opposite strict signs

    def approx(self):
        return Fr(self.A, 1 << self.k)


ROOT_T0 = _Root()


def _sign_poly(n):
    """exact sign of sum n_i t0^i (n: list of ints); RuntimeError if undecided at max precision."""
    if all(c == 0 for c in n):
        return 0
    S = sum(i * abs(c) for i, c in enumerate(n))
    for k in (300, 600, 1200, 2400, 4800):
        ROOT_T0.refine(k)
        A, kk = ROOT_T0.A, ROOT_T0.k
        # M = 2^(17 kk) N(A/2^kk)
        M = 0
        for i, c in enumerate(n):
            if c:
                M += c * A ** i * (1 << (kk * (DEG - 1 - i)))
        if abs(M) > S * (1 << (kk * (DEG - 2))):
            return 1 if M > 0 else -1
    raise RuntimeError('sign undecided (possible exact zero with non-zero representative)')


# ----------------------------------------------------------------------------- polynomial helpers
def _reduce(c):
    """reduce an integer coefficient list (ascending, any length) modulo P_t (monic)."""
    c = list(c)
    for k in range(len(c) - 1, DEG - 1, -1):
        a = c[k]
        if a:
            c[k] = 0
            for j in range(DEG):
                c[k - DEG + j] -= a * PA[j]
    c = c[:DEG] + [0] * max(0, DEG - len(c))
    return c


def _norm(n, d):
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
    return n, d


def _pdivmod(a, b):
    """polynomials over Q (lists of Fractions, ascending, no trailing zeros)."""
    a = a[:]
    q = [Fr(0)] * max(1, len(a) - len(b) + 1)
    while len(a) >= len(b) and any(a):
        coef = a[-1] / b[-1]
        sh = len(a) - len(b)
        q[sh] = coef
        for j, bj in enumerate(b):
            a[sh + j] -= coef * bj
        while a and a[-1] == 0:
            a.pop()
    return q, a


def _strip(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def _pmul(a, b):
    if not a or not b:
        return []
    r = [Fr(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                r[i + j] += x * y
    return _strip(r)


def _psub(a, b):
    n = max(len(a), len(b))
    r = [(a[i] if i < len(a) else 0) - (b[i] if i < len(b) else 0) for i in range(n)]
    return _strip([Fr(x) for x in r])


# ----------------------------------------------------------------------------- K elements
class K:
    __slots__ = ('n', 'd')

    def __init__(self, n, d=1, _raw=False):
        if _raw:
            self.n, self.d = n, d
        else:
            self.n, self.d = _norm(list(n) + [0] * (DEG - len(n)), d)

    @staticmethod
    def const(q):
        q = Fr(q)
        return K([q.numerator] + [0] * (DEG - 1), q.denominator)

    @staticmethod
    def gen():
        return K([0, 1] + [0] * (DEG - 2), 1)

    def _co(self, o):
        if isinstance(o, K):
            return o
        if isinstance(o, (int, Fr)):
            return K.const(o)
        return NotImplemented

    def __add__(self, o):
        o = self._co(o)
        if o is NotImplemented:
            return o
        d = self.d * o.d // math.gcd(self.d, o.d)
        a, b = d // self.d, d // o.d
        return K([x * a + y * b for x, y in zip(self.n, o.n)], d)

    __radd__ = __add__

    def __neg__(self):
        return K([-x for x in self.n], self.d, _raw=True)

    def __sub__(self, o):
        o = self._co(o)
        if o is NotImplemented:
            return o
        return self + (-o)

    def __rsub__(self, o):
        return (-self) + o

    def __mul__(self, o):
        if isinstance(o, (int, Fr)):
            o = Fr(o)
            return K([x * o.numerator for x in self.n], self.d * o.denominator)
        if not isinstance(o, K):
            return NotImplemented
        a, b = self.n, o.n
        r = [0] * (2 * DEG - 1)
        for i, x in enumerate(a):
            if x:
                for j, y in enumerate(b):
                    if y:
                        r[i + j] += x * y
        return K(_reduce(r), self.d * o.d)

    __rmul__ = __mul__

    def inv(self):
        if self.is_zero():
            raise ZeroDivisionError('K: division by exact zero')
        a = _strip([Fr(x) for x in self.n])
        if len(a) == 1:
            return K.const(Fr(self.d) / a[0])
        P = [Fr(x) for x in PA]
        # extended Euclid: find u with u*a = 1 mod P
        r0, r1 = P, a
        s0, s1 = [], [Fr(1)]
        while len(r1) > 1:
            q, r = _pdivmod(r0, r1)
            r0, r1 = r1, _strip(r)
            s0, s1 = s1, _psub(s0, _pmul(q, s1))
            if not r1:
                raise RuntimeError('K: non-invertible element (gcd with P_t is non-constant)')
        if not r1 or r1[0] == 0:
            raise RuntimeError('K: non-invertible element')
        u = [x / r1[0] for x in s1]
        # u(t) * a(t) = 1 mod P ; alpha = a/d  -> alpha^-1 = d * u
        L = 1
        for x in u:
            L = L * x.denominator // math.gcd(L, x.denominator)
        n = [int(x * L) for x in u] + [0] * (DEG - len(u))
        n = _reduce(n)
        return K([x * self.d for x in n], L)

    def __truediv__(self, o):
        if isinstance(o, (int, Fr)):
            o = Fr(o)
            if o == 0:
                raise ZeroDivisionError
            return K([x * o.denominator for x in self.n], self.d * o.numerator)
        if not isinstance(o, K):
            return NotImplemented
        return self * o.inv()

    def __rtruediv__(self, o):
        return K.const(o) * self.inv()

    def __pow__(self, e):
        assert isinstance(e, int) and e >= 0
        r = K.const(1)
        b = self
        while e:
            if e & 1:
                r = r * b
            b = b * b
            e >>= 1
        return r

    def is_zero(self):
        return all(x == 0 for x in self.n)

    def sign(self):
        return _sign_poly(self.n)

    def __float__(self):
        t = ROOT_T0.approx()
        s = Fr(0)
        for c in reversed(self.n):
            s = s * t + c
        return float(s / self.d)

    def approx(self, k=200):
        ROOT_T0.refine(k)
        t = ROOT_T0.approx()
        s = Fr(0)
        for c in reversed(self.n):
            s = s * t + c
        return s / self.d

    def floor(self):
        g = math.floor(float(self))
        for cand in (g - 1, g, g + 1):
            if (self - cand).sign() >= 0 and (self - (cand + 1)).sign() < 0:
                return cand
        raise RuntimeError('K.floor failed')

    def _cmp(self, o):
        return (self - o).sign()

    def __lt__(self, o):
        return self._cmp(o) < 0

    def __le__(self, o):
        return self._cmp(o) <= 0

    def __gt__(self, o):
        return self._cmp(o) > 0

    def __ge__(self, o):
        return self._cmp(o) >= 0

    def __eq__(self, o):
        if isinstance(o, (int, Fr, K)):
            return (self - o).is_zero()
        return NotImplemented

    def __hash__(self):
        return hash((tuple(self.n), self.d))

    def __repr__(self):
        return f'K~{float(self):.15g}'


# ----------------------------------------------------------------------------- E1 in K
# Formulas copied verbatim from archive/legacy_workspace/root_exact2.py (sympy syntax, ** powers).
W_EXPR = ('sp.Rational(1, 4958176) * (\n'
          '    -600151*t**17 - 4615129*t**16 - 14153279*t**15 - 21798257*t**14 - 47351642*t**13\n'
          '    - 123731249*t**12 - 115522594*t**11 + 14421191*t**10 - 89151527*t**9 + 138987791*t**8\n'
          '    + 209111141*t**7 + 188406773*t**6 - 23764236*t**5 - 94078031*t**4 - 52665380*t**3\n'
          '    - 8098075*t**2 + 14926500*t + 3689786)')
COORD_EXPR = {
    'x3': '(t**6 - 12*t**5 - 9*t**4 - 13*t**2 - 4*t - 3) / (2 * T2**2 * D)',
    'y3': '-(t**6 + 12*t**5 - 9*t**4 + 16*t**3 + 11*t**2 + 4*t + 5) / (2 * T2**2 * D)',
    'x8': '-(t**6 + 4*t**5 + 7*t**4 + 24*t**3 + 11*t**2 + 4*t + 5) / (2 * T2**2 * D)',
    'y8': '(t**6 - 8*t**5 - 13*t**4 - 16*t**3 - 5*t**2 - 8*t - 7) / (2 * T2**2 * D)',
    'x0': '-(3*t**8 - 8*t**6 + 56*t**5 + 30*t**4 + 32*t**3 + 16*t**2 + 8*t + 7) / (2 * T2**3 * D)',
    'y0': '(t**8 + 4*t**7 - 36*t**6 - 36*t**5 - 18*t**4 - 20*t**3 - 20*t**2 - 12*t - 7) / (2 * T2**3 * D)',
    'x5': '-(t**4 + 16*t**3 + 10*t**2 + 8*t + 9) / (2 * T2 * D)',
    'y5': '(3*t**2 + 2*t + 5) / (2 * T2)',
    'x13': '(151*t**6 - 1052*t**5 - 2151*t**4 - 2651*t**2 - 948*t - 349) / (250 * T2**2 * D)',
    'y13': '(125*t**6 - 2052*t**5 + 979*t**4 - 2000*t**3 - 1521*t**2 + 52*t - 375) / (250 * T2**2 * D)',
    'x4': '-(21*t**6 + 8*t**5 + 379*t**4 + 600*t**3 + 479*t**2 + 192*t + 121) / (50 * T2**2 * D)',
    'y4': '(75*t**6 - 308*t**5 - 359*t**4 - 400*t**3 - 159*t**2 - 92*t - 125) / (50 * T2**2 * D)',
    'x7': ('(t**2*W**4 - 6*t**2*W**3 + 4*t**2*W**2 + 10*t**2*W + 3*t**2 - W**4 - 2*W**3\n'
           '        - 4*W**2 - 2*W - 3) / (2 * (t - 1) * (t + 1) * (W**2 + 1)**2)'),
    'y7': ('-(3*t**4*W**4 - 2*t**4*W**3 - 8*t**4*W**2 - 2*t**4*W + 5*t**4 + 10*t**3*W**4\n'
           '         + 4*t**3*W**3 + 48*t**3*W**2 + 4*t**3*W + 6*t**3 + 6*t**2*W**4 + 4*t**2*W**3\n'
           '         + 24*t**2*W**2 + 4*t**2*W + 2*t**2 - 10*t*W**4 - 4*t*W**3 - 16*t*W**2\n'
           '         - 4*t*W - 6*t - 9*W**4 - 2*W**3 - 16*W**2 - 2*W - 7)\n'
           '       / (2 * (t - 1) * (t + 1) * (W**2 + 1)**2 * D)'),
    'y15': '-(t**4 + 14*t**3 + 6*t**2 - 6*t - 7) / (2 * (t - 1) * (t + 1) * D)',
    'x10': '(2*t**3 + 7*t**2 + 2*t + 3) / (2 * T2)',
}


class _RatExpr:
    """evaluate a sympy-syntax rational expression in K by operator overloading."""


def _eval_expr(s, env):
    code = '(' + s.replace('sp.Rational', 'Fr') + ')'
    return eval(code, {'__builtins__': {}}, dict(env, Fr=Fr))


_E1 = None


def e1_exact():
    """returns dict with L, and squares list of (cx, cy, c, s) as K elements, indices 0..16."""
    global _E1
    if _E1 is not None:
        return _E1
    src = open(os.path.join(ARCH, 'root_exact2.py'), encoding='utf-8').read()
    assert W_EXPR in src, 'W formula not verbatim in archive'
    for k, e in COORD_EXPR.items():
        assert e in src, f'{k} formula not verbatim in archive'
    t = K.gen()
    W = _eval_expr(W_EXPR, {'t': t})
    T2 = 1 + t ** 2
    D = t ** 2 - 2 * t - 1
    env = {'t': t, 'W': W, 'T2': T2, 'D': D}
    val = {k: _eval_expr(e, env) for k, e in COORD_EXPR.items()}
    L = (-(t + 1) * (t + 5)) / D
    c = (-(t - 1) * (t + 1)) / T2
    s = (2 * t) / T2
    c7 = (-(W - 1) * (W + 1)) / (W ** 2 + 1)
    s7 = (2 * W) / (W ** 2 + 1)
    H = K.const(Fr(1, 2))
    one, zero = K.const(1), K.const(0)
    SQ = [
        (val['x0'], val['y0'], c, s),
        (H, L - H, one, zero),
        (H, H, one, zero),
        (val['x3'], val['y3'], c, s),
        (val['x4'], val['y4'], c, s),
        (val['x5'], val['y5'], c, s),
        (H, 3 * H, one, zero),
        (val['x7'], val['y7'], c7, s7),
        (val['x8'], val['y8'], c, s),
        (3 * H, H, one, zero),
        (val['x10'], L - H, one, zero),
        (L - H, H, one, zero),
        (L - 3 * H, H, one, zero),
        (val['x13'], val['y13'], c, s),
        (L - H, L - H, one, zero),
        (H, val['y15'], one, zero),
        (L - H, 3 * H, one, zero),
    ]
    _E1 = {'L': L, 'sq': SQ, 't': t, 'W': W, 'c': c, 's': s, 'c7': c7, 's7': s7}
    return _E1


def verts(q):
    """closed unit square (cx, cy, c, s): vertices c +- u/2 +- v/2, u = (c, s), v = (-s, c), CCW."""
    cx, cy, c, s = q
    hx, hy = c / 2, s / 2
    vx, vy = -s / 2, c / 2
    return [(cx - hx - vx, cy - hy - vy), (cx + hx - vx, cy + hy - vy),
            (cx + hx + vx, cy + hy + vy), (cx - hx + vx, cy - hy + vy)]


def check_e1_exact(verbose=True):
    """exact admissibility of E1 in K; returns (L, list of contact pairs)."""
    E = e1_exact()
    L, SQ = E['L'], E['sq']
    for (cx, cy, c, s) in SQ:
        assert (c * c + s * s - 1).is_zero(), 'unit vector not exact'
    assert (L - Fr(46755, 10000)).sign() > 0 and (Fr(46756, 10000) - L).sign() > 0
    V = [verts(q) for q in SQ]
    nz = 0
    for P in V:
        for (x, y) in P:
            for g in (x, y, L - x, L - y):
                sg = g.sign()
                assert sg >= 0, 'containment fails'
                nz += sg == 0
    contacts = []
    for i in range(17):
        for j in range(i + 1, 17):
            found = None
            for a, b in ((i, j), (j, i)):
                cx, cy, c, s = SQ[a]
                for nx, ny in ((c, s), (-s, c), (-c, -s), (s, -c)):
                    sg = [(nx * (px - cx) + ny * (py - cy) - Fr(1, 2)).sign() for (px, py) in V[b]]
                    if min(sg) >= 0:
                        found = sg
                        break
                if found:
                    break
            assert found, f'pair {i},{j} not separated'
            if min(found) == 0:
                contacts.append((i, j))
    if verbose:
        print(f'E1 exact in K: L = {float(L):.15f}; containment exact zeros {nz}; '
              f'136 pairs separated; {len(contacts)} pairs in contact')
    return L, contacts


def compare_with_60digit():
    """max |E1(K) - candidate_data.json| over all coordinates (sanity of the transcription)."""
    D = json.load(open(os.path.join(ARCH, 'candidate_data.json'), encoding='utf-8'))
    E = e1_exact()
    m = Fr(0)
    for q, (cx, cy, c, s) in zip(D['squares'], E['sq']):
        for key, val in (('x', cx), ('y', cy), ('cos', c), ('sin', s)):
            m = max(m, abs(Fr(q[key]) - val.approx(260)))
    m = max(m, abs(Fr(D['L']) - E['L'].approx(260)))
    return m


if __name__ == '__main__':
    import time
    t0 = time.time()
    L, contacts = check_e1_exact()
    print('contacts:', contacts)
    print('max deviation from 60-digit data:', float(compare_with_60digit()))
    print(f'{time.time() - t0:.1f} s')
