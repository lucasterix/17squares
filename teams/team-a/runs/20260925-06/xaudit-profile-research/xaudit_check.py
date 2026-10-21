#!/usr/bin/env python3
"""Non-author adversarial audit of profile-research (Team A run 20260925-06).

Independent code (the author's checker is NOT imported).  Standard library only.
Replay from the worktree root (never with python -O; asserts are load-bearing):
    /opt/homebrew/bin/python3 teams/team-a/runs/20260925-06/xaudit-profile-research/xaudit_check.py

[EXACT]      Fraction arithmetic. cos(1/64), sin(1/64) enclosed by partial sums of the
             alternating Taylor series (terms strictly decreasing since x=1/64<1, so the
             true value lies between consecutive partial sums).
[DISCOVERY]  float brute force over a t-grid; labelled discovery only.
[CONTROL]    COREBAR witness read from git 7250a76 (research/master/chord-admission-20260925/
             inputs/COREBAR_WITNESS.json) and compared with the author's copy.
"""
from fractions import Fraction as F
import json, math, random, subprocess, hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
out = {}

# ------------------------------------------------------------------ [EXACT] constants
x = F(1, 64)
def cos_enc(x, n=5):
    terms = [(-1)**k * x**(2*k) / math.factorial(2*k) for k in range(n)]
    s1 = sum(terms[:-1]); s2 = sum(terms)
    return min(s1, s2), max(s1, s2)
def sin_enc(x, n=5):
    terms = [(-1)**k * x**(2*k+1) / math.factorial(2*k+1) for k in range(n)]
    s1 = sum(terms[:-1]); s2 = sum(terms)
    return min(s1, s2), max(s1, s2)
cL, cH = cos_enc(x); zL, zH = sin_enc(x)
assert 0 < zL < zH < cL < cH < 1 and cH - cL < F(1, 10**15) and zH - zL < F(1, 10**15)
SL, SH = cL + zL, cH + zH                 # S_eps = c+z
PL, PH = cL * zL, cH * zH                 # cz  (all positive)
s = F(3937, 4000)
ustarL, ustarH = SL/2 - PH, SH/2 - PL     # u* = S/2 - cz
u0L, u0H = (cL - zH)/2, (cH - zL)/2
U1L, U1H = SL/2, SH/2
mmL, mmH = 1/(1+SH), 1/(1+SL)             # m_- = (S-1)/(S^2-1) = 1/(1+S)
kapL, kapH = 2/(1+SH), 2/(1+SL)
assert s/2 < u0L and u0H < ustarL and ustarH < F(1, 2) < U1L
assert 1 - U1H > ustarH
q = F(1414214, 1000000); assert q*q > 2
gain_inf_lb = mmL - (q - 1)
assert gain_inf_lb > F(819, 10000)
assert 1/PH > 2                           # slope of m on (u*,1/2) is -1/cz < -2
secm1H = 1/cL - 1
out['constants'] = {k: [float(a), float(b)] for k, (a, b) in {
    'S_eps': (SL, SH), 'cz': (PL, PH), 'u*': (ustarL, ustarH), 'u0': (u0L, u0H),
    'U1': (U1L, U1H), 'm_minus': (mmL, mmH), 'kappa': (kapL, kapH)}.items()}
out['gain_inf_lower_bound'] = float(gain_inf_lb)
out['sec_eps_minus_1_upper'] = float(secm1H)

# ------------------------------------------------------------------ [EXACT] algebra checks
# (M) numerator of d/dS (S-2u)/(S^2-1):  (S^2-1) - 2S(S-2u) = -S^2+4uS-1 ; roots have product 1
import itertools
for (Sv, uu) in itertools.product([F(1), F(11, 10), F(7, 5)], [F(0), F(1, 3), F(1, 2), F(3, 5)]):
    lhs = (Sv*Sv - 1) - 2*Sv*(Sv - 2*uu)
    assert lhs == -Sv*Sv + 4*uu*Sv - 1 == -(Sv - 2*uu)**2 + 4*uu*uu - 1
# Lemma W algebra: h_{1-v}(2v) = 2/(2v+1)
for v in [F(51, 100), F(3, 5), F(7, 10)]:
    assert (2*v - 2*(1 - v)) / (4*v*v - 1) == 2 / (2*v + 1)
# Lemma W non-sharpness beyond 2v>sqrt2: v=4/5 ; exact min over all tilts = min(1, sqrt2-2+2v) = 1
v = F(4, 5); qlo = F(1414213, 1000000); assert qlo*qlo < 2
assert qlo - 2 + 2*v > 1 and 2/(2*v + 1) == F(10, 13)
out['lemmaW_v=4/5'] = {'claimed_bound': '10/13', 'exact_min': '1 (attained at t=0; for t>0 chord >= min(1/c, sqrt2-2+2v) > 1)'}

# ------------------------------------------------------------------ [DISCOVERY] floats
def l(u, t):
    if t == 0:
        return 1.0 if u < 0.5 else 0.0
    c, z = math.cos(t), math.sin(t); S = c + z
    return max(0.0, min(1/c, (S/2 - u)/(c*z)))
E = 1/64; cE, zE = math.cos(E), math.sin(E); SE = cE + zE; PE = cE*zE
ust = SE/2 - PE; U1 = SE/2
def h(u, S): return (S - 2*u)/(S*S - 1)
def m(u):
    if u >= 0.5: return 0.0
    return min(1.0, h(u, SE))
def T2c(a, b, u, vv):
    vals = [a, (a*(SE-2*u) + b*(SE-2*vv))/(2*PE)]
    if vv > 0.5: vals.append(2*a*(vv-u)/(4*vv*vv-1))
    return min(vals)
N = 20000
ts = [E*i/N for i in range(N+1)]
rng = random.Random(20260925)
worst = 0.0; worst_case = None; mid_active = 0
for trial in range(120):
    u = rng.uniform(ust, 0.5) if trial % 3 else rng.uniform(0.40, 0.5)
    vv = rng.uniform(0.5, U1)
    if trial % 7 == 0: vv = 0.5
    a, b = rng.uniform(0, 3), rng.uniform(0, 3)
    # brute min over the grid plus exact breakpoint S=2v (t with sin t + cos t = 2v)
    extra = []
    if vv > 0.5: extra.append(math.asin(2*vv/math.sqrt(2)) - math.pi/4)
    bm = min(a*l(u, t) + b*l(vv, t) for t in ts + extra + [E])
    f = T2c(a, b, u, vv)
    if vv > 0.5 and 2*a*(vv-u)/(4*vv*vv-1) == f and f < a: mid_active += 1
    d = bm - f
    if abs(d) > abs(worst): worst, worst_case = d, (a, b, u, vv)
out['discovery_T2c'] = {'label': 'DISCOVERY ONLY (float, 20001-pt grid + breakpoint)',
    'max_brute_minus_formula': worst, 'cases_with_middle_term_binding': mid_active}
# stress: force the middle term binding (large b, v near 1/2+)
w2 = 0.0; mid2 = 0
for trial in range(60):
    u = rng.uniform(0.3, 0.5); vv = 0.5 + rng.uniform(1e-4, 3e-3); a = 1.0; b = rng.uniform(5, 200)
    tb = math.asin(2*vv/math.sqrt(2)) - math.pi/4
    bm = min(a*l(u, t) + b*l(vv, t) for t in ts + [tb, E])
    f = T2c(a, b, u, vv)
    if f == 2*a*(vv-u)/(4*vv*vv-1) and f < a: mid2 += 1
    w2 = max(w2, abs(bm - f))
out['discovery_T2c_middle_stress'] = {'max_abs_diff': w2, 'middle_binding_cases': mid2}
# T3 discovery
w3 = 0.0
for trial in range(40):
    n = rng.choice([2, 3])
    vs = [rng.uniform(0.5, U1) for _ in range(n)]
    ub = (n+1)/2 - sum(vs)
    if ub <= 0: continue
    u = rng.uniform(max(0, min(ub, 0.5) - 0.02), min(ub, 0.4999999))
    tg = ts[::10]
    bm = min(l(u, t) + sum(l(vj, t) for vj in vs) for t in tg)
    f = min(1.0, h(u, SE) + sum(h(vj, SE) for vj in vs))
    w3 = max(w3, bm - f, -(bm - f) if bm - f < -1e-5 else 0)
out['discovery_T3_max_brute_minus_formula'] = w3
# T1 discovery
w1 = 0.0
for trial in range(200):
    u = rng.uniform(0.45, 0.55)
    bm = min(l(u, t) for t in ts[::20])
    w1 = max(w1, abs(bm - m(u)))
out['discovery_T1_max_abs'] = w1

# ------------------------------------------------------------------ [CONTROL] COREBAR witness, exact
raw = subprocess.run([GIT, '-C', str(ROOT), 'show',
    '7250a76:research/master/chord-admission-20260925/inputs/COREBAR_WITNESS.json'],
    capture_output=True, check=True).stdout
authcopy = (ROOT / 'teams/team-a/runs/20260925-06/profile-research/COREBAR_WITNESS_7250a76.json').read_bytes()
out['witness_sha256_git'] = hashlib.sha256(raw).hexdigest()
out['witness_identical_to_author_copy'] = (raw == authcopy)
W = json.loads(raw)
L0 = F(W['L']); near = set(W['near_indices'])
sq = []
for d in W['squares']:
    c, z = abs(F(d['cos'])), abs(F(d['sin']))
    assert c*c + z*z == 1
    sq.append((F(d['x']), F(d['y']), max(c, z), min(c, z)))
for i in near:
    assert sq[i][3] == 0
exc = [i for i in range(len(sq)) if i not in near]
assert all(sq[i][3] > 0 for i in exc)

def ell(X, xc, c, z):                       # exact interior chord, c>=z>0
    uu = abs(X - xc)
    return max(F(0), min(1/c, ((c+z)/2 - uu)/(c*z)))
uprime = SH/2 - PL                          # breakpoint of the UPPER envelope
def mbar(uu, closed_left=False):            # rigorous upper bound of m(u)
    if uu > F(1, 2) or (uu == F(1, 2) and not closed_left):
        return F(0)
    return min(F(1), (SH/2 - uu)/PL)        # numerator > 0 since SH/2 > 1/2 >= uu
def mlow(uu):                               # rigorous lower bound of m(u)
    if uu >= F(1, 2): return F(0)
    return max(F(0), min(F(1), (SL/2 - uu)/PH))

def envelope_max(axis):
    k = 0 if axis == 'x' else 1
    ev = {F(0), L0}
    for i in near:
        p = sq[i][k]
        for d in (uprime, F(1, 2)):
            ev |= {p - d, p + d}
    for i in exc:
        p, c, z = sq[i][k], sq[i][2], sq[i][3]
        for d in ((c+z)/2, (c-z)/2):
            ev |= {p - d, p + d}
    ev = sorted(e for e in ev if 0 <= e <= L0)
    best = None
    for X in ev:
        val = sum(ell(X, sq[i][k], sq[i][2], sq[i][3]) for i in exc)
        val += sum(mbar(abs(sq[i][k] - X), closed_left=True) for i in near)
        if best is None or val > best[0]: best = (val, X)
    return len(ev), best

for axis, slack in (('x', F(244, 10000)), ('y', F(129, 10000))):
    n_ev, (val, X) = envelope_max(axis)
    out['C1_envelope_' + axis] = {'events': n_ev, 'max_upper_minus_L0': float(val - L0),
                                  'argmax': str(X), 'below_L0_minus_slack': val < L0 - slack}
    assert val < L0 - slack

def wall_line(axis, line, wall_side):
    k = 0 if axis == 'x' else 1
    total = sum(ell(line, sq[i][k], sq[i][2], sq[i][3]) for i in exc)
    coupled = []
    for i in near:
        p = sq[i][k]
        v = p if wall_side == 'low' else L0 - p        # centre distance to the wall
        uu = abs(p - line)
        if F(1, 2) < v < 1 and uu == 1 - v:           # line at distance 1 from the wall, same side
            total += 2/(2*v + 1); coupled.append(i)
        else:
            total += mlow(uu)
    return total, coupled

for axis, line, side in (('x', F(1), 'low'), ('y', F(1837, 500), 'high')):
    tot, cp = wall_line(axis, line, side)
    out['C1_lemmaW_' + axis] = {'line': str(line), 'coupled': cp,
        'lower_bound_minus_L0': float(tot - L0), 'exceeds_L0_plus_1/125': tot > L0 + F(1, 125)}
    assert tot > L0 + F(1, 125)
    # separate (uncoupled) envelopes on the same line, upper bound
    k = 0 if axis == 'x' else 1
    sep = sum(ell(line, sq[i][k], sq[i][2], sq[i][3]) for i in exc) + \
          sum(mbar(abs(sq[i][k] - line), closed_left=True) for i in near)
    out['C1_separate_' + axis + '_upper_minus_L0'] = float(sep - L0)

# Direction check of Lemma W use: every coupled square must also satisfy containment at pinned pose
for i in (1, 2, 6, 15):
    assert sq[i][0] - F(1, 2) >= 0
for i in (1, 10, 14):
    assert L0 - sq[i][1] - F(1, 2) >= 0


# ------------------------------------------------------------------ [EXACT] T3 illustration outside hypothesis
# REPORT's example "m=1/2, l(v1,eps)=l(v2,eps)=1/4: triple gap 1/2" violates u+v1+v2<=3/2.
uT, vT = F(49994, 100000), F(503846, 1000000)
assert ustarH < uT < F(1, 2) and F(1, 2) < vT < U1L
assert uT + 2*vT > F(3, 2)                                  # outside T3 hypothesis
hu_lo = (SL - 2*uT)/(SH*SH - 1); hu_hi = (SH - 2*uT)/(SL*SL - 1)
hv_lo = (SL - 2*vT)/(SH*SH - 1)
assert F(49, 100) < hu_lo and hu_hi < F(51, 100)              # m(u) ~ 1/2
assert hv_lo > F(24, 100)                                     # l(v,eps) ~ 1/4
formula_lo = min(F(1), hu_lo + 2*hv_lo)                        # T3 formula value (lower bound)
actual_at_Sv = 2*(vT - uT)/(4*vT*vT - 1)                       # exact chord sum at S=2v (Z chords tangent=0)
assert actual_at_Sv < 1                                        # so min(1/c, h_u(2v)) = h_u(2v)
assert actual_at_Sv < formula_lo - F(4, 10)
out['T3_example_outside_hypothesis'] = {'u': str(uT), 'v1=v2': str(vT), 'u+v1+v2': float(uT + 2*vT),
    'T3_formula_lower_bound': float(formula_lo), 'actual_sum_at_S=2v_exact': float(actual_at_Sv),
    'm(u)_upper': float(hu_hi), 'true_triple_gap_upper': float(actual_at_Sv - hu_lo)}

print(json.dumps(out, indent=1))
(HERE / 'xaudit_checks.json').write_text(json.dumps(out, indent=1))
print('PASS')
