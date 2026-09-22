"""Own exact kernel for the four MP rows of ADJACENT_CHORD_THEOREM.tex @ 4973931.

Independent of the producer's Machin/Taylor kernel and of the Hutton/Lagrange
replay kernel: pi from Euler's identity pi/4 = arctan(1/2) + arctan(1/3)
(tan(x+y) = (1/2+1/3)/(1-1/6) = 1, x+y in (0,pi/2)); arctan, sin, cos by
Leibniz bracketing of alternating series whose terms decrease in modulus
(valid for 0 < x <= 1/2 for arctan, 0 < x <= 1 for sin/cos).  The width
w(t) = cos t + sin t is enclosed in two ways: (A) sin+cos directly, (B)
sqrt(1 + sin 2t) with exact integer square-root bounds; both must certify.

Constants a, b, S, E, L_R, L_J are PARSED FROM THE TeX TABLE (not from the
producer certificate); certificate.json values are compared only as data.
No producer code is imported or run.  Fractions only; floats are not used.

Replay:  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/mp-audit-analytic/own_kernel_check.py
Expected last line: OWN_KERNEL ALL_PASS (4 rows certified, 3 controls rejected)
"""
from fractions import Fraction as F
from math import isqrt
from pathlib import Path
import hashlib, json, re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
TEX = ROOT / 'research/master/adjacent-chord-budgets-20260922/ADJACENT_CHORD_THEOREM.tex'
CERT = ROOT / 'research/master/adjacent-chord-budgets-20260922/certificate.json'
TEX_SHA = '764eca2705d364bd1bb87f8f491e53d93ac004339a80653a46d67b07e00d60b6'
V = F(11689, 2500)
checks = []


def ok(name, cond):
    checks.append((name, bool(cond)))
    return bool(cond)


# ---------------- enclosures ----------------
def arctan_encl(x, n=90):
    """0 < x <= 1/2: partial sums of the alternating series bracket arctan x."""
    assert 0 < x <= F(1, 2)
    s, lo, hi = F(0), None, None
    for k in range(n):
        s += (-1) ** k * x ** (2 * k + 1) / (2 * k + 1)
        if k % 2 == 0:
            hi = s  # ends with a + term: upper bound
        else:
            lo = s  # ends with a - term: lower bound
    assert lo < hi
    return lo, hi


def floor_to(x, d):  # largest multiple of 1/d that is <= x (safe lower bound)
    return F((x.numerator * d) // x.denominator, d)


def ceil_to(x, d):  # smallest multiple of 1/d that is >= x (safe upper bound)
    return -floor_to(-x, d)


A2, A3 = arctan_encl(F(1, 2)), arctan_encl(F(1, 3))
PI = (floor_to(4 * (A2[0] + A3[0]), 10 ** 45), ceil_to(4 * (A2[1] + A3[1]), 10 ** 45))
ok('pi enclosure sane: 3.14159 < pi_lo < pi_hi < 3.14160',
   F(314159, 100000) < PI[0] < PI[1] < F(314160, 100000))


def sin_encl(x, n=40):
    assert 0 <= x <= 1
    if x == 0:
        return F(0), F(0)
    s, lo, hi = F(0), None, None
    term = x
    for k in range(n):
        s += term if k % 2 == 0 else -term
        if k % 2 == 0:
            hi = s
        else:
            lo = s
        term = term * x * x / ((2 * k + 2) * (2 * k + 3))
    return lo, hi


def cos_encl(x, n=40):
    assert 0 <= x <= 1
    if x == 0:
        return F(1), F(1)
    s, lo, hi = F(0), None, None
    term = F(1)
    for k in range(n):
        s += term if k % 2 == 0 else -term
        if k % 2 == 0:
            hi = s
        else:
            lo = s
        term = term * x * x / ((2 * k + 1) * (2 * k + 2))
    return lo, hi


def angle_encl(value, unit):
    v = F(value)
    if unit == 'rad':
        return v, v
    return floor_to(v * PI[0] / 180, 10 ** 42), ceil_to(v * PI[1] / 180, 10 ** 42)


def sqrt_encl(q, digits=10 ** 30):
    """Exact rational bounds lo <= sqrt(q) <= hi for rational q >= 0."""
    n = q.numerator * digits * digits // q.denominator
    r = isqrt(n)
    lo = F(r, digits)
    if lo * lo > q:
        lo = F(r - 1, digits)
    hi = F(r + 1, digits)
    while hi * hi < q:
        hi += F(1, digits)
    assert lo * lo <= q <= hi * hi
    return lo, hi


def width_encl(value, unit):
    """w(t) = cos t + sin t, increasing on [0, pi/4]; two derivations, take intersection
    after checking both are valid enclosures of the same interval."""
    xlo, xhi = angle_encl(value, unit)
    assert 0 <= xlo <= xhi <= F(7854, 10000)  # inside [0, pi/4]
    # (A) monotone: w(xlo) >= sin_lo(xlo)+cos_lo(xlo); w(xhi) <= sin_hi(xhi)+cos_hi(xhi)
    wa = (sin_encl(xlo)[0] + cos_encl(xlo)[0], sin_encl(xhi)[1] + cos_encl(xhi)[1])
    # (B) w^2 = 1 + sin 2t, sin increasing on [0, pi/2]
    s2lo, s2hi = sin_encl(2 * xlo)[0], sin_encl(2 * xhi)[1]
    wb = (sqrt_encl(1 + s2lo)[0], sqrt_encl(1 + s2hi)[1])
    ok(f'width({value} {unit}): derivations A and B overlap',
       max(wa[0], wb[0]) <= min(wa[1], wb[1]))
    return wa, wb


# ---------------- TeX table ----------------
tex = TEX.read_bytes()
ok('TeX sha256 equals MANIFEST/commit 4973931 value', hashlib.sha256(tex).hexdigest() == TEX_SHA)
txt = tex.decode()
rows_tex = {}
for m in re.finditer(r'^(MP[67][ab]) & ([0-9. &]+)\\\\', txt, re.M):
    vals = [F(x.strip()) for x in m.group(2).split('&')]
    assert len(vals) == 6
    rows_tex[m.group(1)] = dict(zip(['a', 'b', 'S', 'E', 'LR', 'LJ'], vals))
ok('four table rows parsed', sorted(rows_tex) == ['MP6a', 'MP6b', 'MP7a', 'MP7b'])
ok('TeX fixes H=1, R=1689/2500, J=4189/5000, eps=1/10^6',
   'H=1,\\quad R=\\frac{1689}{2500}' in txt and 'J=\\frac{4189}{5000}' in txt
   and '\\varepsilon=\\frac1{10^6}' in txt)

PARAM = {  # (delta, unit, beta_deg, mode) from the TeX instance table
    'MP6a': ('1/64', 'rad', '817/100', 6), 'MP6b': ('24/5', 'deg', '817/100', 6),
    'MP7a': ('1/64', 'rad', '782/100', 7), 'MP7b': ('21/4', 'deg', '782/100', 7),
}
H, eps = F(1), F(1, 10 ** 6)
R, J = V - 4 * H, (V - 3 * H) / 2
ok('R = V-4H = 1689/2500 and J = (V-3H)/2 = 4189/5000', R == F(1689, 2500) and J == F(4189, 5000))
ok('1/2 < R < J < H <= 1 and 5H > V', F(1, 2) < R < J < H <= 1 and 5 * H > V)
ok('capacity identities R+4H = V and 2J+3H = V', R + 4 * H == V and 2 * J + 3 * H == V)


def ell(h, w):
    return w - h * (w * w - 1)


def e(h, w):
    return 1 - w + h * (w * w - 1) / 2


def hypotheses(name, delta, unit, beta, mode, c):
    """Return dict of every displayed hypothesis (exact), for both width derivations."""
    a, b, S, E, LR, LJ = (c[k] for k in ('a', 'b', 'S', 'E', 'LR', 'LJ'))
    G, M = V - 2 - 2 * b, (V - 2 - b) / 2
    res = {}
    for tag, idx in (('A', 0), ('B', 1)):
        wd = width_encl(delta, unit)[idx]
        wb = width_encl(beta, 'deg')[idx]
        res[tag] = {
            'delta<beta (w_hi(delta) < w_lo(beta))': wd[1] < wb[0],
            'beta <= pi/4': F(beta) <= 45,
            '0<H<=1, 5H>V': 0 < H <= 1 and 5 * H > V,
            'a>=b>0 (displayed; unused)': a >= b > 0,
            'a <= 1/w(delta)': a * wd[1] <= 1,
            'b <= 1/w(beta)': b * wb[1] <= 1,
            '2+a+2b > V': 2 + a + 2 * b > V,
            # ell_H decreasing (H>1/2): ell_H(w(delta)) >= ell_H(w_hi)
            '0 < S <= ell_H(w(delta))': 0 < S <= ell(H, wd[1]),
            # e_H convex: e_H(w(delta)) <= max over enclosure endpoints
            'E >= max(0, e_H(w(delta)))': E >= max(F(0), e(H, wd[0]), e(H, wd[1])),
            '0 < eps < 1-E': 0 < eps < 1 - E,
            '0 < L_R <= ell_R(w(beta))': 0 < LR <= ell(R, wb[1]),
            '0 < L_J <= ell_J(w(beta))': 0 < LJ <= ell(J, wb[1]),
            'G+E+eps < S': G + E + eps < S,
            'M < S': M < S,
            'V-2-5b/2+E+eps < L_R/2': V - 2 - F(5, 2) * b + E + eps < LR / 2,
            'G < L_R': G < LR,
            'strong (M<L_J six / G<L_J seven)': (M < LJ) if mode == 6 else (G < LJ),
        }
    margins = {
        'chain': 2 + a + 2 * b - V, 'outer_probe_positive': 1 - E - eps,
        'outer_gap_coverage': S - G - E - eps, 'middle_gap_coverage': S - M,
        'outer_T_chord': LR / 2 - (V - 2 - F(5, 2) * b + E + eps),
        'weak_middle_T_chord': LR - G,
        'strong_middle_chords': LJ - (M if mode == 6 else G),
    }
    return res, margins, G, M


out_rows = {}
for name, (delta, unit, beta, mode) in PARAM.items():
    c = rows_tex[name]
    res, margins, G, M = hypotheses(name, delta, unit, beta, mode, c)
    for tag in ('A', 'B'):
        for k, v in res[tag].items():
            ok(f'{name} [{tag}] {k}', v)
    mn = min(margins.values())
    out_rows[name] = {'min_margin': str(mn), 'argmin': min(margins, key=margins.get),
                      'G': str(G), 'M': str(M), 'q0_minus_S': str(1 - c['E'] - eps - c['S']),
                      'guaranteed_T': mode, 'N_A_bound': 17 - mode}
    ok(f'{name}: count 17 - (3+3+3+3 - drops) = {mode}',
       17 - (12 - (1 if mode == 6 else 2)) == mode)

ok('MP6 stated smallest margin 337409/2000000000 (both rows)',
   all(F(out_rows[n]['min_margin']) == F(337409, 2000000000) for n in ('MP6a', 'MP6b')))
ok('MP7 stated smallest margin 295527/1000000000 (both rows)',
   all(F(out_rows[n]['min_margin']) == F(295527, 1000000000) for n in ('MP7a', 'MP7b')))
ok('MP6a first probe exceeds S (old q0<S criterion fails; two-wall lemma load-bearing)',
   F(out_rows['MP6a']['q0_minus_S']) > 0)

# Data comparison with the producer certificate (not evidence, just consistency).
cert = json.loads(CERT.read_text())
for r in cert['certificates']:
    c = rows_tex[r['name']]
    ok(f"{r['name']}: TeX table equals certificate.json constants",
       all(F(r[k2]) == c[k1] for k1, k2 in (('a', 'a'), ('b', 'b'), ('S', 'S'), ('E', 'E'),
                                             ('LR', 'ell_R_lower'), ('LJ', 'ell_J_lower'))))


# ---------------- negative controls with OWN constants ----------------
def own_constants(delta, unit, beta):
    """Outward-rounded constants at 1e-9 from own kernel (derivation A)."""
    wd = width_encl(delta, unit)[0]
    wb = width_encl(beta, 'deg')[0]
    fl = lambda x: F((x * 10 ** 9).numerator // (x * 10 ** 9).denominator, 10 ** 9)
    ce = lambda x: -fl(-x)
    return {'a': fl(1 / wd[1]), 'b': fl(1 / wb[1]), 'S': fl(ell(H, wd[1])),
            'E': ce(max(F(0), e(H, wd[0]), e(H, wd[1]))),
            'LR': fl(ell(R, wb[1])), 'LJ': fl(ell(J, wb[1]))}


controls = {}
for cname, (delta, unit, beta, mode) in {
        'N6': ('1/64', 'rad', '818/100', 6), 'N7': ('1/64', 'rad', '783/100', 7),
        'NA': ('49/10', 'deg', '817/100', 6)}.items():
    c = own_constants(delta, unit, beta)
    res, margins, G, M = hypotheses(cname, delta, unit, beta, mode, c)
    failed = [k for k, v in res['A'].items() if not v]
    controls[cname] = failed
    ok(f'control {cname} rejected by own constants (fails: {failed})', len(failed) > 0)
# The producer's own-row constants must be reproducible by own rounding too:
for name, (delta, unit, beta, mode) in PARAM.items():
    c = own_constants(delta, unit, beta)
    ok(f'{name}: own outward rounding reproduces the TeX constants exactly',
       all(c[k] == rows_tex[name][k] for k in c))

npass = sum(v for _, v in checks)
fails = [n for n, v in checks if not v]
summary = {'status': 'ALL_PASS' if not fails else 'FAIL', 'checks': len(checks), 'passed': npass,
           'failed': fails, 'rows': out_rows, 'controls_failed_conditions': controls,
           'pi_enclosure_width': str(PI[1] - PI[0])[:40],
           'kernel': 'Euler arctan(1/2)+arctan(1/3); Leibniz bracketing; widths via sin+cos and sqrt(1+sin2t)',
           'scope': 'Exact verification of every displayed numeric hypothesis of thm:main for the four rows; not an analytic audit by itself.'}
(HERE / 'own_kernel_check.json').write_text(json.dumps(summary, indent=1) + '\n')
for n, r in out_rows.items():
    print(n, 'min margin', r['min_margin'], 'at', r['argmin'], 'q0-S', r['q0_minus_S'])
print('controls:', controls)
print(f"OWN_KERNEL {summary['status']} ({npass}/{len(checks)} checks; 4 rows certified, 3 controls rejected)"
      if not fails else f'OWN_KERNEL FAIL {fails}')
