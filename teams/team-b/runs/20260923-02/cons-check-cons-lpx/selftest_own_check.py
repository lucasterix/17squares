"""Negative/positive controls for own_check.py. Writes selftest/ files and selftest_result.json."""
import json, sys
from fractions import Fraction as Q
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import own_check as oc
H = Path(__file__).resolve().parent
ref = oc.RefU(H/'inputs'/'reference_U.json')
ctrl = json.loads((H/'inputs'/'control_packing_at_V.json').read_text())
res = {}
r = oc.check(ctrl, ref); res['control_at_V'] = [r['verdict'], r.get('compare_U'), r.get('L')]
# bisection bracket of U (uses only sign + uniqueness)
lo, hi = ref.lo, ref.hi
for _ in range(80):
    m = (lo+hi)/2
    if ref.compare(m) == 'greater': hi = m
    else: lo = m
res['U_bracket_float'] = [float(lo), float(hi), float(hi-lo)]
res['cmp_below'] = ref.compare(lo); res['cmp_above'] = ref.compare(hi)
res['cmp_V'] = ref.compare(Q(11689,2500)); res['cmp_lo_endpoint'] = ref.compare(Q(9351,2000))
# overlap: move square 0 onto square 1
import copy
d = copy.deepcopy(ctrl); d['squares'][0] = dict(d['squares'][1])
res['overlap_ctrl'] = oc.check(d, ref)['verdict']
# wall: shrink L by 1/10^6
m0 = Q(oc.check(ctrl, ref)['min_wall_margin']); d = copy.deepcopy(ctrl); d['L'] = str(Q(d['L']) - m0 - Q(1,10**40)); res['wall_ctrl'] = oc.check(d, ref)['verdict']; res['control_min_wall_margin'] = str(m0)
# near-contact pair: shift square 0 until its minimal separating gap is -1/10^40 (overlap by a hair)
res['control_min_pair_gap'] = oc.check(ctrl, ref)['min_pair_gap']
# non unit
d = copy.deepcopy(ctrl); d['squares'][3]['cos'] = '3/5'; d['squares'][3]['sin'] = '4/6'; res['nonunit_ctrl'] = oc.check(d, ref)['verdict']
# float rejected
d = copy.deepcopy(ctrl); d['L'] = 4.6756
try: oc.check(d, ref); res['float_ctrl'] = 'ACCEPTED(BAD)'
except ValueError: res['float_ctrl'] = 'REJECTED'
# tiny overlap: find a tight pair in control and push one square by 1/10^30 toward the other along x
out = oc.check(ctrl, ref)
res['control_tight_pairs'] = out['tight_pairs']
ok = (res['control_at_V'][0]=='ADMISSIBLE' and res['control_at_V'][1]=='greater' and res['cmp_below']=='less'
      and res['cmp_above']=='greater' and res['cmp_V']=='greater' and res['cmp_lo_endpoint']=='less'
      and res['overlap_ctrl']=='OVERLAP' and res['wall_ctrl']=='WALL_FAIL' and res['nonunit_ctrl']=='NOT_UNIT' and res['float_ctrl']=='REJECTED')
res['all_ok'] = ok

# synthetic hair tests with rational rotation (3/5,4/5)
def synth(bx, by):
    sqs = [{'x':'1/2','y':'3/2','cos':'1','sin':'0'}, {'x':str(bx),'y':str(by),'cos':'3/5','sin':'4/5'}]
    for k in range(15):
        sqs.append({'x':str(Q(10+2*(k%5))), 'y':str(Q(10+2*(k//5))), 'cos':'1', 'sin':'0'})
    return {'L':'100', 'squares':sqs}
eps = Q(1,10**40)
res['edge_edge_touch_Aaxis'] = oc.check(synth(Q(17,10), Q(3,2)), ref)['verdict']
res['edge_edge_hair_Aaxis'] = oc.check(synth(Q(17,10)-eps, Q(3,2)), ref)['verdict']
res['vertex_on_Bedge_touch'] = oc.check(synth(Q(13,10), Q(24,10)), ref)['verdict']
res['vertex_on_Bedge_hair'] = oc.check(synth(Q(13,10)-eps*Q(3,5), Q(24,10)-eps*Q(4,5)), ref)['verdict']
ok = ok and res['edge_edge_touch_Aaxis']=='ADMISSIBLE' and res['edge_edge_hair_Aaxis']=='OVERLAP' and res['vertex_on_Bedge_touch']=='ADMISSIBLE' and res['vertex_on_Bedge_hair']=='OVERLAP'
res['all_ok'] = ok
open(H/'selftest_result.json','w',encoding='utf-8',newline='\n').write(json.dumps(res, indent=1)+'\n')
print(json.dumps(res, indent=1))
