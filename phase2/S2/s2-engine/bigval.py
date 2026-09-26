"""adaptive validation trees at n=11 (Trump) and n=17 (E1) far below the optimum (tree exhaustible),
plus the corrected n8_5x0_3x20 profile optimum.  Only estimate/exact RATIOS are validation output;
these L are far from the gate regime (L = U-0.002 / U-1e-4) and say nothing about stage-0 cost."""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import cases
from cases import CASES
import validate
from engine import profile_optimum

prof = json.load(open(os.path.join(HERE, 'profiles.json')))
what = sys.argv[1]
if what == 'n8fix':
    t0 = time.process_time()
    s, xp, log = profile_optimum(cases.ANG['n8_5x0_3x20'], 3.2817127641115773, 'n8_5x0_3x20', eps=1e-6,
                                 max_nodes=600000, time_limit=300, verbose=True)
    print('n8_5x0_3x20 optimum', s, 'log', log[-3:], 'cpu', time.process_time() - t0, flush=True)
    json.dump(dict(s=s, log=[[str(v) for v in l] for l in log]), open(os.path.join(HERE, 'results', 'n8_5x0_3x20_opt.json'), 'w'))
    for eps in (1e-2, 1e-3):
        name = 'n8_5x0_3x20fix_e%d' % round(-np.log10(eps))
        CASES[name] = dict(angles=cases.ANG['n8_5x0_3x20'], eps=eps, s_prof=s, L=s - eps, ctrl_eps=1e-3,
                           note='float optimum recomputed (profile_optimum eps=1e-6)', time_limit=400, max_nodes=1500000)
        validate.run_case(name)
else:
    # what = 'Trump11:3.70' etc
    nm, L = what.split(':')
    L = float(L)
    s = prof[nm]['anchor']['L_anchor']
    name = 'n%d_%s_L%.4f' % (len(prof[nm]['angles_deg']), nm, L)
    CASES[name] = dict(angles=prof[nm]['angles_deg'], eps=s - L, s_prof=s, L=L, ctrl_eps=None,
                       note='validation tree far below the optimum (exhaustible); ratio only', time_limit=420,
                       max_nodes=1500000, replay=20)
    validate.run_case(name)
