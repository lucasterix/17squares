#!/usr/bin/env python3
"""A-021 profile-research checker (Team A run 20260925-06).

Standard library only.  Run from the worktree root:
    /opt/homebrew/bin/python3 teams/team-a/runs/20260925-06/profile-research/profile_check.py

Sections
  [EXACT]     Fraction arithmetic with proved enclosures (alternating Taylor
              series, x = 1/64 < 1, terms strictly decreasing).
  [DISCOVERY] float brute-force comparisons of the proved closed forms on
              random parameters.  Discovery evidence only, not certificates.
  [CONTROL]   COREBAR witness (sha256 pinned, copied from 7250a76) and E1.
Never run with python -O (asserts are load-bearing).
"""
from fractions import Fraction as F
import hashlib, json, math, random, subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
EPS = F(1, 64)

# ---------------------------------------------------------------- [EXACT]
x = EPS
c_lo = 1 - x**2/2 + x**4/24 - x**6/720
c_hi = 1 - x**2/2 + x**4/24
z_lo = x - x**3/6 + x**5/120 - x**7/5040
z_hi = x - x**3/6 + x**5/120
assert 0 < z_lo < z_hi < c_lo < c_hi < 1
S_lo, S_hi = c_lo + z_lo, c_hi + z_hi          # c+z
P_lo, P_hi = c_lo * z_lo, c_hi * z_hi          # c*z
s = F(3937, 4000)

def enc(lo, hi):
    return {'lo': float(lo), 'hi': float(hi)}

u0 = ((c_lo - z_hi) / 2, (c_hi - z_lo) / 2)          # (c-z)/2
ustar = (S_lo / 2 - P_hi, S_hi / 2 - P_lo)           # (c+z)/2 - cz
U1 = (S_lo / 2, S_hi / 2)                            # (c+z)/2
mminus = ((S_lo - 1) / (2 * P_hi), (S_hi - 1) / (2 * P_lo))  # (c+z-1)/(2cz)
kappa = (2 * mminus[0], 2 * mminus[1])               # (c+z-1)/(cz)
secm1 = (1 / c_hi - 1, 1 / c_lo - 1)
# ordering used in the theorems
assert s / 2 < u0[0] and u0[1] < ustar[0] and ustar[1] < F(1, 2) < U1[0]
assert 1 - U1[1] > ustar[1]            # 1-(c+z)/2 lies strictly inside (u*,1/2)
assert F(4961, 10000) < mminus[0] and mminus[1] < F(4963, 10000)
assert F(9922, 10000) < kappa[0] and kappa[1] < F(9925, 10000)
assert secm1[1] < F(123, 1000000)
# Gain of the sharp near-axis envelope over the angle-free band on [s/2,1/2):
# m(u)-g(u) is decreasing there (slope -1/(cz)+2 < 0), infimum m_- - (sqrt2-1).
sqrt2_hi = F(1414214, 1000000)
assert sqrt2_hi**2 > 2
gain_lb = mminus[0] - (sqrt2_hi - 1)
assert gain_lb > F(819, 10000)
q = F(707107, 500000)                  # the upper envelope b-bar of the scope checker
assert q**2 > 2 and mminus[0] - (q - 1) > F(819, 10000)
assert 1 / P_lo > 2                    # slope comparison used in the proof

def m_lo(u):
    """Rigorous lower bound for the sharp envelope m(u), u >= 0."""
    if u >= F(1, 2):
        return F(0)
    return min(F(1), (S_lo / 2 - u) / P_hi)

def wall_lb(v):
    """Lemma W: contained in {x>=W}, offset v in (1/2, 1): chord on x=W+1."""
    assert F(1, 2) < v < 1
    return min(F(1), 2 / (2 * v + 1))

exact = {'cos_eps': enc(c_lo, c_hi), 'sin_eps': enc(z_lo, z_hi),
         'u0=(c-z)/2': enc(*u0), 'u*=(c+z)/2-cz': enc(*ustar),
         'U1=(c+z)/2': enc(*U1), 'm_minus': enc(*mminus),
         'kappa=(c+z-1)/(cz)': enc(*kappa), 'sec_eps-1': enc(*secm1),
         'gain_over_angle_free_band_lower_bound': str(gain_lb)}

# ------------------------------------------------------------ [DISCOVERY]
ce, ze = math.cos(1/64), math.sin(1/64)

def chord(u, t):
    if t == 0:
        return 1.0 if u < 0.5 else 0.0
    c, z = math.cos(t), math.sin(t)
    return max(0.0, min(1/c, ((c+z)/2 - u)/(c*z)))

def h(u, t):
    c, z = math.cos(t), math.sin(t)
    return ((c+z)/2 - u)/(c*z)

def thmD(u, v, a, b):
    """closed form of min_t a*l(u,t)+b*l(v,t), u<1/2<=v<(ce+ze)/2."""
    cand = [a, a*((ce+ze)/2 - u)/(ce*ze) + b*((ce+ze)/2 - v)/(ce*ze)]
    if v > 0.5:
        cand.append(2*a*(v-u)/(4*v*v-1))
    return min(cand)

rng = random.Random(20260925)
tg = [0.0] + [1/64 * k / 40000 for k in range(1, 40001)]
worst = 0.0
for _ in range(60):
    u = rng.uniform(0.49, 0.5 - 1e-9)
    v = rng.uniform(0.5, (ce+ze)/2 - 1e-9)
    a, b = rng.choice([(1, 1), (1, 0.3), (0.3, 1), (2, 1)])
    brute = min(a*chord(u, t) + b*chord(v, t) for t in tg)
    worst = max(worst, abs(brute - thmD(u, v, a, b)))
# three lines, one D-line + two Z-lines, equal weights (Theorem C form)
worst3 = 0.0
for _ in range(40):
    u = rng.uniform(0.4925, 0.5 - 1e-9)
    v1 = rng.uniform(0.5, 0.5 + (0.5-u)/2)
    v2 = rng.uniform(0.5, 0.5 + (0.5-u)/2)
    act = [v for v in (v1, v2) if v < (ce+ze)/2]
    formula = min(1.0, h(u, 1/64) + sum(h(v, 1/64) for v in act))
    brute = min(chord(u, t) + chord(v1, t) + chord(v2, t) for t in tg)
    worst3 = max(worst3, abs(brute - formula))
discovery = {'thmD_max_abs_diff_float_grid': worst,
             'thmC_n2_max_abs_diff_float_grid': worst3,
             'label': 'DISCOVERY ONLY (float, 40001-point t-grid)'}
assert worst < 1e-3 and worst3 < 1e-3

# -------------------------------------------------------------- [CONTROL]
raw = (HERE / 'COREBAR_WITNESS_7250a76.json').read_bytes()
PIN = '316506e10b31dcbe60b08aefd4e036d126faf73a2870809c8073c9acb6ef7e28'
assert hashlib.sha256(raw).hexdigest() == PIN
W = json.loads(raw)
rows = [{k: F(v) for k, v in r.items()} for r in W['squares']]
near = set(W['near_indices'])
L0 = F(W['L'])

def full_chord(r, axis, X):
    c = max(abs(r['cos']), abs(r['sin'])); z = min(abs(r['cos']), abs(r['sin']))
    u = abs(X - r[axis])
    if not z:
        return F(int(u < F(1, 2)))
    return max(F(0), min(1 / c, ((c + z) / 2 - u) / (c * z)))

control = {}
for axis, X, wall in (('x', F(1), F(0)), ('y', F(1837, 500), L0)):
    assert abs(X - wall) == 1
    exc = sum(full_chord(r, axis, X) for i, r in enumerate(rows) if i not in near)
    near_terms, wall_used = F(0), []
    for i in sorted(near):
        r = rows[i]
        v = abs(r[axis] - wall)
        u = abs(X - r[axis])
        lb = m_lo(u)
        if F(1, 2) < v < 1 and u == 1 - v:
            lb = max(lb, wall_lb(v)); wall_used.append(i)
        near_terms += lb
    tot = exc + near_terms
    sep = exc + sum(m_lo(abs(X - rows[i][axis])) for i in near)
    control[axis] = {'line': str(X), 'wall': str(wall), 'wall_coupled_squares': wall_used,
                     'tilt_quantified_lower_bound_minus_L0': float(tot - L0),
                     'lb_exceeds_L0_plus_1/125': tot > L0 + F(1, 125),
                     'separate_envelope_only_minus_L0_upper_estimate': float(sep - L0)}
    assert tot > L0 + F(1, 125)


# [CONTROL] single-line sharp envelope alone on the COREBAR witness (all lines).
# Upper envelope: mbar(u)=1 on [0,u*_hi], (S_hi/2-u)/P_lo on (u*_hi,1/2],
# 0 beyond; value at u=1/2 is the larger (left) limit, so mbar >= m everywhere
# and the sum is affine between consecutive events: endpoint evaluation is a
# continuum certificate (same reduction as CHORD_BUDGET_SCOPE.tex).
def m_up(u):
    if u <= ustar[1]:
        return F(1)
    if u <= F(1, 2):
        return min(F(1), (S_hi / 2 - u) / P_lo)
    return F(0)
single = {}
for axis in ('x', 'y'):
    pts = {F(0), L0}
    for i, r in enumerate(rows):
        if i in near:
            radii = [ustar[1], F(1, 2)]
        else:
            c = max(abs(r['cos']), abs(r['sin'])); z = min(abs(r['cos']), abs(r['sin']))
            radii = [(c + z) / 2, (c - z) / 2]
        for rad in radii:
            for sg in (-1, 1):
                X = r[axis] + sg * rad
                if 0 <= X <= L0:
                    pts.add(X)
    best = max((sum(m_up(abs(X - r[axis])) if i in near else full_chord(r, axis, X)
                    for i, r in enumerate(rows)), X) for X in pts)
    single[axis] = {'events': len(pts), 'max_upper_minus_L0': float(best[0] - L0),
                    'argmax': str(best[1]), 'passes_with_slack_1/100': best[0] < L0 - F(1, 100)}
    assert best[0] < L0 - F(1, 100)
control['single_line_sharp_envelope_all_lines'] = single

# E1 negative control (actual packing at U < V): the tangent case v = 1/2.
try:
    e1raw = subprocess.run(['/Library/Developer/CommandLineTools/usr/bin/git', 'show',
                            '7250a76:archive/legacy_workspace/candidate_data.json'],
                           capture_output=True, check=True, cwd=HERE).stdout
    E = json.loads(e1raw)
    er = [{k: F(r[k]) for k in ('x', 'y', 'cos', 'sin')} for r in E['squares']]
    LE = F(E['L']); V = F(11689, 2500)
    e1 = {'sha256': hashlib.sha256(e1raw).hexdigest(), 'lines': {}}
    for axis in ('x', 'y'):
        for X in (F(1), LE - 1):
            tot = F(0); tang = []
            for i, r in enumerate(er):
                small = abs(r['sin']) <= EPS / 2  # float-labelled near-axis selection
                u = abs(X - r[axis])
                if small:
                    wall = F(0) if X == 1 else LE
                    v = abs(r[axis] - wall)
                    lb = m_lo(u)
                    if F(1, 2) < v < 1 and u == 1 - v:
                        lb = max(lb, wall_lb(v))
                    if v == F(1, 2):
                        tang.append(i)
                    tot += lb
                else:
                    tot += full_chord(r, axis, X)
            e1['lines'][f'{axis}={float(X):.6f}'] = {'sum_lb_minus_V': float(tot - V),
                                                     'tangent_wall_squares': tang}
            assert tot <= V, 'E1 violates a proved necessary inequality: ERROR'
    control['E1'] = e1
except Exception as exc:  # the report records any failure
    control['E1'] = {'error': repr(exc)}
    raise

out = {'exact': exact, 'discovery': discovery, 'control': control}
(HERE / 'profile_checks.json').write_text(json.dumps(out, indent=1) + '\n')
print(json.dumps(out, indent=1))
print('PASS')
