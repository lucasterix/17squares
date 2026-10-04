"""cons-infl: exact rational reconstruction + own exact check (Python stdlib, fractions only).  VERSION 2.
v2 adds --raw: the input is a GR runner record and the reconstruction starts from its "raw_container1" data
(container [0,1]^2, common side s, orientations as produced by the runner, possibly huge unreduced reals for runner
v1-v3).  Each orientation double T is reduced EXACTLY modulo pi/2 (the double's exact binary value, pi to 120
digits by Machin's formula in Decimal), so the reconstruction reproduces the runner's own geometry
(cos T, sin T with exact argument reduction) instead of the wrapped decimal angle of the 'config' export, which
for v1-v3 records was off by up to ulp(T).  Unit-scale data: centres (x/s, y/s), L = 1/s.  Everything after the
angle reduction is identical to v1.

Input : a numeric configuration JSON {"L": str, "squares": [{"x","y","theta"}, ...17]} (or a record with "config"
        / "config_unit_repaired" / "config" under a key given by --key).  The numeric original is never modified.
Output: OUT_exact.json  (master CANDIDATE_FORMAT: L, squares x, y, cos, sin as exact fraction strings),
        OUT_exact.meta.json (construction parameters, own exact check, comparison with U).
Construction (independent of the master verifier):
  t_i = rational approximation of tan(theta_i/2) (denominator <= DEN), c_i = (1-t^2)/(1+t^2), s_i = 2t/(1+t^2)
  (so c^2 + s^2 = 1 exactly); centres and L rational (denominator <= DEN).  Exact residuals:
  wall m = min over the 68 vertices of min(x, y, L-x, L-y); pair gap g_ij = max over the 4 edge normals of
  max(min B - max A, min A - max B).  Uniform dilation about the origin, centres -> k*centres, L -> k*L, with
  k >= max(1, 1/(1+g_min), (1/2)/(1/2+m_min)) * (1+MARGIN) rounded UP to a multiple of 10^-18 gives
  g' >= k g + (k-1) and m' >= k m + (k-1)/2 (every half-width on every axis is >= 1/2), hence strict margins;
  the dilated residuals are then recomputed exactly (the bound is not trusted).
  Comparison with U: own Sturm-sequence implementation on the archived degree-18 polynomial of
  inputs/reference_U.json (unique root in its isolating interval re-established here).
Usage: python tools/exact_export_v2.py NUMERIC.json OUTPREFIX [--key config] [--raw] [--den 10**15] [--margin 1e-13]
"""
import json, math, sys, hashlib, os
from fractions import Fraction as F
from decimal import Decimal, getcontext

getcontext().prec = 160


def _atan_inv(x):  # arctan(1/x) in Decimal
    x = Decimal(x); x2 = x * x; term = 1 / x; total = term; n = 1; sign = -1
    eps = Decimal(10) ** (-150)
    while True:
        term = term / x2; n += 2; t = term / n
        if t < eps:
            break
        total += sign * t; sign = -sign
    return total


PI = 16 * _atan_inv(5) - 4 * _atan_inv(239)
HALF_PI = PI / 2


def reduce_angle(T):
    """exact double T -> T mod pi/2 in [-pi/4, pi/4) as a float (Decimal reduction, 160 digits)"""
    fr = F(T)  # exact binary value of the double
    d = Decimal(fr.numerator) / Decimal(fr.denominator)
    k = (d / HALF_PI + Decimal('0.5')).to_integral_value(rounding='ROUND_FLOOR')
    r = d - k * HALF_PI
    return float(r)

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, '..', 'inputs', 'reference_U.json')


# ---------- own Sturm comparison with U ----------
def poly_rem(a, b):  # coefficient lists, index = degree
    a = a[:]
    while len(a) >= len(b) and any(a):
        if a[-1] == 0:
            a.pop(); continue
        q = a[-1] / b[-1]; sh = len(a) - len(b)
        for i, c in enumerate(b):
            a[i + sh] -= q * c
        a.pop()
    while a and a[-1] == 0:
        a.pop()
    return a


def peval(p, x):
    r = F(0)
    for c in reversed(p):
        r = r * x + c
    return r


def sturm_chain(p):
    ch = [p, [i * p[i] for i in range(1, len(p))]]
    while True:
        r = poly_rem(ch[-2], ch[-1])
        if not r:
            break
        ch.append([-c for c in r])
    return ch


def sign_changes(ch, x):
    s = [v for v in (peval(q, x) for q in ch) if v != 0]
    return sum(1 for a, b in zip(s, s[1:]) if (a > 0) != (b > 0))


_REFC = None


def ref():
    global _REFC
    if _REFC is None:
        d = json.load(open(REF, encoding='utf-8'))
        p = [F(int(c)) for c in reversed(d['coefficients_descending'])]
        lo, hi = (F(s) for s in d['isolating_interval'])
        ch = sturm_chain(p)
        assert peval(p, lo) != 0 and peval(p, hi) != 0
        assert sign_changes(ch, lo) - sign_changes(ch, hi) == 1, 'isolating interval must contain exactly one root'
        _REFC = (p, ch, lo, hi)
    return _REFC


def compare_U(L):
    p, ch, lo, hi = ref()
    if L <= lo:
        return 'less'
    if L >= hi:
        return 'greater'
    if peval(p, L) == 0:
        return 'equal'
    return 'greater' if sign_changes(ch, lo) - sign_changes(ch, L) == 1 else 'less'


# ---------- exact geometry ----------
def verts(q):
    x, y, c, s = q
    return [(x + (a * c - b * s) / 2, y + (a * s + b * c) / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def residuals(L, qs):
    V = [verts(q) for q in qs]
    wall = min(min(x, y, L - x, L - y) for P in V for x, y in P)
    pmin, worst = None, None
    for i in range(len(qs)):
        for j in range(i + 1, len(qs)):
            best = None
            for o in (i, j):
                c, s = qs[o][2], qs[o][3]
                for nx, ny in ((c, s), (-s, c)):
                    a = [nx * x + ny * y for x, y in V[i]]
                    b = [nx * x + ny * y for x, y in V[j]]
                    g = max(min(b) - max(a), min(a) - max(b))
                    if best is None or g > best:
                        best = g
            if pmin is None or best < pmin:
                pmin, worst = best, (i, j)
    return wall, pmin, worst


def fstr(x):
    return '%d/%d' % (x.numerator, x.denominator) if x.denominator != 1 else str(x.numerator)


def load_cfg(path, key):
    d = json.load(open(path, encoding='utf-8'))
    if key:
        for k in key.split('.'):
            d = d[k]
    elif 'squares' not in d:
        for k in ('config', 'config_unit_repaired'):
            if k in d:
                d = d[k]; break
    return d


def main():
    a = sys.argv[1:]
    src, outp = a[0], a[1]
    key = a[a.index('--key') + 1] if '--key' in a else None
    den = int(eval(a[a.index('--den') + 1])) if '--den' in a else 10 ** 15
    margin = F(a[a.index('--margin') + 1]) if '--margin' in a else F(1, 10 ** 13)
    raw = '--raw' in a
    if raw:
        rec = json.load(open(src, encoding='utf-8'))
        if key:
            for kk in key.split('.'):
                rec = rec[kk]
        rc = rec['raw_container1']
        side = F(float(rc['side']))
        cfg = {'L': str(float(1 / side)), 'squares': [{'x': q['x'], 'y': q['y'], 'theta': q['theta']} for q in rc['squares']]}
        L0 = (1 / side).limit_denominator(den)
    else:
        cfg = load_cfg(src, key)
        L0 = F(str(cfg['L'])).limit_denominator(den)
    qs = []
    for sq in cfg['squares']:
        if raw:
            th = reduce_angle(float(sq['theta']))
        else:
            th = float(sq['theta']); th = th - (math.pi / 2) * math.floor(th / (math.pi / 2) + 0.5)  # fold to [-pi/4, pi/4)
        t = F(math.tan(th / 2)).limit_denominator(den)
        c = (1 - t * t) / (1 + t * t); s = 2 * t / (1 + t * t)
        assert c * c + s * s == 1
        if raw:
            qs.append(((F(float(sq['x'])) / side).limit_denominator(den), (F(float(sq['y'])) / side).limit_denominator(den), c, s))
        else:
            qs.append((F(str(sq['x'])).limit_denominator(den), F(str(sq['y'])).limit_denominator(den), c, s))
    assert len(qs) == 17
    w0, g0, worst0 = residuals(L0, qs)
    kmin = max(F(1), 1 / (1 + min(g0, F(0))), F(1, 2) / (F(1, 2) + min(w0, F(0))))
    k = kmin * (1 + margin)
    S = 10 ** 18
    k = F(-((-k.numerator * S) // k.denominator), S)  # ceil to a multiple of 1e-18
    L = k * L0
    qd = [(k * x, k * y, c, s) for x, y, c, s in qs]
    w1, g1, worst1 = residuals(L, qd)
    geom = 'PASS' if (w1 >= 0 and g1 >= 0 and all(c * c + s * s == 1 for _, _, c, s in qd)) else 'FAIL'
    cmpU = compare_U(L)
    cand = {'L': fstr(L), 'squares': [{'x': fstr(x), 'y': fstr(y), 'cos': fstr(c), 'sin': fstr(s)} for x, y, c, s in qd]}
    raw = (json.dumps(cand, indent=1) + '\n').encode('utf-8')
    with open(outp + '_exact.json', 'wb') as f:
        f.write(raw)
    meta = {'tool': 'tools/exact_export_v2.py', 'mode': 'raw_container1 with exact angle reduction' if raw else 'config', 'tool_sha256': hashlib.sha256(open(__file__, 'rb').read()).hexdigest(),
            'numeric_source': src, 'numeric_source_sha256': hashlib.sha256(open(src, 'rb').read()).hexdigest(), 'key': key,
            'denominator_bound': str(den), 'margin': fstr(margin), 'L_numeric': str(cfg['L']), 'L0_rational': fstr(L0),
            'before_dilation': {'min_wall': float(w0), 'min_pair': float(g0), 'worst_pair': worst0},
            'dilation_k': fstr(k), 'dilation_k_float': float(k),
            'own_exact_check': {'geometry': geom, 'min_wall_margin_exact': fstr(w1), 'min_wall_float': float(w1), 'min_pair_gap_exact': fstr(g1), 'min_pair_float': float(g1), 'worst_pair': worst1},
            'L_exact': fstr(L), 'L_exact_float': float(L), 'comparison_to_U_own_sturm': cmpU,
            'exact_candidate_sha256': hashlib.sha256(raw).hexdigest(),
            'scope': 'exact rational geometry of the reconstructed candidate only; no lower-bound or optimality inference'}
    with open(outp + '_exact.meta.json', 'w', encoding='utf-8', newline='\n') as f:
        json.dump(meta, f, indent=1); f.write('\n')
    print(json.dumps({'geometry': geom, 'L': float(L), 'cmpU': cmpU, 'k-1': float(k - 1), 'w': float(w1), 'g': float(g1)}))


if __name__ == '__main__':
    main()
