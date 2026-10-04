"""self-test of own_exact_check.py (controls; standard library)."""
import json, copy
from fractions import Fraction as F
from pathlib import Path
import own_exact_check as C
HERE = Path(__file__).resolve().parent
out = {}
a, b = C.U_bracket(200)
out['U_bracket_width_log2'] = -200
out['U_40digits'] = str(__import__('decimal').Decimal(a.numerator) / __import__('decimal').Decimal(a.denominator))[:42]
p, lo, hi, s = C.reference()
out['cmp_lo'] = C.compare_U(lo); out['cmp_hi'] = C.compare_U(hi)
eps = F(1, 10**15)
out['cmp_U_minus_1e-15'] = C.compare_U(a - eps); out['cmp_U_plus_1e-15'] = C.compare_U(b + eps)
out['cmp_bracket_lo'] = C.compare_U(a); out['cmp_bracket_hi'] = C.compare_U(b)
out['cmp_V'] = C.compare_U(F(11689, 2500)); out['cmp_147_32'] = C.compare_U(F(147, 32))
ctl = json.loads((HERE/'inputs'/'control_packing_at_V.json').read_text())
r = C.check_candidate_obj(ctl); out['control'] = [r['geometry'], str(r['L']), r.get('cmpU'), float(r['min_wall']), float(r['min_pair'])]
# overlap: move square 0 onto square 1
bad = copy.deepcopy(ctl); bad['squares'][0]['x'] = bad['squares'][1]['x']; bad['squares'][0]['y'] = bad['squares'][1]['y']
r = C.check_candidate_obj(bad); out['overlap_control'] = [r['geometry'], r['pair_fail']]
# wall: shrink L by 1/1000
bad = copy.deepcopy(ctl); bad['L'] = str(F(ctl['L']) - F(1, 1000))
r = C.check_candidate_obj(bad); out['wall_control'] = [r['geometry'], r['wall_fail']]
# non-rotation
bad = copy.deepcopy(ctl); bad['squares'][0]['cos'] = '1'; bad['squares'][0]['sin'] = '1/1000'
r = C.check_candidate_obj(bad); out['nonrotation_control'] = r['geometry']
# float rejected
bad = copy.deepcopy(ctl); bad['L'] = '4.6756'
try:
    C.check_candidate_obj(bad); out['float_control'] = 'ACCEPTED (bad)'
except ValueError:
    out['float_control'] = 'REJECTED'
ok = (out['cmp_lo']=='less' and out['cmp_hi']=='greater' and out['cmp_U_minus_1e-15']=='less' and out['cmp_U_plus_1e-15']=='greater'
      and out['cmp_bracket_lo']=='less' and out['cmp_bracket_hi']=='greater' and out['cmp_V']=='greater' and out['cmp_147_32']=='less'
      and out['control'][0]=='PASS' and out['control'][2]=='greater' and out['overlap_control'][0]=='FAIL' and out['wall_control'][0]=='FAIL'
      and out['nonrotation_control']=='REJECT' and out['float_control']=='REJECTED')
out['SELFTEST'] = 'PASS' if ok else 'FAIL'
print(json.dumps(out, indent=1))
