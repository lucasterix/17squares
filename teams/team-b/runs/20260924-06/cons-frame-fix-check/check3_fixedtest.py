"""Item 3 (cons-frame-fix-check): the fe_search_v4 --fixedTest path at side U_float - 1e-12 (own input).

Input: float reading of teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json written to
ret/fixedtest/E1V_own_float.json ({L, squares: [{x, y, theta}]}, 17-digit repr).  The runner scales the centres by
L / 4.6756, snaps frame roles and runs masked L-BFGS at the fixed side.  Since the side is below U_float, both the start
and the end state must be retained as FROZEN whatever their residuals.  The role order is the producer's E1 role
order (only affects snapping; the retention outcome must not depend on it).
Replay: python check3_fixedtest.py   (writes ret/fixedtest/)
"""
import json
import math
import os
import shutil
import subprocess
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
PROD = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260924-05', 'cons-frame')
SRC = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260922-01', 'lp-branch', 'e1_rational_at_V.json')
OUT = os.path.join(HERE, 'ret', 'fixedtest')
U_FLOAT = 4.675530093604551
ORDER = '[0,3,4,5,7,8,13,2,11,14,1,9,12,16,10,6,15]'


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    d = json.load(open(SRC, encoding='utf-8'))
    sq = [{'x': repr(float(F(s['x']))), 'y': repr(float(F(s['y']))),
           'theta': repr(math.atan2(float(F(s['sin'])), float(F(s['cos']))))} for s in d['squares']]
    cfgp = os.path.join(OUT, 'E1V_own_float.json')
    with open(cfgp, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'note': 'checker control input (float reading of lp-branch e1_rational_at_V.json)', 'L': repr(float(F(d['L']))), 'squares': sq}, f, indent=1)
        f.write('\n')
    Lt = U_FLOAT - 1e-12
    cmd = ['node', os.path.join(PROD, 'fe_search_v4.js'), '--fixedTest', cfgp, '--stratum', '2,1,1,2/1111', '--order', ORDER,
           '--L', repr(Lt), '--retainBase', os.path.join(OUT, 'retained'), '--tag', 'CHK_FT']
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(p.stderr)
    res = json.loads(p.stdout.strip().splitlines()[-1])
    ok = res.get('retained') is not None and res['retained']['cls'] == 'FROZEN'
    rec = json.load(open(os.path.join(OUT, 'retained', res['retained']['file']), encoding='utf-8'))
    st = {s['stage']: s for s in rec['lineage']}
    ok &= all(st[s]['stage_class'] == 'FROZEN' for s in ('fixed_test_start', 'fixed_test_end'))
    ok &= float(st['fixed_test_start']['config']['L']) == Lt
    out = {'L': Lt, 'runner_stdout_last': res, 'stage_classes': rec['stage_classes'], 'record_meta_keys': sorted(k for k in rec if k not in ('lineage', 'config')),
           'end_residuals': [st['fixed_test_end']['min_wall'], st['fixed_test_end']['min_pair']], 'all_ok': bool(ok)}
    with open(os.path.join(OUT, 'fixedtest_check.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1, sort_keys=True)
        f.write('\n')
    print(json.dumps(out['stage_classes']), out['end_residuals'], 'all_ok', out['all_ok'])
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
