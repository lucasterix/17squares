"""Independent exact-arithmetic kernel for the audit of TEAM-A-R01-RP4O1.

Written by adversary-rp4o1 (run 20260923-01). It does not import or copy any
producer code. Everything is fractions.Fraction; no floats are used in any
decision.

Enclosure method (deliberately different from the producer's kernels):
  * pi from Euler's identity  pi/4 = arctan(1/2) + arctan(1/3)
    (tan(arctan(1/2)+arctan(1/3)) = (5/6)/(5/6) = 1 and the sum lies in
    (0, pi/2)).  Each arctan is bracketed by two consecutive partial sums of
    its alternating series with decreasing terms (0 < x <= 1/2).
  * sin and cos at a rational point x with 0 <= x <= 1 by Taylor polynomials
    with the Lagrange remainder bound |R| <= |x|^(n+1)/(n+1)!.
  * w(t) = cos t + sin t is increasing on [0, pi/4]; an angle interval
    [x_lo, x_hi] inside [0, pi/4] therefore gives
    w in [W_lo(x_lo), W_hi(x_hi)].
All intermediate bounds are rounded outward to denominator 10**60.
"""
from fractions import Fraction as Fr
import re

V = Fr(11689, 2500)
DEN = 10 ** 60


def rdown(x):
    return Fr((x.numerator * DEN) // x.denominator, DEN)


def rup(x):
    return Fr(-((-x.numerator * DEN) // x.denominator), DEN)


def _atan_bracket(x, n_terms=260):
    """arctan(x) for rational 0 < x <= 1/2: bracket by consecutive partial sums."""
    s = Fr(0)
    prev = None
    term_pow = x
    x2 = x * x
    for n in range(n_terms + 1):
        prev = s
        s = s + (term_pow / (2 * n + 1) if n % 2 == 0 else -term_pow / (2 * n + 1))
        term_pow = term_pow * x2
        s = Fr(s)
    lo, hi = min(prev, s), max(prev, s)
    return rdown(lo), rup(hi)


def pi_bounds():
    a_lo, a_hi = _atan_bracket(Fr(1, 2))
    b_lo, b_hi = _atan_bracket(Fr(1, 3))
    return 4 * (a_lo + b_lo), 4 * (a_hi + b_hi)


PI_LO, PI_HI = pi_bounds()
assert Fr(314159, 100000) < PI_LO < PI_HI < Fr(314160, 100000)
assert PI_HI - PI_LO < Fr(1, 10 ** 55)


def _taylor_sin_cos(x, n=40):
    """Return (sin_lo, sin_hi, cos_lo, cos_hi) at rational x, 0 <= x <= 1."""
    assert 0 <= x <= 1
    # sin: sum_{k=0}^{n} (-1)^k x^(2k+1)/(2k+1)!  remainder <= x^(2n+3)/(2n+3)!
    s = Fr(0); c = Fr(0)
    fact = 1
    powx = Fr(1)
    # build terms up to degree 2n+2
    terms = []
    for d in range(0, 2 * n + 4):
        if d > 0:
            fact *= d
            powx *= x
        terms.append(powx / fact)          # x^d / d!
    for k in range(n + 1):
        s += (-1) ** k * terms[2 * k + 1]
        c += (-1) ** k * terms[2 * k]
    rs = terms[2 * n + 3]                  # x^(2n+3)/(2n+3)!
    rc = terms[2 * n + 2]                  # x^(2n+2)/(2n+2)!
    return rdown(s - rs), rup(s + rs), rdown(c - rc), rup(c + rc)


def w_point(x):
    """Enclosure of cos x + sin x at rational x in [0,1]."""
    sl, sh, cl, ch = _taylor_sin_cos(x)
    return sl + cl, sh + ch


def angle_interval(value, unit):
    """Rational enclosure [x_lo, x_hi] of an angle given as a decimal string."""
    v = Fr(value)
    if unit == 'rad':
        return v, v
    assert unit == 'deg'
    return rdown(v * PI_LO / 180), rup(v * PI_HI / 180)


def w_enclosure(value, unit):
    """[w_lo, w_hi] with w_lo <= cos t + sin t <= w_hi, t the given angle."""
    x_lo, x_hi = angle_interval(value, unit)
    assert 0 <= x_lo and x_hi * 4 < PI_LO, 'angle must lie in [0, pi/4)'
    lo = w_point(x_lo)[0]
    hi = w_point(x_hi)[1]
    assert 1 <= lo <= hi
    return lo, hi


def ell(H, w):
    """ell_H(w) = w - H(w^2-1)."""
    return w - H * (w * w - 1)


def e_fn(H, w):
    """e_H(w) = 1 - w + H(w^2-1)/2."""
    return 1 - w + H * (w * w - 1) / 2


# ---------------------------------------------------------------- tex parsing
TEX = 'research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex'
TEX_SHA256 = '0bb38b66d42f28b9d2129b76dd46820f8cd141c38849f674a14bc0bca3266c02'


def _num(tok):
    tok = tok.strip()
    return Fr(tok)


def parse_tables(root):
    """Parse the C and F tables straight from the upstream tex (c91f22d4)."""
    import hashlib, os
    path = os.path.join(root, TEX)
    raw = open(path, 'rb').read()
    assert hashlib.sha256(raw).hexdigest() == TEX_SHA256, 'upstream tex changed'
    txt = raw.decode()
    C, F = {}, {}
    for line in txt.splitlines():
        line = line.strip().rstrip('\\').strip()
        m = re.match(r'^(C\d+)\s*&(.*)$', line)
        if m:
            cells = [x.strip() for x in m.group(2).split('&')]
            row = C.setdefault(m.group(1), {})
            if len(cells) == 4:      # delta, beta, H, width
                d = cells[0]
                if 'rad' in d:
                    row['delta'] = (d.split('\\')[0].strip(), 'rad')
                else:
                    row['delta'] = (d, 'deg')
                row['beta'] = (cells[1], 'deg')
                row['H'] = _num(cells[2]); row['width_W'] = _num(cells[3])
            elif len(cells) == 5:    # a, b, S, E, Z
                for k, v in zip(('a', 'b', 'S', 'E', 'Z'), cells):
                    row[k] = _num(v)
            continue
        m = re.match(r'^(F\d+)\s*&(.*)$', line)
        if m:
            cells = [x.strip() for x in m.group(2).split('&')]
            row = F.setdefault(m.group(1), {})
            if len(cells) == 5:        # delta, beta, H, S, width
                d = cells[0]
                if 'rad' in d:
                    row['delta'] = (d.split('\\')[0].strip(), 'rad')
                else:
                    row['delta'] = (d, 'deg')
                row['beta'] = (cells[1], 'deg')
                row['H'] = _num(cells[2]); row['S'] = _num(cells[3]); row['width_W'] = _num(cells[4])
            elif len(cells) == 6:    # a, b, S_A^-, E, Z_H, Z_R
                for k, v in zip(('a', 'b', 'SA', 'E', 'ZH', 'ZR'), cells):
                    row[k] = _num(v)
    assert len(C) == 12 and all(len(r) == 9 for r in C.values()), C
    assert len(F) == 13 and all(len(r) == 11 for r in F.values()), F
    return C, F
