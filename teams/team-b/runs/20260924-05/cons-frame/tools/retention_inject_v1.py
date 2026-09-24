"""cons-frame synthetic retention injections, version retention_inject_v1 (own code; stdlib).  Builds the injected
'search results' for the CONSTRUCTION_RULES_v2 retention negative controls of fe_search_v4.js and
comparator/cons_free_search_ret_v1.js (--retentionControl).  The configurations are synthetic control states derived
from inputs/control_packing_at_V.json (E1V, exact rational packing at V = 11689/2500; floats here), NOT search outputs.

Cases (z = x, y, theta per square as binary64; theta = atan2(sin, cos) of E1V):
  A_below_U   E1V centres scaled to side U_FLOAT - 1e-12 (overlapping, i.e. an infeasible numeric original below U);
              polish/SLP off, so the numeric original is the injected state and dilation acts on it.
  B_near_U    E1V centres scaled to side U_FLOAT + 5e-7 (NEAR_U by side); polish/SLP off.
  C_residual  E1V centres scaled to side 4.70, square 1 (axis, left wall) moved to x = 0.5 - 5e-10 (wall residual
              about -5e-10, NEAR_U by residual only); polish/SLP off.
  D_clear     E1V centres scaled to side 4.70 (all residuals positive, side far above U): nothing may be retained.
  E_prod_A    the state of case A with the PRODUCTION parameters (polish below 4.76, SLP below 4.70).
Also writes E1V_float.json (float x, y, theta of E1V) next to OUT.json for the --fixedTest retention-path check.
usage: python tools/retention_inject_v1.py OUT.json
"""
import json
import math
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U_FLOAT = 4.675530093604551


def main():
    d = json.load(open(os.path.join(HERE, 'inputs', 'control_packing_at_V.json'), encoding='utf-8'))
    V = F(d['L'])
    sq = [(F(s['x']), F(s['y']), math.atan2(float(F(s['sin'])), float(F(s['cos'])))) for s in d['squares']]

    def scaled(Lt):
        z = []
        for (x, y, t) in sq:
            z += [float(x * F(Lt) / V), float(y * F(Lt) / V), t]
        return z
    zA = scaled(U_FLOAT - 1e-12)
    zB = scaled(U_FLOAT + 5e-7)
    zC = scaled(4.70)
    assert abs(sq[1][2]) == 0.0 and float(sq[1][0]) < 0.51  # square 1 is an axis square at the left wall
    zC[3] = 0.5 - 5e-10
    zD = scaled(4.70)
    cases = [
        {'id': 'A_below_U', 'L': U_FLOAT - 1e-12, 'z': zA, 'production': False,
         'expect': {'record_class': 'FROZEN', 'numeric_class': 'FROZEN'}},
        {'id': 'B_near_U', 'L': U_FLOAT + 5e-7, 'z': zB, 'production': False,
         'expect': {'record_class': 'NEAR_U', 'numeric_class': 'NEAR_U'}},
        {'id': 'C_residual', 'L': 4.70, 'z': zC, 'production': False,
         'expect': {'record_class': 'NEAR_U', 'numeric_class': 'NEAR_U'}},
        {'id': 'D_clear', 'L': 4.70, 'z': zD, 'production': False,
         'expect': {'record_class': None, 'numeric_class': None}},
        {'id': 'E_prod_A', 'L': U_FLOAT - 1e-12, 'z': zA, 'production': True,
         'expect': {'record_class': 'FROZEN', 'mbh_end_class': 'FROZEN'}},
    ]
    out = {'tool': 'tools/retention_inject_v1.py', 'source': 'inputs/control_packing_at_V.json (E1V, sha256 80517f41...dc70)',
           'U_float': U_FLOAT, 'note': 'synthetic control states, not search outputs', 'cases': cases}
    with open(sys.argv[1], 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1)
        f.write('\n')
    # float reading of E1V (x, y, theta) for the fe_search_v4 --fixedTest retention-path check
    e1v = {'note': 'float reading of inputs/control_packing_at_V.json (E1V) for the fe_search_v4 --fixedTest retention path check; control input, not a search output',
           'L': repr(float(V)), 'squares': [{'x': repr(float(x)), 'y': repr(float(y)), 'theta': repr(t)} for (x, y, t) in sq]}
    with open(os.path.join(os.path.dirname(sys.argv[1]), 'E1V_float.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(e1v, f, indent=1)
        f.write('\n')
    print('cases', [c['id'] for c in cases])


if __name__ == '__main__':
    main()
