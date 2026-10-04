"""cons-check-cons-pt: independent exact checker (non-author), version own_exact_check_v1.

Written by the checker; imports NOTHING from the producer directory.  Python 3.12 stdlib only.

usage:
  python own_exact_check_v1.py selftest
  python own_exact_check_v1.py exact  OUT.jsonl FILE_exact.json [...]   # exact candidates
  python own_exact_check_v1.py numeric OUT.jsonl FILE.jsonl [...]       # numeric originals (FROZEN/NEAR_U)

Exact candidate check (fractions.Fraction only, no tolerance):
  * input: {"L": "p/q", "squares": [{"x","y","cos","sin"} x 17]}; integers or "p/q" strings only
    (decimal/float strings rejected); cos^2 + sin^2 == 1 exactly for every square.
  * square i = closed set c_i + a_i*[-1,1] + b_i*[-1,1] with a_i = (cos,sin)/2, b_i = (-sin,cos)/2.
  * containment: the 68 vertices c_i +- a_i +- b_i are computed explicitly and each coordinate is
    compared with 0 and L (closed walls: contact allowed).
  * interiors pairwise disjoint: for every pair (136 pairs, no distance pre-filter) and each of the
    four unit edge normals n in {n(a_i), n(b_i), n(a_j), n(b_j)} the projection intervals are
    [c.n - r, c.n + r] with support radius r = |a.n| + |b.n| (support-function form, NOT vertex
    enumeration); gap_n = |(c_j - c_i).n| - r_i(n) - r_j(n).  Interiors disjoint  <=>  max_n gap_n >= 0
    (separating-axis theorem for two convex polygons: a weakly separating line can be taken parallel
    to an edge; weak separation <=> disjoint interiors for bodies with nonempty interior).
  * comparison with U: own root isolation by the Vincent/Descartes transform
        q(t) = (1+t)^18 p((a + b t)/(1+t)),  (a,b) = isolating interval of reference_U.json,
    exactly one sign variation in q => exactly one (simple) root of p in (a,b); then L is compared
    via the sign of p(L) against p(a) (no bisection bracket, no Sturm sequence).
Numeric-original check (floats are DATA; evaluation in decimal.Decimal with 60 digits, own Taylor trig):
  * exact decimal value of the recorded side string vs algebraic U (exact rational comparison);
  * high-precision residuals of the recorded configuration (theta taken as its decimal string);
    residual convention identical to the producer's statement (wall slack via h=(|cos|+|sin|)/2,
    pair = max over the four edge normals of the gap), used only to cross-check the stored floats.
"""
import hashlib
import json
import re
import sys
from decimal import Decimal as D, getcontext
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
NL = chr(10)
RAT = re.compile(r'-?\d+(?:/[1-9]\d*)?')


def rat(v):
    if type(v) is int:
        return F(v)
    if not isinstance(v, str) or not RAT.fullmatch(v):
        raise ValueError('non-rational input %r' % (v,))
    return F(v)


# ------------------------------------------------------------------ U (own isolation, no Sturm)
def _pmul(p, q):
    r = [F(0)] * (len(p) + len(q) - 1)
    for i, x in enumerate(p):
        if x:
            for j, y in enumerate(q):
                r[i + j] += x * y
    return r


def _ppow(p, k):
    r = [F(1)]
    for _ in range(k):
        r = _pmul(r, p)
    return r


def _peval(asc, x):
    r = F(0)
    for c in reversed(asc):
        r = r * x + c
    return r


def _load_U():
    ref = json.loads((HERE / 'inputs' / 'reference_U.json').read_text(encoding='utf-8'))
    asc = [rat(c) if isinstance(c, str) else F(c) for c in reversed(ref['coefficients_descending'])]
    a, b = (rat(x) for x in ref['isolating_interval'])
    n = len(asc) - 1
    q = [F(0)] * (n + 1)
    for k, c in enumerate(asc):
        if c:
            term = _pmul(_ppow([a, b], k), _ppow([F(1), F(1)], n - k))
            for i, t in enumerate(term):
                q[i] += c * t
    nz = [x for x in q if x != 0]
    var = sum(1 for u, v in zip(nz, nz[1:]) if (u > 0) != (v > 0))
    pa, pb = _peval(asc, a), _peval(asc, b)
    if not (a < b and pa != 0 and pb != 0 and var == 1 and (pa > 0) != (pb > 0)):
        raise SystemExit('own U isolation failed: variations=%d' % var)
    return asc, a, b, pa, var


U_ASC, U_A, U_B, U_PA, U_VAR = _load_U()


def cmp_U(L):
    """exact comparison of rational L with the unique root U of p in (U_A, U_B)."""
    if L <= U_A:
        return 'less'
    if L >= U_B:
        return 'greater'
    v = _peval(U_ASC, L)
    if v == 0:
        return 'equal'
    return 'less' if (v > 0) == (U_PA > 0) else 'greater'


def U_decimal(digits=45):
    lo, hi = U_A, U_B
    plo = U_PA
    while hi - lo > F(1, 10 ** (digits + 2)):
        m = (lo + hi) / 2
        pm = _peval(U_ASC, m)
        if pm == 0:
            lo = hi = m
            break
        if (pm > 0) == (plo > 0):
            lo, plo = m, pm
        else:
            hi = m
    return lo, hi


# ------------------------------------------------------------------ exact geometry
def check_exact(data):
    L = rat(data['L'])
    sq = data['squares']
    if L <= 0 or not isinstance(sq, list) or len(sq) != 17:
        raise ValueError('need L>0 and 17 squares')
    C, A, B = [], [], []
    for row in sq:
        x, y, c, s = (rat(row[k]) for k in ('x', 'y', 'cos', 'sin'))
        if c * c + s * s != 1:
            raise ValueError('cos^2+sin^2 != 1')
        C.append((x, y))
        A.append((c / 2, s / 2))
        B.append((-s / 2, c / 2))
    wall_min, wall_arg = None, None
    for i in range(17):
        (x, y), (ax, ay), (bx, by) = C[i], A[i], B[i]
        for sa in (1, -1):
            for sb in (1, -1):
                vx = x + sa * ax + sb * bx
                vy = y + sa * ay + sb * by
                for m in (vx, vy, L - vx, L - vy):
                    if wall_min is None or m < wall_min:
                        wall_min, wall_arg = m, i
    pair_min, pair_arg = None, None
    for i in range(17):
        for j in range(i + 1, 17):
            dx, dy = C[j][0] - C[i][0], C[j][1] - C[i][1]
            best = None
            for (hx, hy) in (A[i], B[i], A[j], B[j]):
                nx, ny = 2 * hx, 2 * hy  # unit edge normal (|n| = 1 exactly)
                ri = abs(A[i][0] * nx + A[i][1] * ny) + abs(B[i][0] * nx + B[i][1] * ny)
                rj = abs(A[j][0] * nx + A[j][1] * ny) + abs(B[j][0] * nx + B[j][1] * ny)
                g = abs(dx * nx + dy * ny) - ri - rj
                if best is None or g > best:
                    best = g
            if pair_min is None or best < pair_min:
                pair_min, pair_arg = best, [i, j]
    feasible = wall_min >= 0 and pair_min >= 0
    return {'L': str(L), 'L_float': float(L), 'feasible': feasible,
            'min_wall': str(wall_min), 'min_wall_float': float(wall_min), 'wall_square': wall_arg,
            'min_pair': str(pair_min), 'min_pair_float': float(pair_min), 'worst_pair': pair_arg,
            'cmp_U': cmp_U(L)}


# ------------------------------------------------------------------ high-precision numeric evaluation
getcontext().prec = 60


def _pi():
    getcontext().prec += 10
    def atan_inv(n):
        x = D(1) / n
        x2 = x * x
        s, t, k = D(0), x, 1
        while True:
            term = t / k
            if abs(term) < D(10) ** (-(getcontext().prec + 2)):
                break
            s += term if (k // 2) % 2 == 0 else -term
            t *= x2
            k += 2
        return s
    p = 4 * (4 * atan_inv(5) - atan_inv(239))
    getcontext().prec -= 10
    return +p


PI = _pi()


def _cos_sin(t):
    # reduce to [-pi, pi]
    k = (t / (2 * PI)).to_integral_value()
    t = t - k * 2 * PI
    c, s = D(0), D(0)
    term = D(1)
    n = 0
    eps = D(10) ** (-(getcontext().prec + 2))
    while True:
        if n % 4 == 0:
            c += term
        elif n % 4 == 1:
            s += term
        elif n % 4 == 2:
            c -= term
        else:
            s -= term
        n += 1
        term = term * t / n
        if abs(term) < eps and n > 4:
            break
    return c, s


def numeric_residuals(L, squares):
    L = D(L)
    P = []
    for q in squares:
        x, y = D(q['x']), D(q['y'])
        c, s = _cos_sin(D(q['theta']))
        P.append((x, y, c, s))
    wmin = None
    for (x, y, c, s) in P:
        h = (abs(c) + abs(s)) / 2
        for m in (x - h, L - x - h, y - h, L - y - h):
            wmin = m if wmin is None or m < wmin else wmin
    pmin, parg = None, None
    for i in range(17):
        for j in range(i + 1, 17):
            xi, yi, ci, si = P[i]
            xj, yj, cj, sj = P[j]
            best = None
            for (nx, ny) in ((ci, si), (-si, ci), (cj, sj), (-sj, cj)):
                ri = (abs(ci * nx + si * ny) + abs(-si * nx + ci * ny)) / 2
                rj = (abs(cj * nx + sj * ny) + abs(-sj * nx + cj * ny)) / 2
                g = abs((xj - xi) * nx + (yj - yi) * ny) - ri - rj
                best = g if best is None or g > best else best
            if pmin is None or best < pmin:
                pmin, parg = best, [i, j]
    return wmin, pmin, parg


def exact_decimal(s):
    return F(D(s)) if isinstance(s, str) else F(s)


# ------------------------------------------------------------------ drivers
def run_exact(out, files):
    with open(out, 'a', encoding='utf-8', newline=NL) as fo:
        for f in files:
            raw = Path(f).read_bytes()
            rec = {'file': f.replace('\\', '/'), 'sha256': hashlib.sha256(raw).hexdigest()}
            try:
                rec.update(check_exact(json.loads(raw)))
            except (ValueError, KeyError, TypeError) as e:
                rec['error'] = str(e)
            fo.write(json.dumps(rec) + NL)
            fo.flush()


def run_numeric(out, files):
    with open(out, 'a', encoding='utf-8', newline=NL) as fo:
        for f in files:
            with open(f, encoding='utf-8') as fi:
                for ln, line in enumerate(fi, 1):
                    if not line.strip():
                        continue
                    r = json.loads(line)
                    Ls = r.get('L_str', r['L'])
                    Lx = exact_decimal(Ls if isinstance(Ls, str) else repr(Ls))
                    w, p, parg = numeric_residuals(str(Ls), r['squares'])
                    fo.write(json.dumps({
                        'file': f.replace('\\', '/'), 'line': ln, 'class': r.get('class'), 'kind': r.get('kind'),
                        'L_str': Ls, 'L_decimal_cmp_U': cmp_U(Lx),
                        'hp_min_wall': float(w), 'hp_min_pair': float(p), 'hp_worst_pair': parg,
                        'rec_min_wall': r.get('min_wall_residual'), 'rec_min_pair': r.get('min_pair_residual'),
                        'rec_worst_pair': r.get('worst_pair'),
                        'd_wall': (float(w) - r['min_wall_residual']) if r.get('min_wall_residual') is not None else None,
                        'd_pair': (float(p) - r['min_pair_residual']) if r.get('min_pair_residual') is not None else None,
                        'provenance': r.get('provenance')}) + NL)
                    fo.flush()


def selftest():
    lo, hi = U_decimal(45)
    print('U bracket (width<1e-47):', float(lo), str(D(lo.numerator) / D(lo.denominator))[:48])
    print('Descartes variations of transformed poly:', U_VAR)
    assert cmp_U(F(9351, 2000)) == 'less' and cmp_U(F(11689, 2500)) == 'greater'
    assert cmp_U(lo) == 'less' and cmp_U(hi) == 'greater'
    # control packing at V (master file): must be feasible and greater
    ctl = json.loads((HERE / 'inputs' / 'control_packing_at_V.json').read_text(encoding='utf-8'))
    r = check_exact(ctl)
    print('control_packing_at_V:', r['feasible'], r['cmp_U'], r['min_wall_float'], r['min_pair_float'])
    assert r['feasible'] and r['cmp_U'] == 'greater'
    # perturbed control: shrink L by 1/10^5 (> control wall margin 7.48e-6) -> must fail containment
    bad = dict(ctl)
    bad['L'] = str(rat(ctl['L']) - F(1, 10 ** 5))
    r2 = check_exact(bad)
    print('control with L - 1e-5:', r2['feasible'], r2['min_wall_float'])
    assert not r2['feasible']
    # overlap control: move square 1 onto square 0
    bad = json.loads(json.dumps(ctl))
    bad['squares'][1]['x'], bad['squares'][1]['y'] = bad['squares'][0]['x'], bad['squares'][0]['y']
    r3 = check_exact(bad)
    print('control with coincident squares:', r3['feasible'], r3['min_pair_float'])
    assert not r3['feasible'] and r3['min_pair_float'] < 0
    print('pi check', str(PI)[:40])
    c, s = _cos_sin(D('0.5'))
    print('cos(0.5) ~', str(c)[:30], 'sin(0.5) ~', str(s)[:30])
    print('SELFTEST PASS')


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'selftest':
        selftest()
    elif mode == 'exact':
        run_exact(sys.argv[2], sys.argv[3:])
    elif mode == 'numeric':
        run_numeric(sys.argv[2], sys.argv[3:])
    else:
        raise SystemExit('unknown mode')
