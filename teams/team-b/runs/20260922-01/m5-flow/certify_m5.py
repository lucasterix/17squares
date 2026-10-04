"""Exact certificate for Theorem M5 (conditional): at most FIVE tilts above delta.

Team B worker m5-flow, round 20260922-01.  Standard library only; every decision is
a fractions.Fraction comparison or an integer computation.  Imports no master or
worker code: the trigonometric kernel below is written independently (pi from
Gauss's arctangent formula, verified by Gaussian-integer arithmetic; sin/cos from
alternating Taylor partial sums).  The only inputs taken from the master's table are
the free parameter CHOICES (delta, beta, H, S) of rows F1-F13; every constant and
every hypothesis is recomputed and rechecked here.

Replay:   python certify_m5.py
Expected: 'M5 EXACT_PASS: 13 rows ...' and certificate_m5.json rewritten
          (byte-identical on replay).
"""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json

V = F(11689, 2500)
DEN = 10 ** 45


def fl(x, n=DEN):  # round down to denominator n
    return F(x.numerator * n // x.denominator, n)


def ce(x, n=DEN):  # round up to denominator n
    return -fl(-x, n)


# ---------------------------------------------------------------- pi enclosure
def atan_bounds(k, terms=40):
    """0 < 1/k <= 1: alternating series with decreasing terms brackets arctan(1/k)."""
    x = F(1, k)
    s = F(0)
    for j in range(terms):
        s += (-1) ** j * x ** (2 * j + 1) / (2 * j + 1)
    nxt = (-1) ** terms * x ** (2 * terms + 1) / (2 * terms + 1)
    lo, hi = (s, s + nxt) if nxt > 0 else (s + nxt, s)
    return fl(lo), ce(hi)


def gauss_identity_holds():
    """(18+i)^12 (57+i)^8 (239-i)^5 is a positive real multiple of (1+i).
    Hence 12 atan(1/18)+8 atan(1/57)-5 atan(1/239) = pi/4 + 2 pi k; the enclosure
    below places the left side in (0, pi/2), so k = 0."""
    def mul(a, b):
        return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])
    z = (1, 0)
    for _ in range(12):
        z = mul(z, (18, 1))
    for _ in range(8):
        z = mul(z, (57, 1))
    for _ in range(5):
        z = mul(z, (239, -1))
    return z[0] == z[1] and z[0] > 0


assert gauss_identity_holds()
_a18, _a57, _a239 = atan_bounds(18), atan_bounds(57), atan_bounds(239)
PI_LO = fl(4 * (12 * _a18[0] + 8 * _a57[0] - 5 * _a239[1]))
PI_HI = ce(4 * (12 * _a18[1] + 8 * _a57[1] - 5 * _a239[0]))
assert 0 < (12 * _a18[1] + 8 * _a57[1] - 5 * _a239[0]) < F(3, 2)  # sum in (0, pi/2)
assert F('3.1415926535897932384626') < PI_LO < PI_HI < F('3.1415926535897932384627')


# ---------------------------------------------------------------- sin / cos
def sin_bounds(x, n=30):
    """0 <= x <= 1: partial sums through odd/even counts of terms bracket sin x."""
    assert 0 <= x <= 1
    t = x; s = x
    for j in range(1, n):
        t = -t * x * x / ((2 * j) * (2 * j + 1)); s += t
    t2 = -t * x * x / ((2 * n) * (2 * n + 1))
    return (fl(min(s, s + t2)), ce(max(s, s + t2)))


def cos_bounds(x, n=30):
    assert 0 <= x <= 1
    t = F(1); s = F(1)
    for j in range(1, n):
        t = -t * x * x / ((2 * j - 1) * (2 * j)); s += t
    t2 = -t * x * x / ((2 * n - 1) * (2 * n))
    return (fl(min(s, s + t2)), ce(max(s, s + t2)))


def trig(value, unit):
    """Enclosures (c-,c+),(s-,s+) of cos, sin of an angle in [0, 1] rad."""
    value = F(value)
    if unit == 'rad':
        xl = xh = value
    else:
        xl, xh = value * PI_LO / 180, value * PI_HI / 180
    assert 0 <= xl <= xh <= 1
    s = (sin_bounds(xl)[0], sin_bounds(xh)[1])  # sin increasing on [0,1]
    c = (cos_bounds(xh)[0], cos_bounds(xl)[1])  # cos decreasing on [0,1]
    return c, s


def ell(Hh, w):  # length of the chord-superlevel interval {chord >= Hh}
    return w - Hh * (w * w - 1)


def eW(Hh, w):  # wall excess e_Hh(w)
    return 1 - w + Hh * (w * w - 1) / 2


# ---------------------------------------------------------------- combinatorics
NAMES = ['q0', 'r3', 'q1', 'r2', 'q2', 'r1', 'q3', 'r0']   # merged order; q = even
INTS = [tuple(range(i, i + k)) for k in (2, 3, 4) for i in range(0, 9 - k)]  # 5 lines span 2S>=1
INTS = [I for I in INTS if any(j % 2 == 0 for j in I) and any(j % 2 == 1 for j in I)]
# pinned squares: mandatory R-lines (J contains them) and H-lines
PIN_R = {'P1': {1, 2}, 'P2': {3, 4}, 'P3': {5, 6}}
PIN_H = {'P1': {2}, 'P2': {3, 4}, 'P3': {5}}


def line_cap(H, R, nH, nR):
    """Largest n>=0 with n+nH chords >=H and nR chords >R fitting in length V
    (sum <= V, strict when nR>0).  -1 if even n=0 does not fit."""
    best = -1
    for n in range(0, 6):
        tot = H * (n + nH) + R * nR
        if (tot < V) if nR > 0 else (tot <= V):
            best = n
    return best


def max_A(caps):
    """Max number of A-squares, each occupying an interval of >=2 consecutive
    lines containing a q and an r, with at most caps[L] A's on line L.
    Replacing an interval by a 2-line subinterval containing a q and an r only
    frees capacity (every 3- or 4-line interval contains such a pair), so it suffices
    to optimise over the 7 adjacent pairs: path DP."""
    if min(caps) < 0:
        return -1
    best = {a: a for a in range(0, caps[0] + 1)}
    for i in range(1, 7):
        nb = {}
        for ap, v in best.items():
            for a in range(0, caps[i] - ap + 1):
                nb[a] = max(nb.get(a, -1), v + a)
        best = nb
    return max(v for a, v in best.items() if a <= caps[7])


def enumerate_patterns(H, R, ms=(3, 4, 5)):
    out = []
    pin_opts = {P: [I for I in INTS if PIN_R[P] <= set(I)] for P in PIN_R}
    for m in ms:
        nA = 17 - m
        for J1, J2, J3 in product(pin_opts['P1'], pin_opts['P2'], pin_opts['P3']):
            for ex in product(INTS, repeat=m - 3):
                caps = []
                for L in range(8):
                    nH = sum(1 for P in PIN_H if L in PIN_H[P])
                    nR = sum(1 for P, J in (('P1', J1), ('P2', J2), ('P3', J3))
                             if L in J and L not in PIN_H[P])
                    nR += sum(1 for J in ex if L in J)
                    caps.append(line_cap(H, R, nH, nR))
                if max_A(caps) >= nA:
                    out.append({'m': m, 'P1': J1, 'P2': J2, 'P3': J3, 'extras': ex, 'caps': caps})
    return out


def squeeze_applicable(p):
    """The survivor must be the split-tails pattern in the form used by the proof:
    total capacity equals 2*(#A) (forces every A onto exactly 2 lines and every line
    to be saturated), cap(r3)=cap(q3)=3, one extra with J containing {q0,r3}
    and a different extra with J containing {q3,r0}."""
    nA = 17 - p['m']
    ex = p['extras']
    if sum(p['caps']) != 2 * nA or p['caps'][1] != 3 or p['caps'][6] != 3:
        return False
    ys = [i for i, J in enumerate(ex) if {0, 1} <= set(J)]
    xs = [i for i, J in enumerate(ex) if {6, 7} <= set(J)]
    return any(i != j for i in ys for j in xs)


# ---------------------------------------------------------------- one row
def certify(name, delta, unit, beta_deg, H, S):
    delta, beta_deg, H, S = F(delta), F(beta_deg), F(H), F(S)
    R = V - 4 * H
    chk = {}
    chk['H<=1, 5H>V, 1/2<R<H'] = H <= 1 and 5 * H > V and F(1, 2) < R < H
    (cdl, cdh), (sdl, sdh) = trig(delta, unit)
    (cbl, cbh), (sbl, sbh) = trig(beta_deg, 'deg')
    wd_hi = cdh + sdh
    wb_lo, wb_hi = cbl + sbl, cbh + sbh
    csb_hi = cbh * sbh
    chk['w(delta) < w(beta)'] = wd_hi < wb_lo
    a = fl(1 / wd_hi, 10 ** 9)          # a <= 1/w(delta)
    b = fl(1 / wb_hi, 10 ** 9)          # b <= 1/w(beta) <= 1/w(t) for t<=beta
    chk['a>=b'] = a >= b
    chk['chain: 2+a+2b>V'] = 2 + a + 2 * b > V
    # ell_H, ell_R decrease on [1, sqrt2] (H,R>1/2): lower bounds at the upper widths
    SA = ell(H, wd_hi); ZH = fl(ell(H, wb_hi) / 2, 10 ** 9); ZR = fl(ell(R, wb_hi) / 2, 10 ** 9)
    chk['0<S<=1'] = 0 < S <= 1
    chk['S<=ell_H(w(delta))'] = S <= SA
    chk['S<=ell_R(w(beta))'] = S <= ell(R, wb_hi)
    # e_H, e_R convex: max over [1, w+] at an endpoint (value 0 at w=1)
    E = ce(max(F(0), eW(H, wd_hi), eW(R, wb_hi)), 10 ** 9)
    Pm = {k: 1 + (2 * k - 1) * b / 2 for k in (1, 2, 3)}
    Pp = {k: V - 1 - (7 - 2 * k) * b / 2 for k in (1, 2, 3)}
    Z = {1: ZH, 2: ZH, 3: ZR}
    c_lo = max([V - 1 + E - 3 * S] + [Pp[k] - Z[k] - k * S for k in (1, 2, 3)])
    c_hi = min([S] + [Pm[k] + Z[k] - k * S for k in (1, 2, 3)])
    chk['phase window nonempty'] = c_lo < c_hi
    # ---- new conditions
    d_min = V - 2 * c_hi - 3 * S
    d_max = V - 2 * c_lo - 3 * S
    chk['interleave 0<d<S'] = 0 < d_min and d_max < S
    chk['5 consecutive lines span 2S>=1'] = 2 * S >= 1
    # (N2) spans used in the written proof: q3-r3 = 3S-d, q3-q0 = r0-r3 = 3S, r0-q0 = 3S+d
    chk['(N2) 3S-d>=1'] = 3 * S - d_max >= 1
    r3_max = V - c_lo - 3 * S          # r3 = V - c - 3S
    q3_min = c_lo + 3 * S
    chk['r3<=1 (phi monotone)'] = r3_max <= 1
    chk['p2>r3 and p4<q3'] = Pm[1] > r3_max and Pp[3] < q3_min
    chk['w(beta)>r3'] = wb_lo > r3_max
    phi_lo = (wb_lo - r3_max) / csb_hi
    Ymin = min(F(1), phi_lo, R + d_min / csb_hi)
    chk['P-chord < 1 forced: 3H+1+Ymin>V'] = 3 * H + 1 + Ymin > V
    rho = V - 3 * H - Ymin
    chk['rho>=0'] = rho >= 0
    ustar = wb_lo / 2 - rho * csb_hi
    span_max = 2 * c_hi + 6 * S - V   # q3 - r3 = 2c + 6S - V
    squeeze_margin = 2 * b - (span_max - 2 * ustar)
    chk['tail squeeze: q3-r3-2u* < 2b'] = squeeze_margin > 0
    # ---- combinatorics (exact capacity arithmetic)
    pats = enumerate_patterns(H, R)
    chk['m<=4: no surviving pattern'] = all(p['m'] == 5 for p in pats)
    chk['m=5: every survivor is split tails'] = all(squeeze_applicable(p) for p in pats)
    ok = all(chk.values())
    return {
        'name': name, 'delta': str(delta), 'delta_unit': unit, 'beta_degrees': str(beta_deg),
        'H': str(H), 'R': str(R), 'S': str(S), 'a': str(a), 'b': str(b), 'E': str(E),
        'ZH': str(ZH), 'ZR': str(ZR), 'c_window': [str(c_lo), str(c_hi)],
        'window_width': str(c_hi - c_lo), 'd_range': [str(d_min), str(d_max)],
        'r3_max': str(r3_max), 'Ymin': str(Ymin), 'rho': str(rho), 'u_star': str(ustar),
        'q3_minus_r3_max': str(span_max), 'squeeze_margin': str(squeeze_margin),
        'squeeze_margin_float_display': float(squeeze_margin),
        'survivors': [{'m': p['m'], 'P1': [NAMES[j] for j in p['P1']], 'P2': [NAMES[j] for j in p['P2']],
                       'P3': [NAMES[j] for j in p['P3']],
                       'extras': [[NAMES[j] for j in J] for J in p['extras']], 'caps': p['caps']}
                      for p in pats],
        'checks': chk, 'certified': ok}


# master's free parameter choices (delta, unit, beta in degrees, H, S) for F1-F13
ROWS = [
    ('F1', '1/64', 'rad', '207/25', '1', '233653859/250000000'),
    ('F2', '1/2', 'deg', '207/25', '1', '0.934574228'),
    ('F3', '2', 'deg', '827/100', '1', '0.934755636'),
    ('F4', '3', 'deg', '206/25', '1', '0.934829731'),
    ('F5', '7/2', 'deg', '823/100', '1', '0.932909112'),
    ('F6', '4', 'deg', '41/5', '1249/1250', '0.928155047'),
    ('F7', '41/10', 'deg', '204/25', '9967/10000', '0.926672312'),
    ('F8', '21/5', 'deg', '203/25', '9943/10000', '0.925198659'),
    ('F9', '43/10', 'deg', '202/25', '4959/5000', '0.923727296'),
    ('F10', '22/5', 'deg', '201/25', '4947/5000', '0.92226479'),
    ('F11', '9/2', 'deg', '801/100', '9869/10000', '0.920937795'),
    ('F12', '23/5', 'deg', '797/100', '1969/2000', '0.919486435'),
    ('F13', '47/10', 'deg', '194/25', '9759/10000', '0.91918292'),
]


def e1_control():
    """Negative control: the exact-data candidate E1 must lie OUTSIDE every domain.
    Folded tilt > delta  <=>  min(|cos|,|sin|) > tan(delta) * max(|cos|,|sin|).
    Uses the 60-digit decimal data as exact rationals (margins are huge)."""
    root = Path(__file__).resolve().parents[5]
    data = json.loads((root / 'archive' / 'legacy_workspace' / 'candidate_data.json').read_text())
    res = {}
    for name, delta, unit, beta, H, S in ROWS:
        (cl, ch), (sl, sh) = trig(delta, unit)
        (bcl, bch), (bsl, bsh) = trig(beta, 'deg')
        n_big = 0; n_above_beta = 0
        for q in data['squares']:
            c, s = abs(F(q['cos'])), abs(F(q['sin']))
            lo, hi = min(c, s), max(c, s)
            if lo * cl > hi * sh:                             # certainly tan(tilt) > tan(delta)
                n_big += 1
            if lo * bcl > hi * bsh:                           # certainly tilt > beta
                n_above_beta += 1
        res[name] = {'tilts_above_delta': n_big, 'tilts_above_beta': n_above_beta,
                     'outside_domain': n_big > 5 or n_above_beta > 0}
    return res


if __name__ == '__main__':
    rows = [certify(*r) for r in ROWS]
    for r in rows:
        print(r['name'], 'PASS' if r['certified'] else 'FAIL', 'delta', r['delta'], r['delta_unit'],
              'beta', r['beta_degrees'], 'H', r['H'], 'squeeze margin %.6f' % r['squeeze_margin_float_display'],
              'survivors', len(r['survivors']))
        if not r['certified']:
            print('   failed checks:', [k for k, v in r['checks'].items() if not v])
    e1 = e1_control()
    print('E1 control:', {k: (v['tilts_above_delta'], v['tilts_above_beta'], v['outside_domain']) for k, v in e1.items()})
    assert all(r['certified'] for r in rows)
    assert all(v['outside_domain'] for v in e1.values())
    # control: the abstraction alone does NOT exclude m = 6 (first row)
    H1 = F(ROWS[0][4]); six = enumerate_patterns(H1, V - 4 * H1, ms=(6,))
    assert len(six) > 0
    result = {'status': 'EXACT_PASS (conditional on the RP4 framework; see M5_THEOREM.tex)',
              'scope': 'No packing of 17 unit squares in side L<=11689/2500 with all tilts <= beta and at most FIVE tilts > delta (rows F1-F13).',
              'pi_enclosure': [str(PI_LO), str(PI_HI)],
              'rows': rows, 'E1_negative_control': e1,
              'm6_control': {'row': 'F1', 'surviving_labelled_patterns': len(six),
                             'first': {'P1': [NAMES[j] for j in six[0]['P1']], 'P2': [NAMES[j] for j in six[0]['P2']],
                                       'P3': [NAMES[j] for j in six[0]['P3']],
                                       'extras': [[NAMES[j] for j in J] for J in six[0]['extras']],
                                       'caps': six[0]['caps']}}}
    Path(__file__).with_name('certificate_m5.json').write_text(json.dumps(result, indent=1) + '\n')
    print('M5 EXACT_PASS: %d rows certified; E1 outside all domains; m=6 abstraction has %d surviving patterns (not excluded).'
          % (len(rows), len(six)))
