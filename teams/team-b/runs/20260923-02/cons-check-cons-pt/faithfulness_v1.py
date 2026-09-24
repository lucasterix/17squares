"""cons-check-cons-pt: faithfulness of the exact reconstructions to the numeric originals (read-only).

usage (from the run directory 20260923-02): python cons-check-cons-pt/faithfulness_v1.py cons-pt
For every *_exact.json with a sibling *_numeric.json: dilation factor kappa = L_exact / L_numeric (exact
rational), max |x_exact/kappa - x_num|, max |y_exact/kappa - y_num| (exact rationals, reported as floats)
and max angular distance mod pi/2 between atan2(sin,cos) of the exact rotation and theta_num (float).
"""
import glob
import json
import math
import os
import sys
from decimal import Decimal
from fractions import Fraction as F

root = sys.argv[1]
worst = {'dpos': 0, 'dang': 0, 'kappa_minus_1_max': 0}
rows = []
for ex in sorted(glob.glob(os.path.join(root, 'exact', '*', '*_exact.json'))):
    base = ex[:-len('_exact.json')]
    numf = base.replace('_nodil', '').replace('_dil', '') + '_numeric.json'
    if not os.path.exists(numf):
        rows.append((ex, 'NO_NUMERIC'))
        continue
    e = json.load(open(ex, encoding='utf-8'))
    n = json.load(open(numf, encoding='utf-8'))
    Le, Ln = F(e['L']), F(Decimal(n['L']))
    kap = Le / Ln
    dpos, dang = F(0), 0.0
    for se, sn in zip(e['squares'], n['squares']):
        for key in ('x', 'y'):
            d = abs(F(se[key]) / kap - F(Decimal(sn[key])))
            dpos = max(dpos, d)
        a = math.atan2(float(F(se['sin'])), float(F(se['cos'])))
        t = float(sn['theta'])
        dd = (a - t) / (math.pi / 2)
        dd = abs(dd - round(dd)) * (math.pi / 2)
        dang = max(dang, dd)
    worst['dpos'] = max(worst['dpos'], float(dpos))
    worst['dang'] = max(worst['dang'], dang)
    worst['kappa_minus_1_max'] = max(worst['kappa_minus_1_max'], float(kap - 1))
    rows.append((os.path.relpath(ex, root).replace(os.sep, '/'), float(kap - 1), float(dpos), dang))
print(json.dumps({'n': len(rows), 'no_numeric': [r for r in rows if r[1] == 'NO_NUMERIC'], 'worst': worst,
                  'largest_kappa': sorted(rows, key=lambda r: -r[1] if r[1] != 'NO_NUMERIC' else 0)[:3]}, indent=1))
