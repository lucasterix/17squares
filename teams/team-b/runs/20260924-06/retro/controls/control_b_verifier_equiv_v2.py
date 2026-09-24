"""retro control (b), rerun for verifier v2: equivalence log, version control_b_verifier_equiv_v2 (= v1 script with the
versioned copy verify_rational_packing_n_v2.py, plus rat:P/Q tests and the control-(f) synthetic record through
exact_admit_n_v2.py).

For every n = 17 input below, runs the ORIGINAL master verifier (inputs/verify_rational_packing.py, sha256
f81c4eab...904a = origin/main research/master/open-search-20260923/verify_rational_packing.py) and the versioned
copy verify_rational_packing_n_v1.py with default arguments (n = 17, reference U), each with and without
--require-improvement, and requires byte-identical stdout and identical exit codes. Then n-generic checks of
the copy: trivial grid packings at n = 28 (L = 6) and n = 10 (L = 4) compared with the Q(sqrt 2) thresholds
3 + 2 sqrt 2 and 3 + sqrt 2 / 2, and exact unit tests of compare_q2 around both thresholds.
Usage (from retro/): python controls/control_b_verifier_equiv_v2.py  -> controls/control_b_result_v2.json
"""
import hashlib, importlib.util, json, os, subprocess, sys, time
from fractions import Fraction as F

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
ORIG = os.path.join(HERE, 'inputs', 'verify_rational_packing.py')
NEW = os.path.join(HERE, 'verify_rational_packing_n_v2.py')
TB = os.path.join(REPO, 'teams', 'team-b', 'runs')
CASES = [
    ('E1V (master control at V)', os.path.join(HERE, 'inputs', 'control_packing_at_V.json')),
    ('cons-free B1_insert46 (U level)', os.path.join(TB, '20260923-01', 'cons-free', 'exact', 'B1_insert46_exact.json')),
    ('cons-free B1_uniform8 (4.6776483)', os.path.join(TB, '20260923-01', 'cons-free', 'exact', 'B1_uniform8_exact.json')),
    ('cons-free B2_F3 (4.6785748)', os.path.join(TB, '20260923-01', 'cons-free', 'exact', 'B2_F3_exact.json')),
    ('cons-free F4 (4.6789264)', os.path.join(TB, '20260923-01', 'cons-free', 'exact', 'F4_exact.json')),
    ('cons-lpx SA_ref_4p69035594 (Hamalainen level)', os.path.join(TB, '20260923-01', 'cons-lpx', 'exact', 'SA_ref_4p69035594.exact.json')),
    ('SAC17 file as committed (not a packing; two conflicts)', os.path.join(HERE, 'inputs', 'SAC17_POSES.json')),
    ('synthetic float-format input (must be INPUT_REJECTED)', os.path.join(HERE, 'controls', 'control_b_float_input.json')),
]


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def run(args):
    p = subprocess.run([sys.executable] + args, capture_output=True)
    return p.returncode, p.stdout


def grid_packing(n, side, cols):
    sq = []
    for k in range(n):
        r, c = divmod(k, cols)
        sq.append({'x': str(F(2 * c + 1, 2)), 'y': str(F(2 * r + 1, 2)), 'cos': '1', 'sin': '0'})
    return {'L': str(side), 'squares': sq}


def main():
    t0 = time.process_time()
    fl = os.path.join(HERE, 'controls', 'control_b_float_input.json')
    with open(fl, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'L': '4.9', 'squares': [{'x': '0.5', 'y': '0.5', 'cos': '1', 'sin': '0'}] * 17}, f)
    rows, ok_all = [], True
    for name, path in CASES:
        for req in (False, True):
            extra = ['--require-improvement'] if req else []
            ro, so = run([ORIG, path] + extra)
            rn, sn = run([NEW, path] + extra)
            same = (ro == rn and so == sn)
            ok_all = ok_all and same
            try:
                o = json.loads(so)
            except Exception:
                o = {}
            rows.append({'case': name, 'input': os.path.relpath(path, REPO).replace(os.sep, '/'), 'input_sha256': sha(path),
                         'require_improvement': req, 'exit_original': ro, 'exit_versioned': rn, 'stdout_identical': so == sn,
                         'stdout_sha256': hashlib.sha256(so).hexdigest(), 'geometry': o.get('geometry'),
                         'comparison_to_reference_U': o.get('comparison_to_reference_U'), 'L': o.get('L'),
                         'fail_reason': o.get('reason'), 'fail_pair': o.get('pair'), 'error': o.get('error')})
    # n-generic checks of the copy
    gen = []
    for n, side, cols, ref, expect in ((28, 6, 6, 'q2:3,2', 'greater'), (10, 4, 4, 'q2:3,1/2', 'greater'),
                                       (29, 6, 6, 'rat:593434180499654/100000000000000', 'greater'), (29, 6, 6, 'rat:6', 'equal'), (29, 6, 6, 'rat:601/100', 'less')):
        p = os.path.join(HERE, 'controls', f'control_b2_grid_n{n}.json')
        with open(p, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(grid_packing(n, side, cols), f, indent=1)
        r0, s0 = run([NEW, p, '--n', str(n), '--reference', ref])
        r1, s1 = run([NEW, p, '--n', str(n), '--reference', ref, '--require-improvement'])
        r2, s2 = run([NEW, p])  # default n = 17 must reject the square count
        o0, o2 = json.loads(s0), json.loads(s2)
        good = (r0 == 0 and o0['geometry'] == 'PASS' and o0['comparison_to_reference'] == expect and r1 == (0 if expect == 'less' else 1) and r2 == 2 and o2['geometry'] == 'INPUT_REJECTED')
        ok_all = ok_all and good
        gen.append({'n': n, 'L': side, 'reference': ref, 'geometry': o0['geometry'], 'comparison': o0['comparison_to_reference'], 'exit': r0,
                    'exit_require_improvement': r1, 'exit_default_n17': r2, 'default_n17_error': o2.get('error'), 'ok': good})
    spec = importlib.util.spec_from_file_location('vn', NEW)
    vn = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(vn)
    unit = []
    for L, A, B, expect in ((F(5828427124746190, 10**15), 3, 2, 'less'), (F(5828427124746191, 10**15), 3, 2, 'greater'),
                            (F(3707106781186547, 10**15), 3, F(1, 2), 'less'), (F(3707106781186548, 10**15), 3, F(1, 2), 'greater'),
                            (F(2), 3, 2, 'less'), (F(582444461667405, 10**14), 3, 2, 'less')):
        got = vn.compare_q2(L, F(A), F(B))
        unit.append({'L': str(L), 'A': str(A), 'B': str(B), 'expected': expect, 'got': got, 'ok': got == expect})
        ok_all = ok_all and got == expect
    spec3 = importlib.util.spec_from_file_location('ea2', os.path.join(HERE, 'exact_admit_n_v2.py'))
    ea2 = importlib.util.module_from_spec(spec3)
    spec3.loader.exec_module(ea2)
    outd = os.path.join(HERE, 'controls', 'control_b2_exact')
    os.makedirs(outd, exist_ok=True)
    d2 = ea2.decide(os.path.join(HERE, 'controls', 'control_f_exact', 'n10_synthetic_below_s10.json'), outd, 10, 'q2:3,1/2', 'repaired', None)
    fsyn = {'raw_own_cmp': d2['raw']['own_cmp'], 'raw_own_feasible': d2['raw']['own_feasible'], 'raw_verifier': d2['raw']['verifier']['geometry'],
            'dilated_cmp': d2.get('dilated', {}).get('own_cmp'), 'HIT': d2['HIT']}
    fsyn['ok'] = fsyn['raw_own_cmp'] == 'less' and not fsyn['raw_own_feasible'] and fsyn['raw_verifier'] == 'FAIL' and not fsyn['HIT']
    ok_all = ok_all and fsyn['ok']
    res = {'control': 'b rerun for verifier v2 (versioned n-generic verifier; equivalence at n = 17)', 'tool': 'controls/control_b_verifier_equiv_v2.py',
           'control_f_synthetic_through_exact_admit_n_v2': fsyn,
           'original': os.path.relpath(ORIG, REPO).replace(os.sep, '/'), 'original_sha256': sha(ORIG),
           'original_source': 'origin/main 5b7ff746 research/master/open-search-20260923/verify_rational_packing.py',
           'versioned': 'verify_rational_packing_n_v2.py', 'versioned_sha256': sha(NEW), 'reference_U_sha256': sha(os.path.join(HERE, 'inputs', 'reference_U.json')),
           'n17_cases': rows, 'n17_all_identical': all(r['stdout_identical'] and r['exit_original'] == r['exit_versioned'] for r in rows),
           'n_generic_checks': gen, 'q2_unit_tests': unit, 'PASS': ok_all, 'cpu_seconds_parent_python': time.process_time() - t0}
    with open(os.path.join(HERE, 'controls', 'control_b_result_v2.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
    print(json.dumps({'PASS': ok_all, 'n17_all_identical': res['n17_all_identical'],
                      'summary': [(r['case'][:30], r['require_improvement'], r['exit_original'], r['geometry'], r['comparison_to_reference_U']) for r in rows]}))
    return 0 if ok_all else 1


if __name__ == '__main__':
    sys.exit(main())
