#!/opt/homebrew/bin/python3
"""Independent exact verifier of the construction E1 at U.

Worker e1-exact-at-U, Team A run 20260923-01 (wave 2).  Standard library only.
Written from scratch; no archived code is imported.  The object under audit is
the data of archive/legacy_workspace/SOLUTION.tex, section sec:constr
(eq:Pt, eq:W, eq:Lcs, eq:coords, eq:x7, eq:y7, Table tab:squares, eq:PL),
transcribed below, and cross-checked against the 60-digit decimals of
archive/legacy_workspace/candidate_data.json.

Arithmetic model.
  * Exact rational / integer arithmetic only (fractions.Fraction, int).
  * K = Q[t]/(P_t).  An element is the unique N in Q[t], deg N < 18.
    Evaluation phi: K -> R, N |-> N(t0), is a ring homomorphism because
    P_t(t0) = 0 (no irreducibility needed).  Hence
      - N == 0 in K  implies  N(t0) = 0  (exact identities: contacts, rotations);
      - if N*M == 1 in K then N(t0)*M(t0) = 1 (divisions are exact in R).
  * Signs of nonzero N(t0) are certified by enclosures of N(t0) on a rational
    isolating interval [a,b] of t0 (two independent enclosure methods:
    interval Horner with exact integer endpoints, and a mean-value bound).
    Enclosure directions are proved in REPORT.md, section "Proofs".

Replay:  /opt/homebrew/bin/python3 e1_exact_verify.py   (run from any cwd)
Writes:  e1_summary.json next to this file.  Exit code 0 iff every check passes.
"""
from fractions import Fraction as Fr
from math import gcd
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
CAND = os.path.join(ROOT, 'archive', 'legacy_workspace', 'candidate_data.json')

FAIL = []


def check(cond, msg):
    if not cond:
        FAIL.append(msg)
        print('FAIL:', msg)
    return cond


# ---------------------------------------------------------------- Q[x] -----
def trim(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def padd(p, q):
    n = max(len(p), len(q))
    return trim([(p[i] if i < len(p) else 0) + (q[i] if i < len(q) else 0) for i in range(n)])


def pneg(p):
    return [-c for c in p]


def psub(p, q):
    return padd(p, pneg(q))


def pmul(p, q):
    if not p or not q:
        return []
    r = [0] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        if a == 0:
            continue
        for j, b in enumerate(q):
            r[i + j] += a * b
    return trim(r)


def pdivmod(a, b):
    """Division with remainder in Q[x]; b nonzero."""
    a = [Fr(c) for c in a]
    b = trim([Fr(c) for c in b])
    q = [Fr(0)] * max(len(a) - len(b) + 1, 1)
    a = trim(a)
    while len(a) >= len(b):
        k = len(a) - len(b)
        f = a[-1] / b[-1]
        q[k] = f
        for i, c in enumerate(b):
            a[i + k] -= f * c
        a = trim(a)
    return trim(q), a


def pderiv(p):
    return trim([i * p[i] for i in range(1, len(p))])


def peval(p, x):
    r = 0
    for c in reversed(p):
        r = r * x + c
    return r


def sgn(x):
    return (x > 0) - (x < 0)


# ------------------------------------------------------ Sturm sequences -----
def sturm_chain(p):
    p = [Fr(c) for c in trim(p)]
    ch = [p, pderiv(p)]
    while ch[-1] and len(ch[-1]) > 1:
        _, r = pdivmod(ch[-2], ch[-1])
        ch.append(pneg(r))
    return [c for c in ch if c]


def var_at(ch, x):
    s = [sgn(peval(c, x)) for c in ch]
    s = [v for v in s if v != 0]
    return sum(1 for i in range(len(s) - 1) if s[i] != s[i + 1])


def var_inf(ch, plus):
    s = []
    for c in ch:
        lead = sgn(c[-1])
        deg = len(c) - 1
        s.append(lead if plus else lead * (-1) ** deg)
    return sum(1 for i in range(len(s) - 1) if s[i] != s[i + 1])


def count_roots(p, a, b):
    """Number of distinct real roots in (a,b] (Sturm); a,b must not be roots."""
    ch = sturm_chain(p)
    return var_at(ch, a) - var_at(ch, b)


def count_real(p):
    ch = sturm_chain(p)
    return var_inf(ch, False) - var_inf(ch, True)


# ------------------------------------------------------------- F_p[x] -------
def fp_trim(p):
    while p and p[-1] == 0:
        p.pop()
    return p


def fp_mod(a, f, p):
    a = [c % p for c in a]
    fp_trim(a)
    inv = pow(f[-1], p - 2, p)
    df = len(f) - 1
    while len(a) - 1 >= df:
        k = len(a) - 1 - df
        m = a[-1] * inv % p
        for i, c in enumerate(f):
            a[i + k] = (a[i + k] - m * c) % p
        fp_trim(a)
    return a


def fp_mul(a, b, p):
    if not a or not b:
        return []
    r = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                r[i + j] += x * y
    return fp_trim([c % p for c in r])


def fp_gcd(a, b, p):
    a = fp_trim([c % p for c in a])
    b = fp_trim([c % p for c in b])
    while b:
        a, b = b, fp_mod(a, b, p)
    if a:
        inv = pow(a[-1], p - 2, p)
        a = [c * inv % p for c in a]
    return a


def fp_powmod(base, e, f, p):
    r = [1]
    b = fp_mod(base, f, p)
    while e:
        if e & 1:
            r = fp_mod(fp_mul(r, b, p), f, p)
        b = fp_mod(fp_mul(b, b, p), f, p)
        e >>= 1
    return r


def fp_div(a, b, p):
    a = fp_trim([c % p for c in a])
    q = [0] * max(len(a) - len(b) + 1, 1)
    inv = pow(b[-1], p - 2, p)
    while len(a) >= len(b) and a:
        k = len(a) - len(b)
        m = a[-1] * inv % p
        q[k] = m
        for i, c in enumerate(b):
            a[i + k] = (a[i + k] - m * c) % p
        fp_trim(a)
    assert not a
    return fp_trim(q)


def ddf_pattern(fint, p):
    """Degrees (with multiplicity) of the irreducible factors of f mod p, via
    distinct-degree factorisation.  Returns None unless p does not divide the
    leading coefficient and f is squarefree mod p."""
    f = [c % p for c in fint]
    if f[-1] == 0:
        return None
    fd = [(i * fint[i]) % p for i in range(1, len(fint))]
    if len(fp_gcd(f, fd, p)) != 1:
        return None
    degs = []
    h = [0, 1]
    i = 0
    g = f[:]
    while len(g) - 1 > 0:
        i += 1
        if 2 * i > len(g) - 1:
            degs.append(len(g) - 1)
            break
        h = fp_powmod(h, p, g, p)
        d = fp_gcd(g, psub_int(h, [0, 1], p), p)
        dd = len(d) - 1
        if dd > 0:
            assert dd % i == 0
            degs += [i] * (dd // i)
            g = fp_div(g, d, p)
            h = fp_mod(h, g, p)
    return sorted(degs)


def psub_int(a, b, p):
    n = max(len(a), len(b))
    return fp_trim([((a[i] if i < len(a) else 0) - (b[i] if i < len(b) else 0)) % p for i in range(n)])


def subset_sums(degs):
    s = {0}
    for d in degs:
        s |= {x + d for x in s}
    return s


def irreducible_by_patterns(fint, primes):
    """Certificate of irreducibility over Q (see REPORT.md, proof I)."""
    n = len(fint) - 1
    possible = set(range(1, n))
    used = []
    for p in primes:
        pat = ddf_pattern(fint, p)
        if pat is None:
            continue
        possible &= subset_sums(pat)
        used.append((p, pat))
        if not possible:
            return True, used
    return False, used


def primes_upto(n):
    s = [True] * (n + 1)
    s[0] = s[1] = False
    for i in range(2, int(n ** 0.5) + 1):
        if s[i]:
            for j in range(i * i, n + 1, i):
                s[j] = False
    return [i for i in range(n + 1) if s[i]]


# ------------------------------------------------------ the field K --------
# P_t (eq:Pt), coefficients low -> high
PT = [-2, -4, -7, 20, 68, 132, -20, -380, -360, -116, 190, 60, 268, 236, 92, 44, 26, 8, 1]
assert len(PT) == 19 and PT[-1] == 1
PTF = [Fr(c) for c in PT]
NDEG = 18


def kred(p):
    """Remainder modulo the monic P_t."""
    a = [Fr(c) for c in p]
    a = trim(a)
    while len(a) > NDEG:
        k = len(a) - 1 - NDEG
        m = a[-1]
        for i, c in enumerate(PT):
            a[i + k] -= m * c
        a = trim(a)
    return a


def kinv(p):
    """Inverse in K by the extended Euclidean algorithm; raises if gcd != 1."""
    r0, r1 = PTF[:], kred(p)
    s0, s1 = [], [Fr(1)]
    if not r1:
        raise ZeroDivisionError('zero in K')
    while len(r1) > 1:
        q, r = pdivmod(r0, r1)
        r0, r1 = r1, r
        s0, s1 = s1, psub(s0, pmul(q, s1))
        if not r1:
            raise ZeroDivisionError('non-invertible: gcd with P_t nontrivial')
    c = r1[0]
    inv = kred([x / c for x in s1])
    assert kred(pmul(inv, p)) == [Fr(1)]
    return inv


class K:
    __slots__ = ('c',)

    def __init__(self, c, reduced=False):
        self.c = c if reduced else kred(c)

    @staticmethod
    def of(x):
        if isinstance(x, K):
            return x
        return K([Fr(x)] if x != 0 else [], True)

    def __add__(self, o):
        return K(padd(self.c, K.of(o).c), True)

    __radd__ = __add__

    def __neg__(self):
        return K(pneg(self.c), True)

    def __sub__(self, o):
        return K(psub(self.c, K.of(o).c), True)

    def __rsub__(self, o):
        return K.of(o) - self

    def __mul__(self, o):
        if not isinstance(o, K):
            o = Fr(o)
            return K(trim([o * x for x in self.c]), True)
        return K(pmul(self.c, o.c))

    __rmul__ = __mul__

    def inv(self):
        return K(kinv(self.c), True)

    def __truediv__(self, o):
        if not isinstance(o, K):
            return self * (1 / Fr(o))
        return self * o.inv()

    def __rtruediv__(self, o):
        return K.of(o) * self.inv()

    def __pow__(self, e):
        r = K.of(1)
        for _ in range(e):
            r = r * self
        return r

    def iszero(self):
        return not self.c


# ----------------------------------------- isolating interval of t0 ---------
BITS = 280          # final width 2^-BITS of the isolating interval of t0


def psign_dyadic(pint, A, k):
    """Exact sign of P(A/2^k) for integer P: sign of sum p_i A^i 2^{k(n-i)}."""
    n = len(pint) - 1
    s = 0
    for i, c in enumerate(pint):
        s += c * A ** i * (1 << (k * (n - i)))
    return sgn(s)


def refine_root(pint, a, b, bits):
    """Given integer poly P with exactly one root in (a,b), P(a)P(b)<0, a,b
    rational, return dyadic (A,B,k) with A/2^k < root < B/2^k, B-A=1,
    after first moving to a dyadic grid.  All signs exact."""
    sa = sgn(peval(pint, a))
    sb = sgn(peval(pint, b))
    assert sa * sb < 0
    # bisect with rationals until width < 2^-8, then switch to dyadic grid
    k = bits
    A = (a.numerator << k) // a.denominator          # floor(a 2^k) <= a 2^k
    B = -((-(b.numerator << k)) // b.denominator)    # ceil(b 2^k) >= b 2^k
    # the grid endpoints may leave (a,b): re-establish the sign change inside
    # [A,B]/2^k using exact signs; since the root is unique in (a,b) and
    # A/2^k <= a, B/2^k >= b we first push them inside:
    A = A + 1 if A * a.denominator < (a.numerator << k) else A
    B = B - 1 if B * b.denominator > (b.numerator << k) else B
    assert Fr(A, 1 << k) >= a and Fr(B, 1 << k) <= b
    sA = psign_dyadic(pint, A, k)
    sB = psign_dyadic(pint, B, k)
    assert sA * sB < 0, 'grid endpoints lost the sign change'
    steps = 0
    while B - A > 1:
        M = (A + B) // 2
        sM = psign_dyadic(pint, M, k)
        if sM == 0:
            raise RuntimeError('rational root hit')
        if sM == sA:
            A, sA = M, sM
        else:
            B, sB = M, sM
        steps += 1
    return A, B, k, steps


# ------------------------------------------------------ sign oracle ---------
class Oracle:
    """Certified sign of N(t0) for N in K via two enclosure methods."""

    def __init__(self, A, B, k):
        assert A > 0 and B == A + 1
        self.A, self.B, self.k = A, B, k
        self.a = Fr(A, 1 << k)
        self.b = Fr(B, 1 << k)
        self.bpow = [self.b ** i for i in range(NDEG + 1)]

    def int_form(self, c):
        """N = M/d with M integer coefficients, d > 0 integer."""
        d = 1
        for x in c:
            d = d * x.denominator // gcd(d, x.denominator)
        return [int(x * d) for x in c], d

    def enclose_horner(self, c):
        """[lo,hi] with N(t0) in [lo,hi] (interval Horner, exact integers).
        With s = 2^k t in [A,B], A>0:  2^{kn} M(t) = sum m_i s^i 2^{k(n-i)}."""
        if not c:
            return Fr(0), Fr(0)
        M, d = self.int_form(c)
        n = len(M) - 1
        k, A, B = self.k, self.A, self.B
        lo = hi = M[n]
        for i in range(n - 1, -1, -1):
            prods = (lo * A, lo * B, hi * A, hi * B)
            add = M[i] << (k * (n - i))
            lo, hi = min(prods) + add, max(prods) + add
        den = d << (k * n)
        return Fr(lo, den), Fr(hi, den)

    def enclose_mvt(self, c):
        """[lo,hi] with N(t0) in [lo,hi]: N(t0)=N(m)+N'(xi)(t0-m), |t0-m|<=r,
        |N'(xi)| <= sum_i i |n_i| b^{i-1} for xi in [a,b] subset (0,inf)."""
        if not c:
            return Fr(0), Fr(0)
        m = (self.a + self.b) / 2
        r = (self.b - self.a) / 2
        v = peval(c, m)
        bp = self.bpow
        dbound = sum(i * abs(c[i]) * bp[i - 1] for i in range(1, len(c)))
        return v - dbound * r, v + dbound * r

    def enclose(self, x):
        """Intersection of both enclosures of N(t0) (no sign decision)."""
        c = x.c if isinstance(x, K) else x
        lo1, hi1 = self.enclose_horner(c)
        lo2, hi2 = self.enclose_mvt(c)
        lo, hi = max(lo1, lo2), min(hi1, hi2)
        assert lo <= hi
        return lo, hi

    def sign(self, x):
        """Returns (sign, lo) where sign is 0 only for an exact identity."""
        c = x.c if isinstance(x, K) else x
        if not c:
            return 0, Fr(0), Fr(0)
        lo1, hi1 = self.enclose_horner(c)
        lo2, hi2 = self.enclose_mvt(c)
        lo, hi = max(lo1, lo2), min(hi1, hi2)
        assert lo <= hi
        if lo1 > 0 and lo2 > 0:
            return 1, lo, hi
        if hi1 < 0 and hi2 < 0:
            return -1, lo, hi
        if (lo1 > 0 and hi2 < 0) or (hi1 < 0 and lo2 > 0):
            raise AssertionError('enclosure methods disagree')
        raise RuntimeError('undecided sign of a nonzero element')


def floor_dec(x, d):
    """Decimal string of floor(x*10^d)/10^d (safe-direction rounding of a
    lower bound)."""
    n = (x.numerator * 10 ** d) // x.denominator
    sgn_ = '-' if n < 0 else ''
    n = abs(n)
    return sgn_ + str(n // 10 ** d) + '.' + str(n % 10 ** d).zfill(d)


def dec_to_fr(s):
    return Fr(s)


# ================================================================ main ======
def build_data():
    """Exact data of E1 in K (transcription of SOLUTION.tex sec:constr)."""
    t = K([Fr(0), Fr(1)], True)
    Wc = [3689786, 14926500, -8098075, -52665380, -94078031, -23764236, 188406773,
          209111141, 138987791, -89151527, 14421191, -115522594, -123731249,
          -47351642, -21798257, -14153279, -4615129, -600151]   # low -> high, t^0..t^17
    assert len(Wc) == 18
    w = K([Fr(c, 4958176) for c in Wc])
    one = K.of(1)
    D = t * t - 2 * t - 1
    T = t * t + 1
    L = (t + 1) * (t + 5) / (1 + 2 * t - t * t)
    c = (1 - t * t) / (1 + t * t)
    s = 2 * t / (1 + t * t)
    c7 = (1 - w * w) / (1 + w * w)
    s7 = 2 * w / (1 + w * w)

    def P(coeffs_high_to_low):
        r = K.of(0)
        for cc in coeffs_high_to_low:
            r = r * t + cc
        return r

    x3 = P([1, -12, -9, 0, -13, -4, -3]) / (2 * T * T * D)
    y3 = -P([1, 12, -9, 16, 11, 4, 5]) / (2 * T * T * D)
    x8 = -P([1, 4, 7, 24, 11, 4, 5]) / (2 * T * T * D)
    y8 = P([1, -8, -13, -16, -5, -8, -7]) / (2 * T * T * D)
    x0 = -P([3, 0, -8, 56, 30, 32, 16, 8, 7]) / (2 * T * T * T * D)
    y0 = P([1, 4, -36, -36, -18, -20, -20, -12, -7]) / (2 * T * T * T * D)
    x5 = -P([1, 16, 10, 8, 9]) / (2 * T * D)
    y5 = P([3, 2, 5]) / (2 * T)
    x13 = P([151, -1052, -2151, 0, -2651, -948, -349]) / (250 * T * T * D)
    y13 = P([125, -2052, 979, -2000, -1521, 52, -375]) / (250 * T * T * D)
    x4 = -P([21, 8, 379, 600, 479, 192, 121]) / (50 * T * T * D)
    y4 = P([75, -308, -359, -400, -159, -92, -125]) / (50 * T * T * D)
    y15 = -P([1, 14, 6, -6, -7]) / (2 * (t - 1) * (t + 1) * D)
    x10 = P([2, 7, 2, 3]) / (2 * T)
    t2, t3, t4 = t * t, t * t * t, t * t * t * t
    w2, w3, w4 = w * w, w * w * w, w * w * w * w
    x7num = (t2 * w4 - 6 * t2 * w3 + 4 * t2 * w2 + 10 * t2 * w + 3 * t2
             - w4 - 2 * w3 - 4 * w2 - 2 * w - 3)
    x7 = x7num / (2 * (t - 1) * (t + 1) * (w2 + 1) * (w2 + 1))
    y7num = (3 * t4 * w4 - 2 * t4 * w3 - 8 * t4 * w2 - 2 * t4 * w + 5 * t4
             + 10 * t3 * w4 + 4 * t3 * w3 + 48 * t3 * w2 + 4 * t3 * w + 6 * t3
             + 6 * t2 * w4 + 4 * t2 * w3 + 24 * t2 * w2 + 4 * t2 * w + 2 * t2
             - 10 * t * w4 - 4 * t * w3 - 16 * t * w2 - 4 * t * w - 6 * t
             - 9 * w4 - 2 * w3 - 16 * w2 - 2 * w - 7)
    y7 = -y7num / (2 * (t - 1) * (t + 1) * (w2 + 1) * (w2 + 1) * D)
    h = Fr(1, 2)
    AX = (one, K.of(0))
    TL = (c, s)
    sq = {
        0: (x0, y0, TL), 1: (K.of(h), L - h, AX), 2: (K.of(h), K.of(h), AX),
        3: (x3, y3, TL), 4: (x4, y4, TL), 5: (x5, y5, TL),
        6: (K.of(h), K.of(Fr(3, 2)), AX), 7: (x7, y7, (c7, s7)),
        8: (x8, y8, TL), 9: (K.of(Fr(3, 2)), K.of(h), AX),
        10: (x10, L - h, AX), 11: (L - h, K.of(h), AX), 12: (L - Fr(3, 2), K.of(h), AX),
        13: (x13, y13, TL), 14: (L - h, L - h, AX), 15: (K.of(h), y15, AX),
        16: (L - h, K.of(Fr(3, 2)), AX)}
    return {'t': t, 'w': w, 'L': L, 'c': c, 's': s, 'c7': c7, 's7': s7, 'sq': sq, 'h': h, 'one': one, 'D': D, 'T': T}


def make_oracle(bits=None):
    """Isolating interval of t0 of width 2^-bits and its sign oracle."""
    A, B, k, steps = refine_root(PT, Fr(3, 8), Fr(1, 2), bits or BITS)
    return Oracle(A, B, k), steps


def geometry(orc, sq, L, h, verbose=True):
    """Containment (272 vertex values) and all 136 pairs x 8 directed edge
    normals.  Works for K elements and for rational constants alike."""
    fails = []
    res = {}

    def chk(cond, msg):
        if not cond:
            fails.append(msg)
            if verbose:
                print('FAIL:', msg)
        return cond

    def say(*a):
        if verbose:
            print(*a)

    # ---- Task 3: containment -------------------------------------------------
    def verts(i):
        xi, yi, (ci, si) = sq[i]
        out = []
        for (p, q) in ((h, h), (-h, h), (-h, -h), (h, -h)):
            out.append((xi + ci * p - si * q, yi + si * p + ci * q))
        return out

    V_ = {i: verts(i) for i in sq}
    wall_zero = []
    wall_min = None
    wall_min_where = None
    nstrict = 0
    for i in sq:
        for vi, (vx, vy) in enumerate(V_[i]):
            for nm, val in (('x>=0', vx), ('y>=0', vy), ('x<=L', L - vx), ('y<=L', L - vy)):
                sg, lo, hi = orc.sign(val)
                chk(sg >= 0, 'containment sq%d v%d %s' % (i, vi, nm))
                if sg == 0:
                    wall_zero.append('sq%d v%d %s' % (i, vi, nm))
                else:
                    nstrict += 1
                    if wall_min is None or lo < wall_min:
                        wall_min, wall_min_where = lo, 'sq%d v%d %s' % (i, vi, nm)
    wall_contacts = sorted({(int(z.split()[0][2:]), z.split()[2]) for z in wall_zero})
    say('containment: %d exact zeros, %d strict; min strict >= %.12f at %s' % (
        len(wall_zero), nstrict, float(wall_min or 0), wall_min_where))
    res['containment'] = {'values': 4 * 4 * 17, 'exact_zero': len(wall_zero), 'strict_positive': nstrict,
                           'min_strict_lower_bound_floor': floor_dec(Fr(wall_min or 0), 14),
                           'min_strict_at': wall_min_where,
                           'wall_contacts(square,wall)': [[a, b] for a, b in wall_contacts]}

    # ---- Task 3: 136 pairs, all 8 directed edge normals ---------------------
    pairs = []
    contact_pairs = []
    strict_min = None
    strict_min_pair = None
    ntests = 0
    names = ('+u', '-u', '+v', '-v')
    for i in range(17):
        for j in range(i + 1, 17):
            best = None          # (sign, lower bound) of max directed gap
            axes = []
            for (own, other) in ((i, j), (j, i)):
                xo, yo, (co, so) = sq[own]
                normals = ((co, so), (-co, -so), (-so, co), (so, -co))
                for ni, (nx, ny) in enumerate(normals):
                    hsup = nx * xo + ny * yo + h          # max of n.z over Q_own
                    vals = []
                    for (vx, vy) in V_[other]:
                        vals.append(nx * vx + ny * vy - hsup)
                    sgs = []
                    lows = []
                    for v in vals:
                        sg_, lo_, hi_ = orc.sign(v)
                        ntests += 1
                        sgs.append(sg_)
                        lows.append(lo_)
                    if min(sgs) < 0:
                        gsign, glo = -1, None
                    elif min(sgs) == 0:
                        gsign, glo = 0, Fr(0)
                    else:
                        gsign, glo = 1, min(lows)
                    axes.append({'own': own, 'normal': names[ni], 'gap_sign': gsign,
                                 'zero_vertices': [q for q in range(4) if sgs[q] == 0],
                                 'n': (nx, ny), 'a_own': (xo, yo), 'other': other})
                    if gsign >= 0:
                        if best is None or gsign > best[0] or (gsign == 1 and glo > best[1]):
                            best = (gsign, glo, own, names[ni])
            ok = chk(best is not None, 'pair (%d,%d) has a weakly separating edge line' % (i, j))
            rec = {'pair': [i, j]}
            if ok:
                rec['max_gap_sign'] = best[0]
                rec['axis'] = 'sq%d %s' % (best[2], best[3])
                if best[0] == 0:
                    zero_axes = [a for a in axes if a['gap_sign'] == 0]
                    rec['zero_axes'] = ['sq%d %s zero_vertices_of_sq%d=%s' % (
                        a['own'], a['normal'], j if a['own'] == i else i, a['zero_vertices'])
                        for a in zero_axes]
                    # contact type: V = only single zero vertices (vertex on edge);
                    # E = two zero vertices on one edge line with overlap of
                    # positive length (certified); P = collinear edges meeting
                    # in a single point (overlap exactly 0).
                    ctype = 'V'
                    olap_lo = None
                    for a in zero_axes:
                        if len(a['zero_vertices']) < 2:
                            continue
                        nx_, ny_ = a['n']
                        tx, ty = -ny_, nx_                 # unit tangent of the edge line
                        ta = tx * a['a_own'][0] + ty * a['a_own'][1]
                        zv = [V_[a['other']][q] for q in a['zero_vertices']]
                        tz = [tx * zx + ty * zy for (zx, zy) in zv]
                        # order the two projections of the other square's edge
                        s01 = orc.sign(tz[1] - tz[0])[0]
                        zlo, zhi = (tz[0], tz[1]) if s01 >= 0 else (tz[1], tz[0])
                        hi_end = ta + h if orc.sign(ta + h - zhi)[0] <= 0 else zhi
                        lo_end = ta - h if orc.sign(ta - h - zlo)[0] >= 0 else zlo
                        sg_o, lo_o, _ = orc.sign(hi_end - lo_end)
                        chk(sg_o >= 0, 'contact overlap sign pair (%d,%d)' % (i, j))
                        if sg_o > 0:
                            ctype = 'E'
                            olap_lo = lo_o if olap_lo is None else max(olap_lo, lo_o)
                        elif ctype != 'E':
                            ctype = 'P'
                    rec['type'] = ctype
                    if olap_lo is not None:
                        rec['edge_overlap_lower_bound_floor'] = floor_dec(olap_lo, 9)
                    contact_pairs.append(rec)
                else:
                    rec['gap_lower_bound_floor'] = floor_dec(best[1], 12)
                    if strict_min is None or best[1] < strict_min:
                        strict_min, strict_min_pair = best[1], (i, j, best[2], best[3])
            pairs.append(rec)
    say('pairs: %d, contacts (closed squares meet): %d, positive-gap pairs: %d, sign tests %d' % (
        len(pairs), len(contact_pairs), len(pairs) - len(contact_pairs), ntests))
    if strict_min is not None:
        say('min strict pair gap >= %.12f at %s' % (float(strict_min), strict_min_pair))
    for r in contact_pairs:
        say('  contact', r['pair'], r['type'], r.get('edge_overlap_lower_bound_floor', ''), r['zero_axes'])
    res['pairs'] = {'count': len(pairs), 'all_weakly_separated': all('max_gap_sign' in r for r in pairs),
                     'contact_pairs': [r['pair'] for r in contact_pairs],
                     'contact_detail': {'%d-%d' % tuple(r['pair']): r['zero_axes'] for r in contact_pairs},
                     'contact_type': {'%d-%d' % tuple(r['pair']): [r['type'], r.get('edge_overlap_lower_bound_floor')]
                                      for r in contact_pairs},
                     'min_strict_gap_lower_bound_floor': None if strict_min is None else floor_dec(strict_min, 14),
                     'min_strict_gap_pair': None if strict_min is None else list(strict_min_pair),
                     'directed_vertex_sign_tests': ntests,
                     'pair_table[i,j,best_axis,gap_floor_1e-12]': [
                         [r['pair'][0], r['pair'][1], r.get('axis'),
                          r.get('gap_lower_bound_floor', '0 (contact)' if r.get('max_gap_sign') == 0 else None)]
                         for r in pairs]}
    degree = {i: 0 for i in range(17)}
    for r in contact_pairs:
        degree[r['pair'][0]] += 1
        degree[r['pair'][1]] += 1
    res['contact_graph_degree_squares'] = degree
    res['wall_contact_count_by_square'] = {i: sorted({b for a, b in wall_contacts if a == i}) for i in range(17)}

    return fails, res


def main():
    t0clock = time.time()
    summ = {'object': 'E1 at U (SOLUTION.tex sec:constr, candidate_data.json)',
            'verifier': 'teams/team-a/runs/20260923-01/e1-exact-at-U/e1_exact_verify.py'}

    # ---- Task 1: P_t, isolating interval, Sturm ------------------------------
    a0, b0 = Fr(3, 8), Fr(1, 2)
    va, vb = peval(PT, a0), peval(PT, b0)
    check(va != 0 and vb != 0 and sgn(va) * sgn(vb) < 0, 'P_t sign change on [3/8,1/2]')
    nroots = count_roots(PT, a0, b0)
    check(nroots == 1, 'P_t has exactly one root in (3/8,1/2]  (Sturm) got %d' % nroots)
    nreal_t = count_real(PT)
    summ['P_t'] = {'coeffs_low_to_high': PT, 'real_roots': nreal_t,
                   'roots_in_[3/8,1/2]': nroots, 'P(3/8)': str(va), 'P(1/2)': str(vb)}
    A, B, k, steps = refine_root(PT, a0, b0, BITS)
    orc = Oracle(A, B, k)
    width = orc.b - orc.a
    check(width < Fr(1, 10 ** 40), 'isolating interval width < 1e-40')
    summ['t0_interval'] = {'a': '%d/2^%d' % (A, k), 'b': '%d/2^%d' % (B, k),
                           'width': '2^-%d' % k,
                           'a_decimal_floor_50': str((A * 10 ** 50) >> k)}
    print('t0 in [%s, %s], width 2^-%d, bisections %d' % (
        str((A * 10 ** 45) >> k), str((B * 10 ** 45 + (1 << k) - 1) >> k), k, steps))

    # irreducibility of P_t over Q (mod-p degree patterns)
    primes = [p for p in primes_upto(400)]
    irr_t, used_t = irreducible_by_patterns(PT, primes)
    check(irr_t, 'P_t irreducible over Q by degree patterns')
    summ['P_t']['irreducible'] = irr_t
    summ['P_t']['irreducibility_patterns'] = [[p, pat] for p, pat in used_t]
    print('P_t irreducible:', irr_t, 'using', [(p, pat) for p, pat in used_t])

    # ---- Task 2: exact data in K --------------------------------------------
    data = build_data()
    t, w, L, c, s, c7, s7, sq, h, one, D, T = (data[n] for n in ('t', 'w', 'L', 'c', 's', 'c7', 's7', 'sq', 'h', 'one', 'D', 'T'))
    print('K data built  %.1fs' % (time.time() - t0clock))

    # identities (V2) and the chain identity L(c+s) = 2c+3s+3
    ids = {
        'c^2+s^2-1': c * c + s * s - 1,
        'c7^2+s7^2-1': c7 * c7 + s7 * s7 - 1,
        'L(c+s)-(2c+3s+3)': L * (c + s) - (2 * c + 3 * s + 3),
    }
    summ['identities'] = {}
    for name, v in ids.items():
        check(v.iszero(), 'identity %s == 0 in K' % name)
        summ['identities'][name] = v.iszero()

    # angle ranges: tilted squares have c>0, s>0, c7>0, s7>0 (informative)
    for nm, v in (('c', c), ('s', s), ('c7', c7), ('s7', s7), ('w', w)):
        sg, lo, hi = orc.sign(v)
        check(sg == 1, '%s > 0' % nm)

    # cross-check against candidate_data.json (60-digit decimals)
    cd = json.load(open(CAND))
    maxdev = Fr(0)
    for e in cd['squares']:
        i = e['i']
        xi, yi, (ci, si) = sq[i]
        for nm, val in (('x', xi), ('y', yi), ('cos', ci), ('sin', si)):
            dec = dec_to_fr(e[nm])
            lo, hi = orc.enclose(val - dec)
            dev = max(abs(lo), abs(hi))
            maxdev = max(maxdev, dev)
    for nm, val in (('L', L), ('t0', t)):
        dec = dec_to_fr(cd[nm])
        lo, hi = orc.enclose(val - dec)
        maxdev = max(maxdev, abs(lo), abs(hi))
    check(maxdev < Fr(1, 10 ** 55), 'candidate_data.json decimals within 1e-55 of exact data')
    summ['json_crosscheck_max_abs_dev_upper_bound'] = '%.3e' % float(maxdev)
    print('JSON cross-check: max |exact - decimal| <= %.3e' % float(maxdev))

    # ---- Task 4 (and link to U): P_L, bracket, U < V ------------------------
    PLd = [4775, -190430, 3501307, -39318012, 300416928, -1640654808, 6502333062,
           -18310153596, 32970034584, -18522084588, -93528282146, 350268230564,
           -662986732745, 808819596154, -660388959899, 358189195800, -126167814419,
           26662976550, -2631254953]
    PL = list(reversed(PLd))
    acc = K.of(0)
    for cc in PLd:
        acc = acc * L + cc
    check(acc.iszero(), 'P_L(L) == 0 in K')
    lo_b, hi_b = Fr(46755, 10000), Fr(46756, 10000)
    V = Fr(11689, 2500)
    check(V == hi_b, 'V = 11689/2500 = 4.6756')
    s1, lo1, _ = orc.sign(L - lo_b)
    s2, lo2, _ = orc.sign(hi_b - L)
    check(s1 == 1 and s2 == 1, '4.6755 < L(t0) < 4.6756')
    nPL = count_roots(PL, lo_b, hi_b)
    check(peval(PL, lo_b) != 0 and peval(PL, hi_b) != 0, 'P_L nonzero at bracket ends')
    check(nPL == 1, 'P_L has exactly one root in (4.6755,4.6756] (Sturm)')
    nreal_L = count_real(PL)
    contentL = 0
    for cc in PL:
        contentL = gcd(contentL, cc)
    irr_L, used_L = irreducible_by_patterns(PL, primes)
    check(irr_L, 'P_L irreducible over Q by degree patterns')
    # U refined directly from P_L, compared with the enclosure of L(t0)
    UA, UB, Uk, _ = refine_root(PL, lo_b, hi_b, 160)
    _, Llo, Lhi = orc.sign(L)
    check(Fr(UA, 1 << Uk) <= Lhi and Llo <= Fr(UB, 1 << Uk), 'P_L-refined U interval meets L(t0) enclosure')
    check(Fr(UB, 1 << Uk) - Fr(UA, 1 << Uk) < Fr(1, 10 ** 40), 'U interval width < 1e-40')
    sV, Vgap, _ = orc.sign(V - L)
    check(sV == 1, 'U < V')
    summ['U'] = {
        'P_L_coeffs_high_to_low': PLd, 'P_L_content': contentL,
        'P_L_real_roots': nreal_L, 'P_L_roots_in_(4.6755,4.6756]': nPL,
        'P_L(L(t0))==0_in_K': acc.iszero(), 'P_L_irreducible': irr_L,
        'P_L_irreducibility_patterns': [[p, pat] for p, pat in used_L],
        'U_interval_from_P_L': ['%d/2^%d' % (UA, Uk), '%d/2^%d' % (UB, Uk)],
        'U_decimal_floor_45': str((UA * 10 ** 45) >> Uk),
        'V_minus_U_lower_bound_floor_1e-12': str(Fr(int(Vgap * 10 ** 12), 10 ** 12)),
        '4.6755<U<4.6756': s1 == 1 and s2 == 1, 'U<V': sV == 1}
    print('U in (%s..., %s...) ; V-U >= %.6e' % (
        str((UA * 10 ** 45) >> Uk), str((UB * 10 ** 45) >> Uk), float(Vgap)))

    # Q(U) = K: powers 1, L, ..., L^17 are linearly independent in K
    rows = []
    pw = K.of(1)
    for e in range(18):
        rows.append([pw.c[i] if i < len(pw.c) else Fr(0) for i in range(18)])
        pw = pw * L
    # solve for coefficients g with sum_e g_e L^e = t  (Gaussian elimination)
    Mx = [[rows[e][i] for e in range(18)] + [Fr(1) if i == 1 else Fr(0)] for i in range(18)]
    rank = 0
    piv_cols = []
    for col in range(18):
        pr = None
        for r in range(rank, 18):
            if Mx[r][col] != 0:
                pr = r
                break
        if pr is None:
            continue
        Mx[rank], Mx[pr] = Mx[pr], Mx[rank]
        pv = Mx[rank][col]
        Mx[rank] = [x / pv for x in Mx[rank]]
        for r in range(18):
            if r != rank and Mx[r][col] != 0:
                f = Mx[r][col]
                Mx[r] = [x - f * y for x, y in zip(Mx[r], Mx[rank])]
        piv_cols.append(col)
        rank += 1
    check(rank == 18, 'powers of L span K (Q(U)=K, deg U = 18)')
    g = [Mx[r][18] for r in range(18)]
    # verify t == g(L) exactly
    acc2 = K.of(0)
    for cc in reversed(g):
        acc2 = acc2 * L + cc
    check((acc2 - t).iszero(), 't == g(L) in K')
    maxlen = max(len(str(x)) for x in g)
    summ['Q(U)=K'] = {'rank_of_powers_of_L': rank, 't_as_poly_in_U_verified': (acc2 - t).iszero(),
                      'max_coefficient_string_length': maxlen}
    with open(os.path.join(HERE, 't_in_terms_of_U.json'), 'w') as fh:
        json.dump({'note': 't0 = g(U), g low->high, exact rationals; verified by e1_exact_verify.py',
                   'g': [str(x) for x in g]}, fh, indent=0)
    print('Q(U)=K: rank %d; t = g(U) verified (max coeff string %d chars)' % (rank, maxlen))

    gfails, gres = geometry(orc, sq, L, h)
    FAIL.extend(gfails)
    summ.update(gres)

    summ['failures'] = FAIL
    summ['verdict_checks_pass'] = not FAIL
    summ['runtime_seconds'] = round(time.time() - t0clock, 1)
    with open(os.path.join(HERE, 'e1_summary.json'), 'w') as fh:
        json.dump(summ, fh, indent=1, sort_keys=False)
    pr = summ['pairs']
    types = pr['contact_type']
    verdict = {
        'object': 'E1 (SOLUTION.tex sec:constr + candidate_data.json)',
        'verdict': 'SOUND' if not FAIL else 'FAILED',
        'failures': FAIL,
        'field': 'K = Q[t]/(P_t) = Q(U); P_t, P_L irreducible; t0 in (3/8,1/2) unique root; U unique root of P_L in (4.6755,4.6756)',
        't0_interval_width': summ['t0_interval']['width'],
        'U_decimal_truncated': '4.' + summ['U']['U_decimal_floor_45'][1:],
        'U<V': summ['U']['U<V'], 'V-U>=': summ['U']['V_minus_U_lower_bound_floor_1e-12'],
        'identities_exact': summ['identities'],
        'containment': {'zero': summ['containment']['exact_zero'], 'strict': summ['containment']['strict_positive'],
                        'min_strict>=': summ['containment']['min_strict_lower_bound_floor']},
        'pairs_weakly_separated': '%d/136' % sum(1 for r in pr['pair_table[i,j,best_axis,gap_floor_1e-12]'] if r[2]),
        'contact_pairs': len(pr['contact_pairs']),
        'contact_types': {tp: sorted(k for k, v in types.items() if v[0] == tp) for tp in ('E', 'V', 'P')},
        'min_strict_pair_gap>=': pr['min_strict_gap_lower_bound_floor'],
        'min_strict_pair_gap_pair': pr['min_strict_gap_pair'],
        'wall_contacts': summ['containment']['wall_contacts(square,wall)'],
    }
    with open(os.path.join(HERE, 'e1_verdict.json'), 'w') as fh:
        json.dump(verdict, fh, indent=1)
    print('runtime %.1fs' % (time.time() - t0clock))
    print('ALL CHECKS PASS' if not FAIL else 'FAILURES: %d' % len(FAIL))
    return 0 if not FAIL else 1


if __name__ == '__main__':
    sys.exit(main())
