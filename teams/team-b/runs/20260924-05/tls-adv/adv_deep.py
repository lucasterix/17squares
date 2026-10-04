"""adv_deep.py -- adversary exact checks of TLS.tex constants, deep-band lemma, window lemma,
one-body brackets and the w0* bracket (independent of the producer's code).

python adv_deep.py   ->  ends with 'ADV DEEP DONE' (assertions are the checks; never use -O)
"""
from fractions import Fraction as Fr
import json
import math
import os
import random
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import adv_tls as T   # noqa: E402

LS = {'EXT461': Fr(461300, 99853), 'U_-': Fr(4675530093, 10 ** 9), 'V': Fr(11689, 2500)}
W_TEST, W_DESIGN = Fr(2031, 2000), Fr(2539, 2500)
OUT = {}


def lt_sqrt2(q):
    """exact: q < sqrt2"""
    return q < 0 or q * q < 2


def gt_sqrt2(q):
    return q > 0 and q * q > 2


def sqrt_bracket(q, k=40):
    """rational bracket lo <= sqrt(q) <= hi with hi-lo <= 2^-k (q >= 0 rational)."""
    lo, hi = Fr(0), Fr(max(1, math.ceil(q)))
    while hi - lo > Fr(1, 2 ** k):
        mid = (lo + hi) / 2
        if mid * mid <= q:
            lo = mid
        else:
            hi = mid
    return lo, hi


def consts():
    rows = []
    for name, L in LS.items():
        for w0 in ([W_TEST, W_DESIGN] if name == 'V' else [W_TEST]):
            A, l, Tt, tops = T.params(L, w0)
            g = l - Tt
            m = A - Tt
            d = L - 4
            if not (g == L - 2 * A - 2 * l and m == L - A - 3 * l):
                raise AssertionError('gap/margin identities')
            if not (g == 3 * w0 * w0 - 4 * w0 + L - 3):
                raise AssertionError('g(w0) formula')
            # window lemma hypothesis sqrt2 - delta > g  <=>  g + delta < sqrt2
            hyp = lt_sqrt2(g + d)
            thD = math.degrees(math.asin(1 / float(L - 3)))
            r = {'L': name, 'w0': str(w0), 'A': float(A), 'l': float(l), 'T': float(Tt), 'g': float(g), 'm': float(m),
                 'sqrt2-delta': math.sqrt(2) - float(d), 'thetaD_deg': thD, 'windowlemma_hyp': hyp,
                 'margin_lt_1': m < 1, 'delta_gt_half': d > Fr(1, 2)}
            rows.append(r)
            print('%-6s w0=%-10s A=%.6f l=%.6f T=%.6f g=%.6f m=%.6f sqrt2-d=%.6f thD=%.3f  W-hyp %s  m<1 %s d>1/2 %s' % (
                name, w0, r['A'], r['l'], r['T'], r['g'], r['m'], r['sqrt2-delta'], thD, hyp, r['margin_lt_1'],
                r['delta_gt_half']))
            if not (hyp and m < 1 and d > Fr(1, 2)):
                raise AssertionError('window lemma hypotheses fail at a target L')
    # the table of TLS.tex section 2 (6 decimals)
    table = {('EXT461', W_TEST): (0.999880, 0.984260, 0.332748, 0.651512, 0.667132, 0.794422, 38.124),
             ('U_-', W_TEST): (0.999880, 0.984260, 0.277009, 0.707251, 0.722871, 0.738683, 36.643),
             ('V', W_TEST): (0.999880, 0.984260, 0.276939, 0.707321, 0.722941, 0.738614, 36.641),
             ('V', W_DESIGN): (0.999878, 0.984157, 0.276627, 0.707530, 0.723252, 0.738614, 36.641)}
    for r in rows:
        exp = table[(r['L'], Fr(r['w0']))]
        got = (r['A'], r['l'], r['T'], r['g'], r['m'], r['sqrt2-delta'], r['thetaD_deg'])
        for e, x, nm in zip(exp, got, ('A', 'l', 'T', 'g', 'm', 's2d', 'thD')):
            tol = 0.0006 if nm == 'thD' else 6e-7
            if abs(e - x) > tol:
                print('   TABLE MISMATCH %s %s %s: table %s computed %.7f' % (r['L'], r['w0'], nm, e, x))
    OUT['constants'] = rows


def w0star():
    x = Fr(1, 64)
    lower = (x - x ** 3 / 6) + (1 - x * x / 2)            # sin >= x - x^3/6, cos >= 1 - x^2/2
    upper = x + (1 - x * x / 2 + x ** 4 / 24)              # sin <= x, cos <= 1 - x^2/2 + x^4/24
    ok = W_TEST < lower and upper < W_DESIGN
    print('w0* in (%.9f, %.9f); w_test=%.9f < lower %s; upper < w_design=%.9f %s' % (
        float(lower), float(upper), float(W_TEST), W_TEST < lower, float(W_DESIGN), upper < W_DESIGN))
    if not ok:
        raise AssertionError('w0* bracket')
    OUT['w0star'] = [str(lower), str(upper)]
    # tight-quadruple existence threshold T > 0  <=>  4w^2 - 5w + L - 4 < 0  <=> w < (5+sqrt(25-16 delta))/8
    thr = {}
    for name, L in LS.items():
        d = L - 4
        lo, hi = sqrt_bracket(25 - 16 * d)
        thr[name] = [float((5 + lo) / 8), float((5 + hi) / 8)]
        print('  tight quadruples exist iff w0 < w_T(%s) in [%.7f, %.7f]' % (name, thr[name][0], thr[name][1]))
    OUT['w_T'] = thr


def deep_band(nt=400, seed=11):
    """Lemma deep (a): for rational t, chord at |v| = lambda/2 is exactly delta, > delta just inside,
    < delta just outside; chord at |v| = ell(w)/2 is exactly 1 (GDEF-ENDPOINT-01); identities (b)."""
    rnd = random.Random(seed)
    cnt = 0
    for name, L in LS.items():
        d = L - 4
        for _ in range(nt):
            t = Fr(rnd.randrange(1, 10 ** 6), 10 ** 6) * Fr(41421356, 10 ** 8)   # theta in (0, ~45 deg)
            c, s = T.rot_t(t)
            if not (0 < s <= c):
                continue
            w = c + s
            lam = c + s - d * 2 * s * c
            ell = w - 2 * s * c
            if not (ell == 1 + w - w * w):
                raise AssertionError('ell identity')
            if not (lam - (c - s) == 2 * s * (1 - d * c) and lam - (c - s) > 0):
                raise AssertionError('lambda - (c-s) identity')
            cx, cy = Fr(5, 2), Fr(5, 2)
            P = T.Poly(T.square_verts(cx, cy, c, s))
            for sg in (1, -1):
                y = cy + sg * lam / 2
                a, b = P.chord(y)
                if b - a != d:
                    raise AssertionError('chord at lambda/2 is not exactly delta')
                eps = Fr(1, 10 ** 9)
                a, b = P.chord(y - sg * eps)
                if not b - a > d:
                    raise AssertionError('chord just inside not > delta')
                a, b = P.chord(y + sg * eps)
                if not b - a < d:
                    raise AssertionError('chord just outside not < delta')
                ye = cy + sg * ell / 2
                a, b = P.chord(ye)
                if b - a != 1:
                    raise AssertionError('GDEF endpoint: chord at ell/2 not exactly 1')
                a, b = P.chord(ye - sg * eps)
                if not b - a > 1:
                    raise AssertionError('chord inside ell/2 not > 1')
            cnt += 1
    # (b) monotonicity: lambda'(theta) = (c-s)(1-2 delta (c+s)) < 0 for delta > 1/2 (symbolic identity checked
    # on rational points via the derivative of the rational parametrisation is not needed: identity
    # cos t - sin t - 2 d cos 2t = (c-s)(1 - 2d(c+s)) since cos2t = (c-s)(c+s)).
    for _ in range(200):
        t = Fr(rnd.randrange(1, 10 ** 6), 10 ** 6) * Fr(41421356, 10 ** 8)
        c, s = T.rot_t(t)
        for L in LS.values():
            d = L - 4
            if not (c - s - 2 * d * (c * c - s * s) == (c - s) * (1 - 2 * d * (c + s))):
                raise AssertionError('lambda derivative identity')
    print('deep band (a) exact at %d rational tilts x 3 L (both sides, both endpoints, GDEF endpoint): PASS' % cnt)
    OUT['deep_band_checked'] = cnt


def onebody():
    """w*(L) = (2 + sqrt(25 - 6L + 3 sqrt2))/3: brackets of TLS.tex, via the exact condition
    g(w) + delta < sqrt2 (g(w) = 3w^2 - 4w + L - 3) at the bracket ends."""
    br = {'V': (Fr(1030143, 10 ** 6), Fr(1030145, 10 ** 6)), 'U_-': (Fr(1030207, 10 ** 6), Fr(1030209, 10 ** 6)),
          'EXT461': (Fr(1078153, 10 ** 6), Fr(1078155, 10 ** 6))}
    res = {}
    for name, (lo, hi) in br.items():
        L = LS[name]
        d = L - 4
        glo = 3 * lo * lo - 4 * lo + L - 3
        ghi = 3 * hi * hi - 4 * hi + L - 3
        a = lt_sqrt2(glo + d)
        b = gt_sqrt2(ghi + d)
        # other hypotheses at the lower end: 0 < T < l, delta > 1/2
        A, l, Tt, _ = T.params(L, lo)
        res[name] = {'cond_holds_at_lo': a, 'cond_fails_at_hi': b, 'T_lo': float(Tt)}
        print('onebody %-6s bracket (%s, %s): condition holds at lo %s, fails at hi %s; T(lo)=%.5f' % (
            name, float(lo), float(hi), a, b, float(Tt)))
        if not (a and b):
            raise AssertionError('one-body bracket wrong')
    OUT['onebody'] = res


def sharpness():
    """TLS.tex sec. 5 remark: a ~45 deg square centred at (L/2, middle-gap centre), L = V; min horizontal
    capacity 12 at w0 = 1.030143 (lower bracket end) and 16 at w0 = w* + 1e-4.  Own rational square:
    t = 41421/100000 (theta ~ 44.9997 deg)."""
    L = LS['V']
    c, s = T.rot_t(Fr(41421, 100000))
    res = {}
    for w0 in (Fr(1030143, 10 ** 6), Fr(1030245, 10 ** 6)):
        A, l, Tt, tops = T.params(L, w0)
        yc = (tops[1] + tops[2] - Tt) / 2
        P = T.square_verts(L / 2, yc, c, s)
        r = T.min_capacity([T.Poly(P)], L, w0)
        res[str(w0)] = r['min']
        print('sharpness w0=%s: min H capacity %d (window min %s)' % (float(w0), r['min'], r['window_min']))
    OUT['sharpness'] = res


if __name__ == '__main__':
    consts()
    w0star()
    deep_band()
    onebody()
    sharpness()
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    with open(os.path.join(HERE, 'out', 'deep.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(OUT, f, indent=1, default=str)
    print('ADV DEEP DONE')
