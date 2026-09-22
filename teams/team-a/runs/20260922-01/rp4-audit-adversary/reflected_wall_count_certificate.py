"""Auditor's observation O1 ("reflected wall count"): under the hypotheses of
thm:main (eq:bounds1-eq:zonecond) PLUS the extra phase condition 2c+3S<V for
some c in the thm:main window, at most FOUR type-T squares are excluded (not only
three), without T-visibility, without Z_H pins and without the Q* argument.
This script certifies exactly, for each C row (and each F row), that
  W' = ( max(L1,L2),  min(U1,U2,(V-3S)/2) )  is nonempty,
and records a rational interior phase c' and the resulting q_0 < V-q_3 < 1-E.
Proof: see REPORT.md, section O1. Replay: /opt/homebrew/bin/python3 reflected_wall_count_certificate.py
"""
from fractions import Fraction as Fr
import json
from trig_kernel import V
from abstract_config_search import C_ROWS, F_ROWS, check_main_row, check_four_row, pins

def certify_main_row(row):
    name, d, du, beta, H, a, b, S, E, Z = row
    H, a, b, S, E, Z = map(Fr, (H, a, b, S, E, Z))
    ok, checks, _ = check_main_row(row)
    L1 = V - 1 + E - 3*S; L2 = V - 1 - Fr(5,2)*b - Z - S; U1 = S; U2 = 1 + Fr(5,2)*b + Z - 3*S
    U3 = (V - 3*S)/2
    lo = max(L1, L2); hi = min(U1, U2, U3)
    cert = ok and lo < hi
    c = (lo + hi)/2
    return {'row': name, 'delta': d, 'delta_unit': du, 'beta_deg': beta, 'thm_main_hypotheses_hold': ok,
            'window_lower': str(lo), 'window_upper_with_extra': str(hi), 'extra_bound_(V-3S)/2': str(U3),
            'binding_upper': ['U1','U2','U3'][[U1,U2,U3].index(hi)], 'width': str(hi - lo), 'certified_m4': cert,
            'c_prime': str(c), 'q0': str(c), 'V-q3': str(V - c - 3*S), '1-E': str(1 - E),
            'q0<V-q3<1-E': c < V - c - 3*S < 1 - E}

def certify_four_row(row):
    ok, checks, slack, _, (cmin, cmax) = check_four_row(row)
    S = Fr(row[5])
    return {'row': row[0], 'thm_four_hypotheses_hold': ok, 'c_minus': str(cmin), 'c_plus': str(cmax),
            '2c_plus+3S<V (so O1 applies to the whole window)': 2*cmax + 3*S < V}

if __name__ == '__main__':
    res = {'statement': 'Under thm:main hypotheses and max(L1,L2) < (V-3S)/2, no packing at L<=V has all tilts<=beta and at most FOUR tilts>delta.',
           'C_rows': [certify_main_row(r) for r in C_ROWS], 'F_rows': [certify_four_row(r) for r in F_ROWS]}
    for r in res['C_rows']:
        print(r['row'], 'm4 certified' if r['certified_m4'] else 'FAIL', 'delta', r['delta'], r['delta_unit'], 'beta', r['beta_deg'],
              'width', f"{float(Fr(r['width'])):.3e}", 'binding upper', r['binding_upper'], 'q0<V-q3<1-E', r['q0<V-q3<1-E'])
    for r in res['F_rows']:
        print(r['row'], 'thm:four hyp', r['thm_four_hypotheses_hold'], '2c_+ + 3S < V:', r['2c_plus+3S<V (so O1 applies to the whole window)'])
    res['all_C_rows_certified_m4'] = all(r['certified_m4'] for r in res['C_rows'])
    json.dump(res, open('reflected_wall_count_certificate.json', 'w'), indent=1)
    print('all C rows certified for m=4:', res['all_C_rows_certified_m4'])
