"""Exact certificate for the CM9 failure analysis and Theorem A constants
(cm9-evade, family B-CM9X).  Stdlib only, fractions.Fraction; no floats in any
asserted inequality (floats appear only in printed 'for reading' values).

usage (repository root):
  python teams/team-b/runs/20260923-01/cm9-evade/failure_analysis.py
Expected last line:  FAILURE ANALYSIS: ALL EXACT CHECKS PASS
Writes failure_analysis.json next to this file.

Everything concerning CM9 is CONDITIONAL on CM9 (NINE_DEGREE_THEOREM.tex, master
04b96a7, independent audit pending).  The checks here are exact arithmetic and
finitely many exact geometric instances; the continuum statements are proved in
CM9X_EVADE.tex.
"""
import json
from fractions import Fraction as F
from pathlib import Path
from cm9x_core import (V, W, bW, E, EPS, Q, GG, W0, DD, TT, BB, SIGMA, G_OUT, G_MID,
                       SQ2_LO, SQ2_HI, Sq, polygon_chord, profile_chord, phi,
                       cm9_constants_check, cm9_probes, four_line_mass, chain_ok)

HERE = Path(__file__).resolve().parent
OUT = {}


def rec(k, v):
    OUT[k] = str(v) if isinstance(v, F) else v


# ------------------------------------------------------------------ 0. constants
assert cm9_constants_check()
rec('sigma', SIGMA); rec('sigma_float', float(SIGMA))
rec('G_out', G_OUT); rec('G_mid', G_MID)
assert SIGMA > F(1, 20)
assert 0 < G_MID < G_OUT < Q < 1


# ------------------------------------------------------ 1. Theorem 1 (one square)
def exact_min_mass(sq, probes, Lc=V):
    """Exact minimum over centres p in [w/2, Lc-w/2] of the four-probe mass.
    M(p) is continuous piecewise-linear in p (positive tilt), so the minimum is at a
    breakpoint: p = q_j +- (cc-ss)/2, q_j +- (cc+ss)/2, or an end of the range."""
    assert sq.ss > 0
    lo, hi = sq.w/2, Lc - sq.w/2
    cand = {lo, hi}
    for x in probes:
        for a in ((sq.cc - sq.ss)/2, (sq.cc + sq.ss)/2):
            for p in (x - a, x + a):
                if lo <= p <= hi:
                    cand.add(p)
    best = None
    for p in sorted(cand):
        s = Sq(sq.tau, p, sq.cy)
        m = four_line_mass(s, probes)
        if best is None or m < best[0]:
            best = (m, p)
    return best


def cell_lengths(probes, Lc=V):
    return [probes[0], probes[1] - probes[0], probes[2] - probes[1], probes[3] - probes[2], Lc - probes[3]]


# identity 1 - Phi = ((w-1)^2 - 2(1-G))/(w^2-1) and monotonicity in w (spot identities)
for w in (F(23, 20), F(6, 5), F(4, 3), F(1393, 985)):
    for G in (F(1, 2), G_MID, G_OUT, Q):
        assert 1 - phi(w, G) == ((w - 1)**2 - 2*(1 - G))/(w*w - 1)
        # derivative numerator of Phi in w is -(w^2 - 2Gw + 1) < 0 for G < 1
        assert w*w - 2*G*w + 1 > 0

# CM9 layouts: the five ordered-slack vertices used in the master's replay
bmin = bW
slack = V - 2 - 3*bmin
zrows = [(F(0), F(0), F(0)), (F(0), F(0), slack), (F(0), slack, slack), (slack, slack, slack)]
zrows.append(tuple(sum(z[i] for z in zrows)/4 for i in range(3)))
zrows.append((slack/2, slack/2, slack/2))
taus = [F(12, 29), F(2, 5), F(1, 3), F(3, 10), F(1, 4), F(1, 5), F(1, 8), F(2, 25)]
th1_rows = []
for z in zrows:
    u = [1 + F(2*k - 1, 2)*bmin + z[k - 1] for k in (1, 2, 3)]
    probes = cm9_probes(*u)
    G = cell_lengths(probes)
    assert G[0] == Q and G[4] == Q and G[1] <= G_OUT and G[3] <= G_OUT and G[2] <= G_MID
    assert G[0] + G[1] > SQ2_HI and G[1] + G[2] > SQ2_HI and G[2] + G[3] > SQ2_HI and G[3] + G[4] > SQ2_HI
    for tau in taus:
        sq = Sq(tau, V/2, V/2)
        assert sq.w > W
        m, p = exact_min_mass(sq, probes)
        formula = min(phi(sq.w, g) for g in G)
        assert m >= min(F(1), formula)            # Theorem 1 (i)
        if formula < 1:
            assert m == formula                   # Theorem 1 (ii): exact infimum, attained
        th1_rows.append({'z': [str(v) for v in z], 'tau': str(tau), 'w': float(sq.w),
                         'min_mass': str(m), 'min_mass_float': float(m), 'argmin_p': str(p),
                         'formula_min_Phi': float(formula)})
rec('theorem1_instances', len(th1_rows))
rec('theorem1_rows', th1_rows)

# independent chord kernel agreement at the argmins
for r in th1_rows[:8]:
    s = Sq(F(r['tau']), F(r['argmin_p']), V/2)
    for x in (Q, V - Q, F(2), F(3)):
        assert polygon_chord(s, 0, x) == profile_chord(s, 0, x)

# threshold W^+ : wall deficit > 0  iff  (w-1)^2 > 2(1-q)
twoOneMinusQ = 2*(1 - Q)
rec('wall_threshold_(w-1)^2', twoOneMinusQ)
# rational squares just below / above the threshold (width w = c+s)
tau_lo = F(789, 10000)          # CM9's own largest replay tilt, width <= W
tau_hi = F(7896, 100000)
s_lo, s_hi = Sq(tau_lo, 0, 0), Sq(tau_hi, 0, 0)
assert s_lo.w <= W and (s_lo.w - 1)**2 < twoOneMinusQ
assert s_hi.w > W and (s_hi.w - 1)**2 > twoOneMinusQ
# explicit extremal: square tau_hi touching the left wall, CM9 middle layout
u = [1 + F(2*k - 1, 2)*bmin + slack/2 for k in (1, 2, 3)]
probes_mid = cm9_probes(*u)
wallsq = Sq(tau_hi, s_hi.w/2, V/2)
m_wall = four_line_mass(wallsq, probes_mid)
assert m_wall == phi(s_hi.w, Q) and m_wall < 1
rec('just_above_W_wall_example', {'tau': str(tau_hi), 'w': str(s_hi.w), 'w_minus_W': str(s_hi.w - W),
                                  'mass': str(m_wall), 'mass_float': float(m_wall)})

# 45-degree-type rational square (tau = 12/29, w = 1393/985)
S45 = Sq(F(12, 29), 0, 0)
assert S45.w == F(1393, 985) and S45.c == F(697, 985) and S45.s == F(696, 985)
w45 = S45.w
sq45wall = Sq(F(12, 29), w45/2, V/2)
m45 = four_line_mass(sq45wall, probes_mid)
assert m45 == phi(w45, Q)
rec('tau12_29_wall_mass', m45); rec('tau12_29_wall_mass_float', float(m45))
assert 1 - m45 > SIGMA                                   # one such square breaks the count
# exact 45-degree values with sqrt2 enclosure: Phi_sqrt2(G) = 2(sqrt2 - G)
wall_def_lo, wall_def_hi = 2*Q + 1 - 2*SQ2_HI, 2*Q + 1 - 2*SQ2_LO
out_def_lo, out_def_hi = 2*G_OUT + 1 - 2*SQ2_HI, 2*G_OUT + 1 - 2*SQ2_LO
mid_def_hi = 2*G_MID + 1 - 2*SQ2_LO
assert wall_def_lo > SIGMA                 # a wall-cell 45-degree square alone breaks CM9's count
assert out_def_hi < SIGMA                  # an outer-cell square alone cannot
assert 2*out_def_lo > SIGMA                # two outer-cell squares can
assert mid_def_hi < 0                      # the middle cell never gives a deficit
rec('deficit_45deg_wall_interval', [str(wall_def_lo), str(wall_def_hi)])
rec('deficit_45deg_outer_interval', [str(out_def_lo), str(out_def_hi)])
rec('deficit_45deg_middle_upper', mid_def_hi)
rec('deficit_45deg_floats', {'wall': float(wall_def_lo), 'outer': float(out_def_lo), 'middle': float(mid_def_hi),
                             'sigma': float(SIGMA)})
# outer-cell deficit needs (w-1)^2 > 2(1-G_out): threshold widths
rec('outer_cell_width_threshold_(w-1)^2', 2*(1 - G_OUT))
rec('middle_cell_width_threshold_(w-1)^2', 2*(1 - G_MID))
assert 2*(1 - G_MID) > (SQ2_HI - 1)**2    # even w = sqrt2 has no middle-cell deficit


# ------------------------------------------------ 2. Proposition 2 (chain step)
w_crit = 1/(V - 3 - bW)
rec('w_crit', w_crit); rec('w_crit_float', float(w_crit))
assert W < w_crit < SQ2_LO
# for w* >= w_crit the chain gives no width lower bound (> 1) for the other pinned squares
assert V - 2 - bW - 1/w_crit == 1
# exact extremal chain: axis end, axis pinned, tau=12/29 pinned, tau=1/60 pinned, axis end
P3 = Sq(F(1, 60), 0, 0)
assert P3.w == F(3719, 3601) and P3.w <= W
xs = [F(1, 2), F(3, 2), 2 + (1/w45)/2, None, V - F(1, 2)]
xs[3] = 2 + 1/w45 + P3.box/2
chain = [Sq(0, xs[0], F(1, 2)), Sq(0, xs[1], F(3, 2)), Sq(F(12, 29), xs[2], F(5, 2)),
         Sq(F(1, 60), xs[3], F(7, 2)), Sq(0, xs[4], F(9, 2) - F(1, 2))]
order = chain_ok(chain, [0, 1, 2, 3, 4], V, 0)
assert order == [0, 1, 2, 3, 4]
assert chain[1].w < W0                     # CM9's pinned width lower bound w0 fails
assert chain[2].w > W                      # CM9's pinned width upper bound W fails
u = [chain[k].cx for k in (1, 2, 3)]
pr = cm9_probes(*u)
pin_ch = [[polygon_chord(chain[k], 0, x) for x in pr] for k in (1, 2, 3)]
pin_mass = sum(sum(r) for r in pin_ch)
assert polygon_chord(chain[1], 0, pr[0]) == 0 and polygon_chord(chain[1], 0, pr[1]) == 1
assert pin_mass < 4*V - 14                 # even far below the CM9 target B > 4V-14
rec('prop2_chain_centres', [str(v) for v in xs])
rec('prop2_probes', [str(v) for v in pr])
rec('prop2_pinned_chords', [[str(v) for v in r] for r in pin_ch])
rec('prop2_pinned_mass', pin_mass); rec('prop2_pinned_mass_float', float(pin_mass))
rec('prop2_CM9_B_float', float(BB))
# CM9 upper-bound bookkeeping for this chain: count lower bound 14 + pinned mass vs 4V
rec('prop2_count_lower_bound_float', float(14 + pin_mass)); rec('fourV_float', float(4*V))
# pinned wide square's own chord versus CM9 profile h(d) on [b/2, D]
for d in (bW/2, F(9, 20), DD):
    hd = (W - 2*d)/TT
    cw = profile_chord(Sq(F(12, 29), 0, 0), 0, d)
    assert cw < hd


# ------------------------------------------ 3. Theorem A constants (conditional)
one_m_s = 1 - SIGMA
# w_A = larger root of (1-sigma)(w^2-1) = 2(w-q)  <=>  (1-sigma) w^2 - 2 w + (2q - 1 + sigma) = 0
def quadA(w):
    return one_m_s*w*w - 2*w + (2*Q - 1 + SIGMA)
wA_lo, wA_hi = F(1216867, 10**6), F(1216868, 10**6)
assert quadA(wA_lo) < 0 < quadA(wA_hi)
# the smaller root is < 1: quadA(1) < 0 and quadA is a convex quadratic, so for w in (1, wA) it is negative
assert quadA(F(1)) < 0
rec('w_A_interval', [str(wA_lo), str(wA_hi)])
# outer cells cannot host a lone deficit >= sigma for any width <= sqrt2:
assert 2*(SQ2_LO - G_OUT) > one_m_s
# a_max(w) = (1-sigma)(w^2-1)/2 - w + q is increasing for w > 1/(1-sigma), and 1/(1-sigma) < wA_lo
assert 1/one_m_s < wA_lo
a_max_hi = one_m_s/2 - SQ2_LO + Q          # value at w = sqrt2 (w^2 - 1 = 1), upper bound
a_max_lo = one_m_s/2 - SQ2_HI + Q
assert 0 < a_max_lo < a_max_hi < F(4816, 100000)
rec('a_max_interval', [str(a_max_lo), str(a_max_hi)])
# tilt: w(14 deg) < w_A.  x = 7 pi/90 with pi in (PI_LO, PI_HI); upper bounds by alternating Taylor series
PI_LO, PI_HI = F(314159265, 10**8), F(314159266, 10**8)
x_lo, x_hi = 7*PI_LO/90, 7*PI_HI/90
sin_up = x_hi - x_hi**3/6 + x_hi**5/120            # sin x <= x - x^3/6 + x^5/120, increasing on [0,1]
cos_up = 1 - x_lo**2/2 + x_lo**4/24                # cos x <= 1 - x^2/2 + x^4/24, decreasing on [0,1]
assert x_hi < 1
assert sin_up + cos_up < wA_lo
rec('w14deg_upper', sin_up + cos_up); rec('w14deg_upper_float', float(sin_up + cos_up))
# a rational square just below w_A for orientation: tau with w(tau) < wA_lo
tauA = F(12, 100)
assert Sq(tauA, 0, 0).w < wA_lo
# worked example: tau = 12/29 square at the wall; allowed wall gap under Theorem A
a45 = one_m_s*(w45*w45 - 1)/2 - w45 + Q
assert 0 < a45 <= a_max_hi
rec('a_allowed_tau12_29', a45); rec('a_allowed_tau12_29_float', float(a45))

OUT['status'] = 'PASS'
OUT['scope'] = ('Exact arithmetic and finitely many exact geometric instances; continuum statements are '
                'proved in CM9X_EVADE.tex.  All CM9-dependent items are conditional on CM9 (audit pending).')
with open(HERE/'failure_analysis.json', 'w', encoding='utf-8', newline='\n') as fh:
    fh.write(json.dumps(OUT, indent=1) + '\n')
print('sigma =', SIGMA, '~', float(SIGMA))
print('Theorem 1 instances:', OUT['theorem1_instances'])
print('45-degree deficits (wall, outer, middle):', OUT['deficit_45deg_floats'])
print('w_crit =', w_crit, '~', float(w_crit))
print('Prop 2 extremal pinned mass ~', float(pin_mass), 'vs B ~', float(BB))
print('w_A in', [float(wA_lo), float(wA_hi)], '; a_max <', float(a_max_hi))
print('FAILURE ANALYSIS: ALL EXACT CHECKS PASS')
