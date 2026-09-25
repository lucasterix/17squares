"""snredock-pilot-check: two further admitted-scope checks (N3) on every admitted pilot file (exact; stdlib; never -O).

S1J-78 (research/master/s1j-admission-20260924/ADMISSION.md at 6943f6e7): its obstruction needs two exceptional squares
with unsigned tilts >= 2 atan(492689/1280000) and >= 2 atan(497689/1280000).  For a unit frame (c, s) the unsigned tilt
t in [0, pi/4] has sin t = m = min(|c|,|s|), cos t = M = max(|c|,|s|) and tan(t/2) = m/(1 + M); tan(t/2) is increasing, so
t >= 2 atan(a) iff m/(1 + M) >= a.  If NO square of a file satisfies m/(1+M) >= 492689/1280000 (the smaller lower end), the
S1J-78 hypothesis fails for that file.
WALL-ADAPTIVE-CORE (research/master/joint-model-20260924/ADAPTIVE_CORE.tex, ADAPTIVE_CORE_EXCLUSION.json at 6943f6e7):
applied at L = 2337/500 (and any smaller container) to the rho = 1e-6 neighbourhood of W's squares 10 and 0.  A file with
L > 2337/500 is outside its container hypothesis; the centre distances to W's squares 10 and 0 are also reported.
Inputs: the exact files listed in pc_exact_admit_v1.json (claimed successes).  Writes pc_scopes_v1.json.
"""
import json, os, sys
from fractions import Fraction as F
if not __debug__:
    raise SystemExit('never run with -O')
HERE = os.path.dirname(os.path.abspath(__file__))
SN = os.path.normpath(os.path.join(HERE, '..', 'snredock'))
A_S1J = F(492689, 1280000)
LW = F(2337, 500)
W = json.load(open(os.path.join(SN, 'inputs', 'WITNESS_SIMPLE.json'), encoding='utf-8'))
w10 = (F(W['squares'][10]['x']), F(W['squares'][10]['y']))
w0 = (F(W['squares'][0]['x']), F(W['squares'][0]['y']))
res = json.load(open(os.path.join(HERE, 'pc_exact_admit_v1.json'), encoding='utf-8'))['results']
rows, problems = [], []
max_half_tan = F(0)
for r in res:
    if r['kind'] != 'claimed_success':
        continue
    d = json.load(open(os.path.join(SN, *r['file'].split('/')), encoding='utf-8'))
    L = F(d['L'])
    sq = [(F(s['x']), F(s['y']), F(s['cos']), F(s['sin'])) for s in d['squares']]
    ht = [min(abs(c), abs(s)) / (1 + max(abs(c), abs(s))) for (_, _, c, s) in sq]
    mh = max(ht)
    max_half_tan = max(max_half_tan, mh)
    s1j_hyp_fails = mh < A_S1J
    wall_hyp_fails = L > LW
    d10 = max(abs(sq[10][0] - w10[0]), abs(sq[10][1] - w10[1]))
    d0 = max(abs(sq[0][0] - w0[0]), abs(sq[0][1] - w0[1]))
    if not (s1j_hyp_fails and wall_hyp_fails):
        problems.append(f"{r['id']}: S1J-78 or WALL-ADAPTIVE-CORE hypothesis not excluded")
    rows.append({'id': r['id'], 'max_tan_half_tilt_float': float(mh), 'S1J78_hypothesis_fails': s1j_hyp_fails,
                 'L_gt_2337_500': wall_hyp_fails, 'coord_dist_sq10_to_W10_float': float(d10), 'coord_dist_sq0_to_W0_float': float(d0)})
out = {'tool': 'pc_scopes_v1.py', 'n_files': len(rows), 'S1J78_lower_end_tan_half': str(A_S1J), 'S1J78_lower_end_float': float(A_S1J),
       'max_tan_half_tilt_over_files_float': float(max_half_tan),
       'all_S1J78_hypothesis_fails': all(x['S1J78_hypothesis_fails'] for x in rows),
       'all_L_gt_2337_500': all(x['L_gt_2337_500'] for x in rows),
       'min_coord_dist_sq10_to_W10_float': min(x['coord_dist_sq10_to_W10_float'] for x in rows),
       'problems': problems, 'PASS': not problems, 'rows': rows}
with open(os.path.join(HERE, 'pc_scopes_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, indent=1)
    f.write('\n')
print(json.dumps({k: v for k, v in out.items() if k != 'rows'}, indent=1))
sys.exit(0 if not problems else 1)
