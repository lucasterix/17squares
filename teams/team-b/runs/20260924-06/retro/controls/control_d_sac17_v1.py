"""retro control (d): SAC17 typing, version control_d_sac17_v1.

research/master/shared-angle-20260924/SAC17_POSES.json (origin/main 5b7ff746; kind
FACTORIZED_ORIENTATION_RELAXATION_ONLY_NOT_A_PACKING) is NOT a packing and is never a seed (no runner of retro
reads it). Its two FULL pose choices give square 15 one actual orientation, with half-angle tangent
t = -1/50000 (the pair-specific angle of (3,15)) or t = +1/50000 (that of (7,15)): cos = (1-t^2)/(1+t^2),
sin = 2t/(1+t^2), everything else as in the file. Each choice must be REJECTED by the exact admission path
(versioned verifier and original master verifier) with exactly ONE conflict, the named pair: the diagnostic
--all-conflicts mode of the versioned verifier must list exactly one overlapping pair and no wall violation.
Usage (from retro/): python controls/control_d_sac17_v1.py -> controls/control_d_result_v1.json
"""
import hashlib, json, os, subprocess, sys, time
from fractions import Fraction as F

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAC = os.path.join(HERE, 'inputs', 'SAC17_POSES.json')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def run(args):
    p = subprocess.run([sys.executable] + args, capture_output=True, text=True)
    return p.returncode, json.loads(p.stdout)


def main():
    t0 = time.process_time()
    d = json.load(open(SAC))
    rows, ok_all = [], True
    for label, t, expect in (('square 15 at -2 atan(1/50000)', F(-1, 50000), [7, 15]), ('square 15 at +2 atan(1/50000)', F(1, 50000), [3, 15])):
        c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
        cand = {'L': d['L'], 'squares': [dict(q) for q in d['squares']]}
        cand['squares'][15]['cos'], cand['squares'][15]['sin'] = str(c), str(s)
        p = os.path.join(HERE, 'controls', f"control_d_sac17_choice_{'minus' if t < 0 else 'plus'}.json")
        with open(p, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(cand, f, indent=1)
        r1, o1 = run([os.path.join(HERE, 'verify_rational_packing_n_v1.py'), p])
        r2, o2 = run([os.path.join(HERE, 'verify_rational_packing_n_v1.py'), p, '--all-conflicts'])
        r3, o3 = run([os.path.join(HERE, 'inputs', 'verify_rational_packing.py'), p])
        pairs = [q['pair'] for q in o2['overlapping_pairs']]
        ok = (r1 == 1 and o1['geometry'] == 'FAIL' and o1.get('pair') == expect and r3 == 1 and o3.get('pair') == expect
              and o2['geometry'] == 'FAIL' and pairs == [expect] and o2['n_wall_violations'] == 0)
        ok_all = ok_all and ok
        rows.append({'choice': label, 'half_angle_tangent': str(t), 'file': os.path.relpath(p, HERE).replace(os.sep, '/'), 'sha256': sha(p),
                     'versioned_verifier': {'exit': r1, 'geometry': o1['geometry'], 'reason': o1.get('reason'), 'pair': o1.get('pair'), 'gap': o1.get('best_separating_gap')},
                     'original_verifier': {'exit': r3, 'geometry': o3['geometry'], 'reason': o3.get('reason'), 'pair': o3.get('pair')},
                     'all_conflicts': {'overlapping_pairs': o2['overlapping_pairs'], 'n_wall_violations': o2['n_wall_violations']},
                     'expected_single_conflict': expect, 'ok': ok})
    res = {'control': 'd (SAC17 is not a packing and never a seed)', 'tool': 'controls/control_d_sac17_v1.py',
           'sac17': 'origin/main 5b7ff746 research/master/shared-angle-20260924/SAC17_POSES.json', 'sac17_sha256': sha(SAC),
           'L': d['L'], 'note': 'L = 11689/2500 = V > U; even a feasible pose choice would compare greater than U.',
           'rows': rows, 'PASS': ok_all, 'cpu_seconds_parent': time.process_time() - t0}
    with open(os.path.join(HERE, 'controls', 'control_d_result_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
    print(json.dumps({'PASS': ok_all, 'rows': [(r['choice'], r['versioned_verifier']['pair'], [q['pair'] for q in r['all_conflicts']['overlapping_pairs']]) for r in rows]}))
    return 0 if ok_all else 1


if __name__ == '__main__':
    sys.exit(main())
