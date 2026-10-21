"""Task (c): covering-lemma edge cases with exact rationals, for every thm:four row.
Replay: /opt/homebrew/bin/python3 covering_edge_cases.py  -> covering_edge_cases.json
"""
from fractions import Fraction as Fr
import json
from trig_kernel import V, ell, e_fun
from abstract_config_search import F_ROWS, Abstraction

def lattice_hits(interval, c, S, jmax=3):
    a, o = interval
    return [j for j in range(-1, jmax + 2) if a < c + j*S < o]

out = {}
for row in F_ROWS:
    ab = Abstraction(row); S, H, R, E = ab.S, ab.H, ab.R, ab.E
    cmin, cmax = ab.cmin, ab.cmax; c = (cmin + cmax)/2
    wd_hi, wb_hi = ab.wd[1], ab.wb[1]
    res = {}
    # (1) non-generic: an interval of length EXACTLY S with left endpoint on a lattice point contains no lattice point
    res['nongeneric_(q1,q1+S)_hits'] = lattice_hits((c + S, c + 2*S), c, S)
    # perturbing c by any small generic epsilon restores a hit (interval fixed, c moves)
    eps = Fr(1, 10**12)
    res['after_perturbing_c_by_eps_hits'] = lattice_hits((c + S, c + 2*S), c - eps, S)
    # (2) can an actual A or T interval have length exactly S?  minimum lengths vs S (exact margins)
    res['min_A_length_minus_S (ell_H(w_delta_hi)-S)'] = str(ell(H, wd_hi) - S)
    res['min_T_length_minus_S (ell_R(w_beta_hi)-S)'] = str(ell(R, wb_hi) - S)
    res['genericity_needed_for_actual_squares'] = not (ell(H, wd_hi) > S and ell(R, wb_hi) > S)
    # (3) left endpoint exactly V-1+E (extreme wall position), length S: hits q_3 for every c in W?
    lo_int = (V - 1 + E, V - 1 + E + S)
    res['leftend_V-1+E_hits_at_c_mid'] = lattice_hits(lo_int, c, S)
    res['leftend_V-1+E_hits_at_c_minus (window boundary)'] = lattice_hits(lo_int, cmin, S)
    res['leftend_V-1+E_hits_at_c_plus (window boundary)'] = lattice_hits(lo_int, cmax, S)
    res['q3_minus_(V-1+E)_at_c_minus'] = str(cmin + 3*S - (V - 1 + E))
    # (4) left endpoint exactly 0 (A square of tilt 0 touching the left wall): K=(0,1)
    res['leftend_0_K=(0,1)_hits'] = lattice_hits((Fr(0), Fr(1)), c, S)
    # (5) the two-sided wall margins actually available to real squares (E is rounded up)
    res['E_minus_true_max_eH_eR (slack from rounding, >=0)'] = str(E - max(Fr(0), e_fun(H, ab.wd[0]), e_fun(H, wd_hi), e_fun(R, ab.wb[0]), e_fun(R, wb_hi)))
    # (6) c at the window boundary: which constraint binds, and what fails there
    binding_lo = ab_lower = None
    lowers = {'cover': V - 1 + E - 3*S}; uppers = {'c<S': S}
    for k in (1, 2, 3):
        lowers[f'pin{k}+'] = ab.P[k][1] - ab.Z[k] - k*S; uppers[f'pin{k}-'] = ab.P[k][0] + ab.Z[k] - k*S
    res['binding_lower'] = max(lowers, key=lowers.get); res['binding_upper'] = min(uppers, key=uppers.get)
    # at c = c_- with a pin binding: a pinned square at P_k^+ is at distance exactly Z_k from q_k
    k3 = 3; dist = abs(cmin + k3*S - ab.P[k3][1])
    res['at_c_minus_distance_of_q3_to_P3plus_minus_ZR'] = str(dist - ab.ZR)
    # chord at distance exactly Z_R for the widest T (w=w(beta)_hi): >R? margin = (w/2-Z_R)/(c q) - R with 2cq=w^2-1
    w = wb_hi; chord_at_ZR = (w/2 - ab.ZR)/((w*w - 1)/2)
    res['chord_at_distance_ZR_for_w_beta_hi_minus_R'] = str(chord_at_ZR - R)
    wZ = wb_hi; chord_at_ZH = (wZ/2 - ab.ZH)/((wZ*wZ - 1)/2)
    res['chord_at_distance_ZH_for_w_beta_hi_minus_H'] = str(chord_at_ZH - H)
    # (7) W open, nonempty; finite exclusion count bound: 34 endpoints x 2 lattices x (floor(|W|/S)+2)
    res['W'] = [str(cmin), str(cmax)]; res['W_nonempty'] = cmin < cmax
    res['max_excluded_phases_bound'] = 34 * 2 * (int((cmax - cmin)/S) + 2)
    # (8) 'j<=-1 impossible' and 'j>=4 impossible' at both window ends
    res['c_minus_S_negative_at_c_plus'] = cmax - S < 0 or cmax - S == 0
    res['q3_gt_V-1+E_at_c_minus (strict fails exactly at boundary?)'] = cmin + 3*S > V - 1 + E
    # (9) every A interval containing q_0 contains V-q_3  (used by the auditor's shortcut): q_0 < V-q_3 < 1-E for all c in W
    res['2c_plus+3S<V'] = 2*cmax + 3*S < V
    res['V-q3<1-E at c_minus (equality at boundary)'] = str((1 - E) - (V - cmin - 3*S))
    out[row[0]] = res
json.dump(out, open('covering_edge_cases.json', 'w'), indent=1)
for k, r in out.items():
    print(k, 'nongeneric hits', r['nongeneric_(q1,q1+S)_hits'], 'perturbed', r['after_perturbing_c_by_eps_hits'],
          '| minA-S', f"{float(Fr(r['min_A_length_minus_S (ell_H(w_delta_hi)-S)'])):.2e}", 'minT-S', f"{float(Fr(r['min_T_length_minus_S (ell_R(w_beta_hi)-S)'])):.2e}",
          '| leftend V-1+E hits mid/c-/c+', r['leftend_V-1+E_hits_at_c_mid'], r['leftend_V-1+E_hits_at_c_minus (window boundary)'], r['leftend_V-1+E_hits_at_c_plus (window boundary)'],
          '| K=(0,1) hits', r['leftend_0_K=(0,1)_hits'], '| bind', r['binding_lower'], r['binding_upper'],
          '| chord@ZR-R', f"{float(Fr(r['chord_at_distance_ZR_for_w_beta_hi_minus_R'])):.1e}", 'chord@ZH-H', f"{float(Fr(r['chord_at_distance_ZH_for_w_beta_hi_minus_H'])):.1e}",
          '| 2c++3S<V', r['2c_plus+3S<V'], '| excl<=', r['max_excluded_phases_bound'])
