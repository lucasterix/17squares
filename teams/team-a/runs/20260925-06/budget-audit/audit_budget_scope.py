#!/usr/bin/env python3
"""A-020 non-author exact audit of CORE-BUDGET-SCOPE (CHORD_BUDGET_SCOPE.tex @ 7250a76).

Own code; does NOT import or execute the author's check_budget_scope.py.
Standard library only; exact arithmetic (Fraction and exact Q(sqrt2)).
Reads the pinned witness via read-only `git show`.

Replay (from anywhere):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260925-06/budget-audit/audit_budget_scope.py
Writes audit_budget_scope.json next to this script.
"""
from fractions import Fraction as F
from pathlib import Path
import hashlib, json, subprocess

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
ROOT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).resolve().parent


def show(rev_path):
    return subprocess.run([GIT, '-C', str(ROOT), 'show', rev_path],
                          check=True, capture_output=True).stdout


PIN = '316506e10b31dcbe60b08aefd4e036d126faf73a2870809c8073c9acb6ef7e28'
raw_master = show('7250a76:research/master/chord-admission-20260925/inputs/COREBAR_WITNESS.json')
raw_orig = show('c62907d:research/master/coreline-ceiling-20260924/WITNESS_SIMPLE.json')
assert hashlib.sha256(raw_master).hexdigest() == PIN
assert raw_master == raw_orig, 'copy differs from ORIGINAL COREBAR witness'
raw_joint = show('7250a76:research/master/coreline-ceiling-20260924/WITNESS.json')
assert raw_joint != raw_master

W = json.loads(raw_master)
L0 = F(W['L']); s = F(W['sigma'])
V = F(11689, 2500)
assert L0 == F(2337, 500) and s == F(3937, 4000)
rows = [{k: F(v) for k, v in r.items()} for r in W['squares']]
NEAR = set(W['near_indices'])
assert len(rows) == 17 and len(NEAR) == 10


def cz(r):
    a, b = abs(r['cos']), abs(r['sin'])
    return max(a, b), min(a, b)


for i, r in enumerate(rows):
    assert r['cos'] ** 2 + r['sin'] ** 2 == 1
    if i in NEAR:
        assert r['sin'] == 0 and abs(r['cos']) == 1       # tilt exactly zero
    c, z = cz(r)
    h = (c + z) / 2                                       # projection half-width
    for ax in ('x', 'y'):
        assert h <= r[ax] <= L0 - h, ('containment', i, ax)
    if i in NEAR:
        for ax in ('x', 'y'):                             # core projection inside (0,L0)
            assert 0 < r[ax] - s / 2 and r[ax] + s / 2 < L0

# ---- analytic side facts, exact ------------------------------------------
# (a) tilt <= 1/64 rad => cos t - sin t >= 1 - 1/8192 - 1/64 = 8063/8192 > s,
#     so for |X-x| < s/2 <= (c-z)/2 the interior chord is 1/cos t >= 1.
assert F(8063, 8192) > s
# (b) generic phase window (d,s) nonempty, and X_4 = a+4s > V >= L.
d = V - 4 * s
assert d == F(3693, 5000) and 0 < d < s
# (c) q-s<1 etc for the author's envelope; and our own independent constant
q_author = F(707107, 500000)
q_own = F(99, 70)
for q in (q_author, q_own):
    assert q > 0 and q * q > 2 and q - s < 1
# (d) sqrt2 - s < 1, so g(u) = sqrt2-2u on [s/2,1/2)
assert (1 + s) ** 2 > 2


class Q2:
    """a + b*sqrt(2), a,b rational."""
    __slots__ = ('a', 'b')

    def __init__(self, a, b=F(0)):
        self.a, self.b = F(a), F(b)

    def __add__(s_, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return Q2(s_.a + o.a, s_.b + o.b)
    __radd__ = __add__

    def __sub__(s_, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return Q2(s_.a - o.a, s_.b - o.b)

    def scale(s_, t):
        return Q2(s_.a * t, s_.b * t)

    def sign(s_):
        a, b = s_.a, s_.b
        if b == 0:
            return (a > 0) - (a < 0)
        if a >= 0 and b > 0:
            return 1
        if a <= 0 and b < 0:
            return -1
        t = a * a - 2 * b * b
        sg = (t > 0) - (t < 0)
        return sg if a > 0 else -sg

    def __lt__(s_, o):
        return (s_ - o).sign() < 0

    def __eq__(s_, o):
        return (s_ - o).sign() == 0

    def f(s_):
        return float(s_.a) + float(s_.b) * 2 ** 0.5

    def __str__(s_):
        return f'{s_.a} + ({s_.b})*sqrt2'


SQ2 = Q2(0, 1)


def chord(r, ax, X):
    """Exact open-interior chord of a unit square on the line {ax = X}."""
    c, z = cz(r)
    u = abs(X - r[ax])
    if z == 0:
        return F(1) if u < F(1, 2) else F(0)
    return max(F(0), min(1 / c, ((c + z) / 2 - u) / (c * z)))


def b_exact(u):                         # b(u) of the tex, exact in Q(sqrt2)
    if u < s / 2:
        return Q2(1)
    if u < F(1, 2):
        return SQ2 - Q2(2 * u)          # = min(1, sqrt2-2u) since sqrt2 - s < 1
    return Q2(0)


def b_bar(u, q):                        # author's closed-endpoint envelope
    if u <= s / 2:
        return F(1)
    if u <= F(1, 2):
        return min(F(1), q - 2 * u)
    return F(0)


def hybrid(ax, X, mode, q=None):
    tot = Q2(0)
    for i, r in enumerate(rows):
        if i in NEAR:
            u = abs(X - r[ax])
            tot = tot + (b_exact(u) if mode == 'exact' else Q2(b_bar(u, q)))
        else:
            tot = tot + Q2(chord(r, ax, X))
    return tot


def events(ax):
    """Own derivation of all breakpoints of the hybrid LHS on [0,L0]."""
    E = {F(0), L0}
    for i, r in enumerate(rows):
        if i in NEAR:
            rad = [s / 2, F(1, 2)]
        else:
            c, z = cz(r)
            rad = [(c - z) / 2, (c + z) / 2, F(0)]
        for t in rad:
            for sg in (-1, 1):
                x = r[ax] + sg * t
                if 0 <= x <= L0:
                    E.add(x)
    return sorted(E)


def sup_on_axis(ax, mode, q=None):
    """Exact supremum over X in [0,L0]: event values plus one-sided limits,
    the latter by exact affine extrapolation from two interior points; a third
    interior point checks affinity (consistency, the proof is analytic)."""
    E = events(ax)
    best, arg = None, None
    for x in E:
        v = hybrid(ax, x, mode, q)
        if best is None or best < v:
            best, arg = v, ('at', x)
    for lo, hi in zip(E, E[1:]):
        h = hi - lo
        p1, p2, p3 = lo + h / 3, lo + 2 * h / 3, lo + h / 2
        f1, f2, f3 = (hybrid(ax, p, mode, q) for p in (p1, p2, p3))
        m = (f2 - f1).scale(1 / (p2 - p1))
        assert f3 == f1 + m.scale(p3 - p1), ('non-affine', ax, lo, hi)
        left = f1 - m.scale(p1 - lo)
        right = f2 + m.scale(hi - p2)
        for v, tag in ((left, ('limit_right_of', lo)), (right, ('limit_left_of', hi))):
            if best < v:
                best, arg = v, tag
    return best, arg, len(E)


out = {'witness_sha256': PIN, 'witness_is_original_COREBAR_WITNESS_SIMPLE_c62907d': True,
       'witness_differs_from_WITNESS.json(1e-9 LP witness)': True, 'axes': {}}
for ax in ('x', 'y'):
    se, ae, n = sup_on_axis(ax, 'exact')
    sa, aa, _ = sup_on_axis(ax, 'bar', q_author)
    so, ao, _ = sup_on_axis(ax, 'bar', q_own)
    margin = F(1, 50) if ax == 'x' else F(1, 100)
    assert se < Q2(L0 - margin) and sa < Q2(L0 - margin) and so < Q2(L0 - margin)
    # simultaneous owner-count + exceptional budget: max over lines of r(X)+S(X)
    # is dominated by the exact hybrid sup (b=1 on owners, b>=0 otherwise).
    tl = F(1) if ax == 'x' else F(1837, 500)
    parts = []
    for i, r in enumerate(rows):
        u = abs(tl - r[ax])
        parts.append({'i': i, 'near': i in NEAR, 'u': str(u), 'u_eq_half': u == F(1, 2),
                      'interior_chord': str(chord(r, ax, tl)),
                      'b_exact': str(b_exact(u)) if i in NEAR else None,
                      'core_meets_line': (u < s / 2) if i in NEAR else None})
    full = sum(chord(r, ax, tl) for r in rows)
    assert full > L0 + F(1, 125)
    assert not any(p['u_eq_half'] for p in parts)       # no tangent ambiguity
    hyb = hybrid(ax, tl, 'exact')
    lost = [p['i'] for p in parts if p['near'] and not p['core_meets_line']
            and F(p['interior_chord']) > 0]
    out['axes'][ax] = {
        'event_count_own': n,
        'sup_exact_hybrid': str(se), 'sup_exact_float': se.f(), 'sup_exact_where': [ae[0], str(ae[1])],
        'exact_slack_L0_minus_sup_float': (Q2(L0) - se).f(),
        'sup_author_envelope': str(sa.a), 'sup_author_where': [aa[0], str(aa[1])],
        'sup_own_q99_70_envelope': str(so.a),
        'full_chord_line': str(tl), 'full_chord_sum': str(full),
        'full_excess_over_L0': str(full - L0), 'full_excess_float': float(full - L0),
        'hybrid_exact_at_line': str(hyb), 'hybrid_at_line_float': hyb.f(),
        'loss_full_minus_hybrid_float': (Q2(full) - hyb).f(),
        'near_squares_with_positive_chord_but_core_missing_line': lost,
        'rows': parts}
(HERE / 'audit_budget_scope.json').write_text(json.dumps(out, indent=1) + '\n')
for ax, v in out['axes'].items():
    print(ax, 'events', v['event_count_own'], 'sup_exact~', round(v['sup_exact_float'], 9),
          'where', v['sup_exact_where'], 'slack~', round(v['exact_slack_L0_minus_sup_float'], 9))
    print('   author-envelope sup', v['sup_author_envelope'], 'at', v['sup_author_where'],
          '| own q=99/70 sup', v['sup_own_q99_70_envelope'])
    print('   full-chord', v['full_chord_line'], 'sum', v['full_chord_sum'], 'excess~',
          round(v['full_excess_float'], 9), 'hybrid-at-line~', round(v['hybrid_at_line_float'], 9),
          'lost-from near', v['near_squares_with_positive_chord_but_core_missing_line'])

# ---- Supplementary scope probe (NOT required by the brief; one exact evaluation):
# does the escape need the witness's ACTUAL zero near angles, or only tilt<=1/64?
# For tilt t in [0,e], e=1/64 rad, p=cos t+sin t in [1,p_e], the interior chord at
# offset u<1/2 is min(1/cos t,(p-2u)/(p^2-1)) >= min(1,(p_e-2u)/(p_e^2-1)) =: b_e(u)
# (d/dp of (p-2u)/(p^2-1) has numerator -p^2+4up-1 <= -(p-1)^2 <= 0), and b_e(u)=0
# for u>=1/2 (t=0). b_e is decreasing in p_e, so p_lo<=p_e gives an UPPER envelope
# of b_e and p_hi>=p_e a LOWER one.  p_lo = 1+e-e^2/2-e^3/6, p_hi = 1+e.
EPS = F(1, 64)
P_LO = 1 + EPS - EPS ** 2 / 2 - EPS ** 3 / 6
P_HI = 1 + EPS


def b_eps(u, p):
    if u < F(1, 2):
        return min(F(1), (p - 2 * u) / (p * p - 1))
    return F(0)


def eps_sup(ax, p):
    ustar = (p - (p * p - 1)) / 2          # where (p-2u)/(p^2-1) = 1
    E = {F(0), L0}
    for i, r in enumerate(rows):
        if i in NEAR:
            rad = [F(1, 2), ustar, s / 2]
        else:
            c, z = cz(r)
            rad = [(c - z) / 2, (c + z) / 2, F(0)]
        for t in rad:
            for sg in (-1, 1):
                x = r[ax] + sg * t
                if 0 <= x <= L0:
                    E.add(x)
    E = sorted(E)

    def fn(X):
        return sum((b_eps(abs(X - r[ax]), p) if i in NEAR else chord(r, ax, X))
                   for i, r in enumerate(rows))
    best = max(fn(x) for x in E)
    arg = None
    for lo, hi in zip(E, E[1:]):
        h = hi - lo
        p1, p2, p3 = lo + h / 3, lo + 2 * h / 3, lo + h / 2
        f1, f2, f3 = fn(p1), fn(p2), fn(p3)
        m = (f2 - f1) / (p2 - p1)
        assert f3 == f1 + m * (p3 - p1)
        for v, tag in ((f1 - m * (p1 - lo), lo), (f2 + m * (hi - p2), hi)):
            if v > best:
                best, arg = v, tag
    return best, arg


supp = {}
for ax in ('x', 'y'):
    up, a1 = eps_sup(ax, P_LO)
    lo_, a2 = eps_sup(ax, P_HI)
    tl = F(1) if ax == 'x' else F(1837, 500)
    at_line = sum((b_eps(abs(tl - r[ax]), P_LO) if i in NEAR else chord(r, ax, tl))
                  for i, r in enumerate(rows))
    supp[ax] = {'sup_upper_envelope(p_lo)': float(up), 'sup_lower_envelope(p_hi)': float(lo_),
                'passes_tilt_aware_budget_certified': up < L0,
                'slack_upper_float': float(L0 - up), 'at_control_line_upper': float(at_line)}
    print('tilt-aware', ax, supp[ax])
out['supplementary_tilt_aware_near_band'] = supp
(HERE / 'audit_budget_scope.json').write_text(json.dumps(out, indent=1) + '\n')
print('PASS')
