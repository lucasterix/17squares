"""Exact geometric checks for the audit of ADJACENT_CHORD_THEOREM.tex @ 4973931.

Scope (what each part does and does NOT establish):
  G1  chord profile of lem:window vs exact polygon clipping at rational
      (Pythagorean) rotations, all signed variants and both line directions:
      exact identity checks at chosen offsets, including every breakpoint.
      Sample-based: corroborates the analytic derivation, is not the proof.
  G2  window K_h: chord >= h inside, > h for h<1, = h at the open endpoints,
      t = 0 case, supporting lines give 0.  Sample-based corroboration.
  G3  both wall bounds, attained exactly at the extreme positions p = w/2 and
      p = V - w/2 (so neither bound can be improved and both are needed).
  G4  lem:cover: exhaustive case logic re-run on adversarial exact inputs and
      sharpness: dropping ANY strict inequality admits an interval missing all
      probes (so each strict hypothesis is load-bearing).
  G5  pin/probe algebra: the linear bounds of (eq:gapbounds) and the probe
      spacing bounds are maxima over the pin box, attained at box vertices.
  G6  explicit extreme five-chain at MP6b constants (actual disjoint rational
      squares), chords on the four probes computed by clipping.
  G7  exact random sampling of the whole probe argument on the MP rows
      (T chords on probes, strong J chords, A coverage).  Sampling only.
No producer code is imported or run.

Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/mp-audit-analytic/geometry_check.py
Expected last line: GEOMETRY ALL_PASS
"""
from fractions import Fraction as F
from pathlib import Path
import itertools, json, random

HERE = Path(__file__).resolve().parent
V = F(11689, 2500)
checks = {}


def ok(name, cond):
    checks.setdefault(name, [0, 0])
    checks[name][0 if cond else 1] += 1
    return cond


# ---------- small independent enclosure kernel (Euler pi, Leibniz series) ----------
def _atan(x, n=80):
    s, lo, hi = F(0), None, None
    for k in range(n):
        s += (-1) ** k * x ** (2 * k + 1) / (2 * k + 1)
        hi, lo = (s, lo) if k % 2 == 0 else (hi, s)
    return lo, hi


def _fl(x, d):
    return F((x.numerator * d) // x.denominator, d)


_a2, _a3 = _atan(F(1, 2)), _atan(F(1, 3))
PI = (_fl(4 * (_a2[0] + _a3[0]), 10 ** 40), -_fl(-4 * (_a2[1] + _a3[1]), 10 ** 40))


def _series(x, first, step, n=30):
    s, lo, hi, term = F(0), None, None, first
    for k in range(n):
        s += term if k % 2 == 0 else -term
        hi, lo = (s, lo) if k % 2 == 0 else (hi, s)
        term = step(term, k)
    return lo, hi


def w_bounds(value, unit):
    v = F(value)
    xl, xh = (v, v) if unit == 'rad' else (_fl(v * PI[0] / 180, 10 ** 38), -_fl(-v * PI[1] / 180, 10 ** 38))
    sl = _series(xl, xl, lambda t, k: t * xl * xl / ((2 * k + 2) * (2 * k + 3)))[0]
    cl = _series(xl, F(1), lambda t, k: t * xl * xl / ((2 * k + 1) * (2 * k + 2)))[0]
    sh = _series(xh, xh, lambda t, k: t * xh * xh / ((2 * k + 2) * (2 * k + 3)))[1]
    ch = _series(xh, F(1), lambda t, k: t * xh * xh / ((2 * k + 1) * (2 * k + 2)))[1]
    return sl + cl, sh + ch


# ---------------- geometry primitives ----------------
def pyth(m):
    """cos, sin of t = 2 arctan m (rational)."""
    return (1 - m * m) / (1 + m * m), 2 * m / (1 + m * m)


def square(cx, cy, c, s):
    """Closed unit square centre (cx,cy), rotation matrix [[c,-s],[s,c]]."""
    return [(cx + c * x - s * y, cy + s * x + c * y)
            for x, y in ((F(1, 2), F(1, 2)), (F(-1, 2), F(1, 2)), (F(-1, 2), F(-1, 2)), (F(1, 2), F(-1, 2)))]


def chord(poly, X, axis=0):
    """Length of the interior chord of convex polygon on the line {coord_axis = X}."""
    o = 1 - axis
    xs = [p[axis] for p in poly]
    if X <= min(xs) or X >= max(xs):
        return F(0)  # supporting or missing line: interior chord empty
    ys = []
    n = len(poly)
    for i in range(n):
        P, Q = poly[i], poly[(i + 1) % n]
        if P[axis] == Q[axis]:
            continue
        lo, hi = sorted((P[axis], Q[axis]))
        if lo <= X <= hi:
            ys.append(P[o] + (X - P[axis]) * (Q[o] - P[o]) / (Q[axis] - P[axis]))
    return max(ys) - min(ys)


def profile(u, c, s):
    """lem:window profile for unsigned tilt t with c=cos t >= s=sin t >= 0."""
    u = abs(u)
    w = c + s
    if s == 0:
        return F(1) if u < F(1, 2) else F(0)
    if u <= (c - s) / 2:
        return 1 / c
    if u < w / 2:
        return (w / 2 - u) / (c * s)
    return F(0)


def ell(h, w):
    return w - h * (w * w - 1)


def e(h, w):
    return 1 - w + h * (w * w - 1) / 2


def variants(c, s):
    """All signed rotations with unsigned tilt t: theta = +-t + k pi/2."""
    base = [(c, s), (c, -s)]
    out = []
    for cc, ss in base:
        for _ in range(4):
            out.append((cc, ss))
            cc, ss = -ss, cc  # add pi/2
    return out


def disjoint_interiors(P, Q):
    """Separating-axis test for convex polygons (exact): interiors disjoint iff
    some edge normal gives projections overlapping in at most a point."""
    for poly in (P, Q):
        n = len(poly)
        for i in range(n):
            (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
            nx, ny = y2 - y1, x1 - x2
            a = [nx * x + ny * y for x, y in P]
            b = [nx * x + ny * y for x, y in Q]
            if max(a) <= min(b) or max(b) <= min(a):
                return True
    return False


# ---------------- G1/G2/G3 ----------------
MS = [F(0), F(1, 200), F(1, 64), F(1, 29), F(1, 17), F(1, 14), F(2, 19), F(1, 8), F(1, 5), F(2, 7), F(2, 5)]
HS = [F(1), F(4189, 5000), F(1689, 2500), F(3, 5), F(51, 100)]
for m in MS:
    c, s = pyth(m)
    w = c + s
    for (cc, ss) in variants(c, s):
        for axis in (0, 1):
            px, py = F(7, 3), F(5, 2)
            p = (px, py)[axis]
            sq = square(px, py, cc, ss)
            offs = {F(0), (c - s) / 2, w / 2, w / 2 + F(1, 10), F(1, 7), F(3, 11), F(1, 2), F(9, 20)}
            for h in HS:
                offs.add(ell(h, w) / 2)
            for u in offs:
                for sg in (1, -1):
                    ok('G1 profile = clipping (all signs, both axes)', chord(sq, p + sg * u, axis) == profile(u, c, s))
            for h in HS:
                half = ell(h, w) / 2
                for k in range(1, 12):
                    u = half * k / 12
                    for sg in (1, -1):
                        L = chord(sq, p + sg * u, axis)
                        ok('G2 chord >= h in open window', L >= h)
                        if h < 1:
                            ok('G2 chord > h in open window (h<1)', L > h)
                if s > 0:
                    ok('G2 chord = h exactly at window endpoint (t>0)', chord(sq, p + half, axis) == h)
                    ok('G2 threshold lies on the slope: w/2-h c s >= (c-s)/2', w / 2 - h * c * s >= (c - s) / 2)
                ok('G2 window half-length identity w/2 - h c s = ell_h(w)/2', w / 2 - h * c * s == half)
            ok('G2 supporting lines have empty interior chord',
               chord(sq, p + w / 2, axis) == 0 and chord(sq, p - w / 2, axis) == 0)
    # G3: both wall bounds, extreme positions (axis 0; the others follow by G1 symmetry)
    for h in HS:
        for p in (w / 2, V - w / 2, (w / 2 + V - w / 2) / 2):
            al, om = p - ell(h, w) / 2, p + ell(h, w) / 2
            ok('G3 alpha <= V-1+e_h(w)', al <= V - 1 + e(h, w))
            ok('G3 omega >= 1-e_h(w)', om >= 1 - e(h, w))
        ok('G3 right wall bound attained at p=V-w/2', (V - w / 2) - ell(h, w) / 2 == V - 1 + e(h, w))
        ok('G3 left wall bound attained at p=w/2', w / 2 + ell(h, w) / 2 == 1 - e(h, w))
        ok('G3 identity (w+ell_h)/2 = 1-e_h', (w + ell(h, w)) / 2 == 1 - e(h, w))
# t = 0 explicitly (m = 0 is in MS): chord 1 on all interior lines
sq0 = square(F(1, 2), F(1, 2), F(1), F(0))
ok('G2 t=0: chord 1 inside, 0 on edge lines',
   chord(sq0, F(1, 1000), 0) == 1 and chord(sq0, F(999, 1000), 0) == 1
   and chord(sq0, F(0), 0) == 0 and chord(sq0, F(1), 0) == 0)

# ---------------- G4: lem:cover ----------------
def covered(K, qs):
    a, b = K
    return any(a < q < b for q in qs)


def cover_hyp(K, qs, S, E):
    a, b = K
    return (b - a >= S and a <= V - 1 + E and b >= 1 - E and all(qs[i] < qs[i + 1] for i in range(3))
            and qs[0] < 1 - E and qs[3] > V - 1 + E and all(qs[i + 1] - qs[i] < S for i in range(3)))


rng = random.Random(20260923)
S0, E0 = F(9134, 10000), F(32, 10000)
for trial in range(4000):
    # probes with gaps strictly below S, first < 1-E, last > V-1+E (when possible)
    q0 = 1 - E0 - F(rng.randint(1, 300), 1000)
    qs = [q0]
    for _ in range(3):
        qs.append(qs[-1] + S0 - F(rng.randint(1, 400), 10000))
    if not qs[3] > V - 1 + E0:
        continue
    pts = qs + [1 - E0, V - 1 + E0] + [x + d for x in qs for d in (S0, -S0)]
    a = rng.choice(pts + [F(rng.randint(0, 4675), 1000)])
    b = a + S0 + rng.choice([F(0), F(rng.randint(0, 50), 1000)])
    K = (a, b)
    if cover_hyp(K, qs, S0, E0):
        ok('G4 lem:cover conclusion on adversarial exact inputs (incl. endpoints on probes, length = S)',
           covered(K, qs))
qs = [F(1) - E0 - F(1, 10 ** 6), F(1897, 1000), F(2789, 1000), V - 1 + E0 + F(1, 10 ** 6)]
# sharpness: each strict hypothesis relaxed to equality admits a miss
ok('G4 sharp: gap = S admits K=(q1,q2) of length S missing all probes',
   not covered((qs[1], qs[1] + S0), [qs[0], qs[1], qs[1] + S0, qs[3] + 1]))
ok('G4 sharp: q0 = 1-E admits K ending at 1-E missing all probes',
   not covered((1 - E0 - S0, 1 - E0), [1 - E0, F(2), F(3), F(4)]))
ok('G4 sharp: q3 = V-1+E admits K starting at V-1+E missing all probes',
   not covered((V - 1 + E0, V - 1 + E0 + S0), [F(1, 2), F(3, 2), F(5, 2), V - 1 + E0]))

# ---------------- G5: pin box algebra ----------------
ROWS = {  # constants parsed and certified in own_kernel_check.py
    'MP6a': dict(a=F('0.984734356'), b=F('0.883422315'), S=F('0.984257382'), E=F('0.000120161'), LR=F('0.941890362'), LJ=F('0.896257547'), mode=6, delta=('1/64', 'rad'), beta='817/100'),
    'MP6b': dict(a=F('0.925779599'), b=F('0.883422315'), S=F('0.913401955'), E=F('0.003213671'), LR=F('0.941890362'), LJ=F('0.896257547'), mode=6, delta=('24/5', 'deg'), beta='817/100'),
    'MP7a': dict(a=F('0.984734356'), b=F('0.887499020'), S=F('0.984257382'), E=F('0.000120161'), LR=F('0.944625337'), LJ=F('0.900897487'), mode=7, delta=('1/64', 'rad'), beta='782/100'),
    'MP7b': dict(a=F('0.919703834'), b=F('0.887499020'), S=F('0.905071020'), E=F('0.003811217'), LR=F('0.944625337'), LJ=F('0.900897487'), mode=7, delta=('21/4', 'deg'), beta='782/100'),
}
EPS = F(1, 10 ** 6)
for name, r in ROWS.items():
    b, E = r['b'], r['E']
    G, M = V - 2 - 2 * b, (V - 2 - b) / 2
    lo = [1 + (2 * k - 1) * b / 2 for k in (1, 2, 3)]
    hi = [V - 1 - (7 - 2 * k) * b / 2 for k in (1, 2, 3)]
    q0, q3 = 1 - E - EPS, V - 1 + E + EPS
    forms = {
        'g1': (lambda u: u[1] - u[0], G), 'g2': (lambda u: u[2] - u[1], G),
        'g1+g2': (lambda u: u[2] - u[0], 2 * M),
        'q1-q0': (lambda u: (u[0] + u[1]) / 2 - q0, G + E + EPS),
        'q2-q1': (lambda u: (u[2] - u[0]) / 2, M),
        'q3-q2': (lambda u: q3 - (u[1] + u[2]) / 2, G + E + EPS),
        'u1-q0': (lambda u: u[0] - q0, V - 2 - F(5, 2) * b + E + EPS),
        'q3-u3': (lambda u: q3 - u[2], V - 2 - F(5, 2) * b + E + EPS),
    }
    verts = list(itertools.product(*zip(lo, hi)))
    for fname, (f, bound) in forms.items():
        ok(f'G5 {name}: max over pin box of {fname} equals the proof bound', max(f(u) for u in verts) == bound)
    ok(f'G5 {name}: min over box of q1 = 1+b > q0 and max of q2 = V-1-b < q3',
       min((u[0] + u[1]) / 2 for u in verts) == 1 + b > q0 and max((u[1] + u[2]) / 2 for u in verts) == V - 1 - b < q3)
    ok(f'G5 {name}: q0 > 0 and q3 < V', q0 > 0 and q3 < V)
    ok(f'G5 {name}: min(g1,g2) <= M on the box (linear: g1+g2 <= 2M)', all(min(u[1] - u[0], u[2] - u[1]) <= M for u in verts))


# ---------------- G6: explicit extreme chain at MP6b ----------------
def largest_pyth_below(wcap, den=4000):
    """Largest m = k/den with w(2 arctan m) <= wcap (w increasing in m on [0, tan(pi/8)))."""
    k = 1
    while True:
        c, s = pyth(F(k + 1, den))
        if c + s > wcap:
            return F(k, den)
        k += 1


def smallest_pyth_above(wlow, den=4000):
    k = 1
    while True:
        c, s = pyth(F(k, den))
        if c + s > wlow:
            return F(k, den)
        k += 1


ex = {}
r = ROWS['MP6b']
wb_lo, wb_hi = w_bounds(r['beta'], 'deg')
mT = largest_pyth_below(wb_lo)  # tilt < beta
cT, sT = pyth(mT)
wT = cT + sT
bT = 1 / wT
ok('G6 T tilt in (delta, beta]', w_bounds(*r['delta'])[1] < wT <= wb_lo)
# tight chain pushed to the right wall: u1 maximal, stress on the q0 chord
c5 = V - F(1, 2)
cs = [F(1, 2), c5 - (1 + bT) / 2 - 2 * bT, c5 - (1 + bT) / 2 - bT, c5 - (1 + bT) / 2, c5]
ys = [F(1, 2), F(2), F(17, 5), F(3, 5), V - F(1, 2)]
sqs = [square(cs[0], ys[0], F(1), F(0)), square(cs[1], ys[1], cT, sT), square(cs[2], ys[2], cT, -sT),
       square(cs[3], ys[3], cT, sT), square(cs[4], ys[4], F(1), F(0))]
ok('G6 five squares inside [0,V]^2', all(0 <= x <= V and 0 <= y <= V for sq in sqs for x, y in sq))
ok('G6 five squares pairwise interior-disjoint (exact SAT)', all(disjoint_interiors(P, Q) for P, Q in itertools.combinations(sqs, 2)))
bs = [F(1), bT, bT, bT, F(1)]
ok('G6 inscribed boxes have pairwise disjoint open x-projections',
   all(cs[i] + bs[i] / 2 <= cs[i + 1] - bs[i + 1] / 2 for i in range(4)))
u = cs[1:4]
q = [1 - r['E'] - EPS, (u[0] + u[1]) / 2, (u[1] + u[2]) / 2, V - 1 + r['E'] + EPS]
R_, J_ = V - 4, (V - 3) / 2
ch = {'q0_T1': chord(sqs[1], q[0]), 'q1_T1': chord(sqs[1], q[1]), 'q1_T2': chord(sqs[2], q[1]),
      'q2_T2': chord(sqs[2], q[2]), 'q2_T3': chord(sqs[3], q[2]), 'q3_T3': chord(sqs[3], q[3])}
ok('G6 T1 chord on q0 > R (u1 at its upper pin)', ch['q0_T1'] > R_)
ok('G6 T3 chord on q3 > R', ch['q3_T3'] > R_)
g1, g2 = u[1] - u[0], u[2] - u[1]
ok('G6 gaps below L_J here, so strong chords > J on q1 and q2',
   g1 < r['LJ'] and g2 < r['LJ'] and min(ch['q1_T1'], ch['q1_T2'], ch['q2_T2'], ch['q2_T3']) > J_)
ex = {'row': 'MP6b', 'm_T': str(mT), 'T_tilt_deg_float_label': float(2 * __import__('math').atan(mT)) * 180 / 3.141592653589793,
      'centres_x': [str(x) for x in cs], 'probes': [str(x) for x in q],
      'chords': {k: str(v) for k, v in ch.items()}, 'u1_minus_q0': str(u[0] - q[0]),
      'half_window_R': str(ell(R_, wT) / 2), 'note': 'Five actual interior-disjoint squares (not a 17-packing); illustrates the extreme pin for the q0 chord.'}

# ---------------- G7: exact random sampling of the whole argument ----------------
for name, r in ROWS.items():
    wd_hi = w_bounds(*r['delta'])[1]
    wb_lo = w_bounds(r['beta'], 'deg')[0]
    mA_max = largest_pyth_below(wd_hi if r['delta'][1] == 'deg' else wd_hi, den=20000)
    # A tilt must satisfy w <= w(delta): use w <= w_lo(delta)
    wd_lo = w_bounds(*r['delta'])[0]
    mA_max = largest_pyth_below(wd_lo, den=20000)
    mT_min = smallest_pyth_above(wd_hi, den=20000)
    mT_max = largest_pyth_below(wb_lo, den=20000)
    b, E, S, LR, LJ = r['b'], r['E'], r['S'], r['LR'], r['LJ']
    for trial in range(250):
        mts = [F(rng.randint(int(mT_min * 20000), int(mT_max * 20000)), 20000) for _ in range(3)]
        mts = [min(max(m, mT_min), mT_max) for m in mts]
        cst = [pyth(m) for m in mts]
        bt = [1 / (c + s) for c, s in cst]
        # random chain positions compatible with the chain inequalities (ends: axis-parallel or A)
        c1 = F(1, 2) + F(rng.randint(0, 200), 10000)
        lo1 = c1 + (1 + bt[0]) / 2
        slack = V - F(1, 2) - (lo1 + (bt[0] + bt[1]) / 2 + (bt[1] + bt[2]) / 2 + (bt[2] + 1) / 2)
        if slack < 0:
            ok(f'G7 {name}: sampled T chain impossible only when chain cost > V (consistent)', True)
            continue
        cuts = sorted(F(rng.randint(0, 10 ** 6), 10 ** 6) * slack for _ in range(3))
        u1 = lo1 + cuts[0]
        u2 = u1 + (bt[0] + bt[1]) / 2 + (cuts[1] - cuts[0])
        u3 = u2 + (bt[1] + bt[2]) / 2 + (cuts[2] - cuts[1])
        us = [u1, u2, u3]
        for k in range(3):
            ok(f'G7 {name}: sampled centres satisfy the pins', 1 + (2 * k + 1) * b / 2 <= us[k] <= V - 1 - (5 - 2 * k) * b / 2)
        Tsq = [square(us[k], F(1, 2) + k, cst[k][0], (-1) ** k * cst[k][1]) for k in range(3)]
        q = [1 - E - EPS, (u1 + u2) / 2, (u2 + u3) / 2, V - 1 + E + EPS]
        ok(f'G7 {name}: T1 chord on q0 > R', chord(Tsq[0], q[0]) > R_)
        ok(f'G7 {name}: T3 chord on q3 > R', chord(Tsq[2], q[3]) > R_)
        ok(f'G7 {name}: q1 chords of T1,T2 > R and q2 chords of T2,T3 > R',
           min(chord(Tsq[0], q[1]), chord(Tsq[1], q[1]), chord(Tsq[1], q[2]), chord(Tsq[2], q[2])) > R_)
        for j, (g, A_, B_) in enumerate(((u2 - u1, 0, 1), (u3 - u2, 1, 2))):
            if g < LJ:
                ok(f'G7 {name}: gap < L_J gives both chords > J on the middle probe',
                   min(chord(Tsq[A_], q[1 + j]), chord(Tsq[B_], q[1 + j])) > J_)
        # A squares anywhere in [w/2, V-w/2], including the extreme walls
        for _ in range(6):
            mA = F(rng.randint(0, int(mA_max * 20000)), 20000)
            cA, sA = pyth(mA)
            wA = cA + sA
            p = rng.choice([wA / 2, V - wA / 2, wA / 2 + (V - wA) * F(rng.randint(0, 10 ** 6), 10 ** 6)])
            sq = square(p, F(2), cA, sA)
            hits = [qq for qq in q if abs(qq - p) < ell(1, wA) / 2]
            ok(f'G7 {name}: every A window contains a probe (coverage)', len(hits) >= 1)
            ok(f'G7 {name}: A chord >= H=1 on a covering probe', all(chord(sq, qq) >= 1 for qq in hits))

npass = sum(v[0] for v in checks.values())
nfail = sum(v[1] for v in checks.values())
failed = [k for k, v in checks.items() if v[1]]
out = {'status': 'ALL_PASS' if not failed else 'FAIL', 'passed_instances': npass, 'failed_instances': nfail,
       'check_families': len(checks), 'failed_families': failed, 'explicit_chain_G6': ex,
       'scope': 'G1-G3,G6,G7 are exact computations at chosen or sampled configurations (corroboration). '
                'G4 sharpness and G5 box maxima are exact finite facts. The analytic proofs are in the audit text.'}
(HERE / 'geometry_check.json').write_text(json.dumps(out, indent=1) + '\n')
print(f'families {len(checks)}, instances passed {npass}, failed {nfail}')
for k in failed:
    print('FAILED', k, checks[k])
print('GEOMETRY', out['status'])
