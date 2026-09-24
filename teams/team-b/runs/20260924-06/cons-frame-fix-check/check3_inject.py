"""Item 3 (cons-frame-fix-check): own synthetic injections for the CONSTRUCTION_RULES_v2 retention negative control.

Source configuration (own choice, not the producer's inputs/control_packing_at_V.json):
  teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json  (exact rational packing at V = 11689/2500 from E1)
Float reading: x, y = float(Fraction); theta = atan2(float(sin), float(cos)); centres scaled by Lt / V in floats.
Cases (SYNTHETIC control states, not search outputs):
  K1  side U_float - 1e-12 (infeasible by ~1e-12 scaling)            expect FROZEN, numeric stage FROZEN
  K2  side U_float + 5e-7                                             expect NEAR_U, numeric stage NEAR_U
  K3  side 4.70, one axis square pushed so that its wall residual is -5e-10   expect NEAR_U (residual rule)
  K4  side 4.70, unmodified scaled copy (clear case)                  expect nothing retained
  K5  as K1 with production parameters (polish + SLP)                 expect FROZEN, mbh_end stage FROZEN
  K6  side U_float - 1e-12 with the squares in REVERSED order (labelling-independence of retention)  expect FROZEN
Replay: python check3_inject.py OUT.json
"""
import json
import math
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
SRC = 'teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json'
U_FLOAT = 4.675530093604551   # float value of U (retain_v1/v2 threshold); the algebraic U is not used here


def main():
    out = sys.argv[1]
    d = json.load(open(os.path.join(ROOT, SRC), encoding='utf-8'))
    V = F(d['L'])
    if V != F(11689, 2500):
        raise RuntimeError('unexpected side')
    base = [(float(F(s['x'])), float(F(s['y'])), math.atan2(float(F(s['sin'])), float(F(s['cos'])))) for s in d['squares']]
    Vf = float(V)

    def scaled(Lt):
        z = []
        for (x, y, t) in base:
            z += [x * Lt / Vf, y * Lt / Vf, t]
        return z

    cases = []
    L1 = U_FLOAT - 1e-12
    cases.append({'id': 'K1_below_U', 'L': L1, 'z': scaled(L1), 'production': False})
    L2 = U_FLOAT + 5e-7
    cases.append({'id': 'K2_near_U', 'L': L2, 'z': scaled(L2), 'production': False})
    z3 = scaled(4.70)
    # square nearest the left wall with theta == 0: push its centre to x = 0.5 - 5e-10
    cand = [i for i, (x, y, t) in enumerate(base) if t == 0.0]
    i0 = min(cand, key=lambda i: base[i][0])
    z3[3 * i0] = 0.5 - 5e-10
    cases.append({'id': 'K3_residual', 'L': 4.70, 'z': z3, 'production': False, 'pushed_square': i0})
    cases.append({'id': 'K4_clear', 'L': 4.70, 'z': scaled(4.70), 'production': False})
    cases.append({'id': 'K5_prod_below_U', 'L': L1, 'z': scaled(L1), 'production': True})
    zr = scaled(L1)
    rev = []
    for i in reversed(range(17)):
        rev += zr[3 * i:3 * i + 3]
    cases.append({'id': 'K6_reversed_below_U', 'L': L1, 'z': rev, 'production': False})
    rec = {'tool': 'cons-frame-fix-check/check3_inject.py', 'source': SRC, 'U_float': U_FLOAT,
           'note': 'synthetic control states, not search outputs', 'cases': cases}
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(rec, f, indent=1)
        f.write('\n')
    print('wrote', out, [(c['id'], repr(c['L'])) for c in cases])


if __name__ == '__main__':
    main()
