"""cons-infl: negative/positive controls of the own exact checker (tools/exact_export_v1.py residuals + compare_U).
Checks, all exact:
 1. control_packing_at_V.json: own residuals >= 0 and compare_U(V) == 'greater' (V = 11689/2500 > U).
 2. the control with square 0 moved so that it overlaps its nearest neighbour: own min pair gap < 0, and the master
    verifier reports FAIL (interior overlap).
 3. the control with L reduced by 1/1000: own min wall margin < 0, master verifier FAIL (wall violation).
 4. compare_U on the isolating-interval endpoints and on 4675530093604550/10^15 (< U) and 4675530093604552/10^15 (> U).
Usage: python tools/selftest_exact_v1.py   (exit 0 iff all checks pass)
"""
import json, os, subprocess, sys
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exact_export_v1 import residuals, compare_U, fstr

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
ctl = json.load(open(os.path.join(D, 'inputs', 'control_packing_at_V.json'), encoding='utf-8'))
L = F(ctl['L']); qs = [tuple(F(str(s[k])) for k in ('x', 'y', 'cos', 'sin')) for s in ctl['squares']]
out = {}
w, g, _ = residuals(L, qs); out['1_control'] = {'wall': float(w), 'pair': float(g), 'cmpU': compare_U(L), 'ok': w >= 0 and g >= 0 and compare_U(L) == 'greater'}


def master(cand):
    p = os.path.join(D, 'scratch', '_selftest_cand.json')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(cand, open(p, 'w', encoding='utf-8', newline='\n'))
    r = subprocess.run([sys.executable, os.path.join(D, 'inputs', 'verify_rational_packing.py'), p], capture_output=True, text=True)
    return json.loads(r.stdout)['geometry'], r.returncode


# 2: move square 0 halfway towards its nearest neighbour centre
x0, y0 = qs[0][0], qs[0][1]
j = min(range(1, 17), key=lambda k: (qs[k][0] - x0) ** 2 + (qs[k][1] - y0) ** 2)
q2 = list(qs); q2[0] = ((x0 + qs[j][0]) / 2, (y0 + qs[j][1]) / 2, qs[0][2], qs[0][3])
w2, g2, wp2 = residuals(L, q2)
cand2 = {'L': fstr(L), 'squares': [{'x': fstr(a), 'y': fstr(b), 'cos': fstr(c), 'sin': fstr(s)} for a, b, c, s in q2]}
m2 = master(cand2)
out['2_overlap'] = {'own_pair': float(g2), 'worst': wp2, 'master': m2, 'ok': g2 < 0 and m2[0] == 'FAIL' and m2[1] == 1}
# 3: shrink the container
L3 = L - F(1, 1000)
w3, g3, _ = residuals(L3, qs)
cand3 = {'L': fstr(L3), 'squares': ctl['squares']}
m3 = master(cand3)
out['3_wall'] = {'own_wall': float(w3), 'master': m3, 'ok': w3 < 0 and m3[0] == 'FAIL' and m3[1] == 1}
c4 = [compare_U(F('9351/2000')), compare_U(F('11689/2500')), compare_U(F(4675530093604550, 10 ** 15)), compare_U(F(4675530093604552, 10 ** 15))]
out['4_compareU'] = {'values': c4, 'ok': c4 == ['less', 'greater', 'less', 'greater']}
ok = all(v['ok'] for v in out.values())
print(json.dumps(out, indent=1)); print('SELFTEST', 'PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
