"""Self-test of own_check.py (positive + negative controls). Run: python selftest_own_check.py"""
import json
import math
from fractions import Fraction as Fr
from pathlib import Path

import own_check as oc

HERE = Path(__file__).resolve().parent
out = {}

# 1. reference: Descartes isolation, bracket, doubles either side of U
desc, lo, hi, plo_pos = oc.reference()
a, b = oc.U_bracket(bits=160)
out['U_bracket_60_digits'] = ['%.60f' % 0, '']  # placeholder replaced below
sa = a.numerator * 10**40 // a.denominator
out['U_floor_1e40'] = str(sa)
U_LO, U_HI = 4.67553009360455, 4.675530093604551
out['U_LO_is_double_below_U'] = oc.compare_U(Fr(U_LO)) == 'less'
out['U_HI_is_double_above_U'] = oc.compare_U(Fr(U_HI)) == 'greater'
out['U_LO_U_HI_adjacent_doubles'] = math.nextafter(U_LO, math.inf) == U_HI
out['float_U_minus_1e-12_less'] = oc.compare_U(Fr(U_HI - 1e-12)) == 'less'
out['cmp_lo'] = oc.compare_U(lo)
out['cmp_hi'] = oc.compare_U(hi)
out['cmp_V'] = oc.compare_U(Fr(11689, 2500))
del out['U_bracket_60_digits']

# 2. control packing at V (master control): feasible, greater
ctrl = json.loads((HERE / 'inputs' / 'control_packing_at_V.json').read_text(encoding='utf-8'))
r = oc.check_packing(ctrl)
out['control_at_V'] = {'feasible': r['feasible'], 'vs_U': r['vs_U'], 'L': r['L'],
                       'min_wall_margin_float': r['min_wall_margin_float'],
                       'min_pair_gap_float': r['min_pair_gap_float'],
                       'gt_W': r['count_width_gt_W'], 'gt_M': r['count_width_gt_M']}

# 3. negative: shrink L by 1/10^4 (> min wall margin 7.48e-6) -> wall failure
bad = json.loads(json.dumps(ctrl))
L0 = oc.rat(bad['L'])
bad["L"] = str(L0 - Fr(1, 10**4))
r = oc.check_packing(bad)
out['neg_shrunk_L_infeasible'] = (r['feasible'] is False)

# 4. negative: move square 1 onto square 0 -> overlap
bad = json.loads(json.dumps(ctrl))
bad['squares'][1]['x'] = bad['squares'][0]['x']
bad['squares'][1]['y'] = bad['squares'][0]['y']
r = oc.check_packing(bad)
out['neg_overlap_detected'] = (r['feasible'] is False and bool(r.get('overlap_pairs')))

# 5. synthetic: exact contact grid 4x4 + 1 on L=5 (axis squares touching) feasible
sq = []
for i in range(4):
    for j in range(4):
        sq.append({'x': '%d/2' % (2 * i + 1), 'y': '%d/2' % (2 * j + 1), 'cos': '1', 'sin': '0'})
sq.append({'x': '9/2', 'y': '9/2', 'cos': '1', 'sin': '0'})
r = oc.check_packing({'L': '5', 'squares': sq})
out['grid_contact_feasible'] = r['feasible'] and r['min_pair_gap'] == '0' and r['min_wall_margin'] == '0'
out['grid_vs_U'] = r['vs_U']
# nudge one grid square by 1/10^30 into its neighbour -> overlap
sq2 = json.loads(json.dumps(sq))
sq2[0]['x'] = str(Fr(1, 2) + Fr(1, 10**30))
r = oc.check_packing({'L': '5', 'squares': sq2})
out['grid_nudge_overlap_detected'] = r['feasible'] is False

# 6. rotated (3/5,4/5) square overlapping an axis square only via corner; SAT must find it
sq3 = json.loads(json.dumps(sq))
sq3[16] = {'x': '9/2', 'y': '9/2', 'cos': '3/5', 'sin': '4/5'}  # width 7/5 > wall room
r = oc.check_packing({'L': '5', 'squares': sq3})
out['rotated_wall_violation_detected'] = r['feasible'] is False

# 7. rejects float / non-norm input
for name, row in (('float', {'x': 0.5, 'y': '1/2', 'cos': '1', 'sin': '0'}),
                  ('norm', {'x': '1/2', 'y': '1/2', 'cos': '1', 'sin': '1/10'}),
                  ('decimal', {'x': '0.5', 'y': '1/2', 'cos': '1', 'sin': '0'})):
    s4 = json.loads(json.dumps(sq))
    s4[0] = row
    try:
        oc.check_packing({'L': '5', 'squares': s4})
        out['reject_' + name] = False
    except ValueError:
        out['reject_' + name] = True

ok = (out['U_LO_is_double_below_U'] and out['U_HI_is_double_above_U'] and out['U_LO_U_HI_adjacent_doubles']
      and out['cmp_lo'] == 'less' and out['cmp_hi'] == 'greater' and out['cmp_V'] == 'greater'
      and out['control_at_V']['feasible'] and out['control_at_V']['vs_U'] == 'greater'
      and out['neg_shrunk_L_infeasible'] and out['neg_overlap_detected'] and out['grid_contact_feasible']
      and out['grid_vs_U'] == 'greater' and out['grid_nudge_overlap_detected']
      and out['rotated_wall_violation_detected'] and out['reject_float'] and out['reject_norm']
      and out['reject_decimal'])
out['SELFTEST'] = 'PASS' if ok else 'FAIL'
with open(HERE / 'selftest_result.json', 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, indent=1)
print(json.dumps(out, indent=1))
