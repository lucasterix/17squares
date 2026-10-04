"""retro-check item 2, control (d): SAC17 is not a packing. Own construction of its two full pose choices and own
exact conflict census (own_exact_v1.py), cross-checked against retro's choice files and both verifiers.

SAC17 = inputs_git/SAC17_POSES.json (git show origin/main:research/master/shared-angle-20260924/SAC17_POSES.json).
Pose choice t in {-1/50000, +1/50000} (pair_specific_half_angle_tangent of (3,15) and (7,15)): square 15 gets
cos = (1 - t^2)/(1 + t^2), sin = 2t/(1 + t^2); all other data as in the file. Expected: exactly one conflict each,
(7,15) for t = -1/50000 and (3,15) for t = +1/50000, and no wall violation.
usage (from retro-check/): python control_d_own_v1.py -> writes control_d_own_result_v1.json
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
RETRO = os.path.normpath(os.path.join(HERE, '..', 'retro'))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def main():
    src = os.path.join(HERE, 'inputs_git', 'SAC17_POSES.json')
    sac = json.load(open(src, encoding='utf-8'))
    tans = sac['pair_specific_half_angle_tangent']
    rows, ok_all = [], True
    base = ox.check(sac, 17)
    for key, other in (('3,15', (7, 15)), ('7,15', (3, 15))):
        t = ox.rat(tans[key])
        cand = copy.deepcopy(sac)
        c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
        cand['squares'][15]['cos'], cand['squares'][15]['sin'] = str(c), str(s)
        p = os.path.join(HERE, f'control_d_own_choice_t{"minus" if t < 0 else "plus"}.json')
        with open(p, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(cand, f, indent=1)
        r = ox.check(cand, 17)
        conf = [[i, j] for i, j, _ in r['conflicts']]
        # retro's file for the same choice: same parsed geometry?
        rp = os.path.join(RETRO, 'controls', f'control_d_sac17_choice_{"minus" if t < 0 else "plus"}.json')
        same = ox.parse(json.load(open(rp, encoding='utf-8')), 17) == ox.parse(cand, 17)
        vers = subprocess.run([sys.executable, os.path.join(RETRO, 'verify_rational_packing_n_v2.py'), p, '--n', '17', '--all-conflicts'],
                              capture_output=True)
        vj = json.loads(vers.stdout)
        mast = subprocess.run([sys.executable, os.path.join(HERE, 'inputs_git', 'verify_rational_packing.py'), p], capture_output=True)
        mj = json.loads(mast.stdout)
        ok = (not r['wall_violations'] and conf == [list(other)] and same and vj['n_wall_violations'] == 0
              and [q['pair'] for q in vj['overlapping_pairs']] == [list(other)] and mj['geometry'] == 'FAIL' and mj['pair'] == list(other)
              and mast.returncode == 1)
        ok_all &= ok
        rows.append({'half_angle_tangent': str(t), 'theta': f'2*atan({t})', 'own_file': os.path.basename(p), 'own_file_sha256': sha(p),
                     'own_wall_violations': len(r['wall_violations']), 'own_conflicts': [[i, j, str(g)] for i, j, g in r['conflicts']],
                     'retro_choice_file_same_geometry': same, 'retro_choice_file_sha256': sha(rp),
                     'versioned_all_conflicts': [q['pair'] for q in vj['overlapping_pairs']], 'versioned_n_wall': vj['n_wall_violations'],
                     'master_exit': mast.returncode, 'master_geometry': mj['geometry'], 'master_pair': mj.get('pair'),
                     'expected_single_conflict': list(other), 'ok': ok})
    res = {'check': 'retro-check control (d) re-run (own construction and own exact census)', 'sac17_sha256': sha(src),
           'kind': sac['kind'], 'L': sac['L'],
           'file_as_committed_own_conflicts': [[i, j] for i, j, _ in base['conflicts']], 'file_as_committed_walls': len(base['wall_violations']),
           'rows': rows, 'ALL_OK': ok_all}
    with open(os.path.join(HERE, 'control_d_own_result_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
