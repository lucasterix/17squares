"""retro-check item 2, control (b): n = 17 equivalence of retro's versioned verifier with the master verifier,
re-run with own harness and own exact checker (own_exact_v1.py).

- master verifier: inputs_git/verify_rational_packing.py = git show origin/main:research/master/open-search-20260923/
  verify_rational_packing.py (sha256 f81c4eab...), with inputs_git/reference_U.json (same origin).
- versioned verifier: ../retro/verify_rational_packing_n_v2.py --n 17 (default reference U).
- inputs: retro's 8 inputs (E1V, 5 exported n = 17 packings, SAC17 file, float input) + 5 own adversarial inputs
  made here (wall violation, overlap, bad norm, 16 squares, U-interval point) -> covers FAIL/INPUT_REJECTED branches.
For every input x {plain, --require-improvement}: stdout bytes and exit codes must be identical, and the own checker's
verdict (INPUT_REJECTED / FAIL with the same first conflict type / PASS with the same U comparison) must agree.
usage (from retro-check/): python control_b_own_v1.py  -> writes control_b_own_result_v1.json
"""
import copy
import hashlib
import json
import os
import subprocess
import sys
from fractions import Fraction as F

import own_exact_v1 as ox

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
RETRO = os.path.normpath(os.path.join(HERE, '..', 'retro'))
MASTER = os.path.join(HERE, 'inputs_git', 'verify_rational_packing.py')
VERS = os.path.join(RETRO, 'verify_rational_packing_n_v2.py')
U = ox.load_U(os.path.join(HERE, 'inputs_git', 'reference_U.json'))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def run(cmd):
    p = subprocess.run([sys.executable] + cmd, capture_output=True)
    return p.returncode, p.stdout


def own(path):
    try:
        r = ox.check(json.load(open(path, encoding='utf-8')), 17)
    except (ox.Rejected, KeyError, ValueError) as e:
        return {'verdict': 'INPUT_REJECTED', 'why': str(e)}
    if r['wall_violations']:
        return {'verdict': 'FAIL', 'first': 'wall violation', 'walls': [i for i, _ in r['wall_violations']],
                'pairs': [[i, j] for i, j, _ in r['conflicts']]}
    if r['conflicts']:
        return {'verdict': 'FAIL', 'first': 'interior overlap', 'pairs': [[i, j] for i, j, _ in r['conflicts']]}
    return {'verdict': 'PASS', 'cmp_U': ox.cmp_U(r['L'], U), 'L': str(r['L'])}


def make_own_inputs():
    d = os.path.join(HERE, 'control_b_own_inputs')
    os.makedirs(d, exist_ok=True)
    e1v = json.load(open(os.path.join(HERE, 'inputs_git', 'control_packing_at_V.json'), encoding='utf-8'))
    out = []
    # (1) wall violation: move square 0 so that its centre is at x = h - 1/10^9
    a = copy.deepcopy(e1v)
    s0 = a['squares'][0]
    h = (abs(F(s0['cos'])) + abs(F(s0['sin']))) / 2
    s0['x'] = str(h - F(1, 10 ** 9))
    out.append(('own: E1V with square 0 pushed through the left wall', a))
    # (2) overlap: square 1 moved onto square 2's centre
    b = copy.deepcopy(e1v)
    b['squares'][1]['x'], b['squares'][1]['y'] = b['squares'][2]['x'], b['squares'][2]['y']
    out.append(('own: E1V with square 1 on square 2', b))
    # (3) bad norm
    c = copy.deepcopy(e1v)
    c['squares'][3]['cos'], c['squares'][3]['sin'] = '3/5', '3/5'
    out.append(('own: bad cos/sin norm', c))
    # (4) 16 squares
    dd = copy.deepcopy(e1v)
    dd['squares'] = dd['squares'][:16]
    out.append(('own: 16 squares', dd))
    # (5) B1_insert46 with L replaced by a point inside the isolating interval below U (4.6755 + 1/10^6): must FAIL or compare
    e = json.load(open(os.path.join(ROOT, 'teams/team-b/runs/20260923-01/cons-free/exact/B1_insert46_exact.json'), encoding='utf-8'))
    e['L'] = '4675501/1000000'
    out.append(('own: B1_insert46 squeezed to L = 4.675501 (inside isolating interval, below U)', e))
    paths = []
    for i, (lab, cfg) in enumerate(out):
        p = os.path.join(d, f'own_input_{i + 1}.json')
        with open(p, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(cfg, f, indent=1)
        paths.append((lab, p))
    return paths


def main():
    cases = [('E1V', os.path.join(HERE, 'inputs_git', 'control_packing_at_V.json'))]
    for rel in ('teams/team-b/runs/20260923-01/cons-free/exact/B1_insert46_exact.json',
                'teams/team-b/runs/20260923-01/cons-free/exact/B1_uniform8_exact.json',
                'teams/team-b/runs/20260923-01/cons-free/exact/B2_F3_exact.json',
                'teams/team-b/runs/20260923-01/cons-free/exact/F4_exact.json',
                'teams/team-b/runs/20260923-01/cons-lpx/exact/SA_ref_4p69035594.exact.json'):
        cases.append((os.path.basename(rel), os.path.join(ROOT, rel)))
    cases.append(('SAC17 file', os.path.join(HERE, 'inputs_git', 'SAC17_POSES.json')))
    cases.append(('retro float input', os.path.join(RETRO, 'controls', 'control_b_float_input.json')))
    cases += make_own_inputs()
    rows, ok_all = [], True
    for lab, p in cases:
        o = own(p)
        for req in (False, True):
            extra = ['--require-improvement'] if req else []
            em, sm = run([MASTER, p] + extra)
            ev, sv = run([VERS, p, '--n', '17'] + extra)
            try:
                mj = json.loads(sm)
            except ValueError:
                mj = {}
            mg = mj.get('geometry')
            agree = (o['verdict'] == mg and
                     (mg != 'PASS' or o['cmp_U'] == mj.get('comparison_to_reference_U')) and
                     (mg != 'FAIL' or o['first'] == mj.get('reason')) and
                     (mg != 'FAIL' or mj.get('reason') != 'interior overlap' or (o.get('walls') is None and mj.get('pair') == o['pairs'][0])))
            own_exit = 2 if o['verdict'] == 'INPUT_REJECTED' else (0 if o['verdict'] == 'PASS' and (not req or o['cmp_U'] == 'less') else 1)
            row = {'case': lab, 'input_sha256': sha(p), 'require_improvement': req, 'exit_master': em, 'exit_versioned': ev,
                   'own_exit_expected': own_exit, 'stdout_identical': sm == sv, 'stdout_sha256': hashlib.sha256(sm).hexdigest(),
                   'master_geometry': mg, 'master_reason': mj.get('reason'), 'master_pair': mj.get('pair'),
                   'master_cmp_U': mj.get('comparison_to_reference_U'), 'own': o, 'own_agrees_with_master': agree}
            row['ok'] = sm == sv and em == ev == own_exit and agree
            ok_all &= row['ok']
            rows.append(row)
    res = {'check': 'retro-check control (b) re-run (own harness + own exact checker)', 'master_verifier_sha256': sha(MASTER),
           'versioned_verifier_sha256': sha(VERS), 'rows': rows, 'ALL_OK': ok_all}
    with open(os.path.join(HERE, 'control_b_own_result_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
    for r in rows:
        print(r['ok'], r['case'], r['require_improvement'], r['exit_master'], r['exit_versioned'], r['stdout_identical'], r['master_geometry'],
              r['master_reason'], r['master_cmp_U'], r['own']['verdict'], r['own'].get('cmp_U'), r['own'].get('pairs'))
    print('ALL_OK', ok_all)


if __name__ == '__main__':
    main()
