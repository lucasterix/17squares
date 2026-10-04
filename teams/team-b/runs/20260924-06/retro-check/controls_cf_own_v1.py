"""retro-check item 2, controls (c) and (f) re-executed (non-author).

(c) typed E1: re-run the K-checker teams/team-b/runs/20260923-01/rti/kfield.py read-only (bytecode writing disabled):
    check_e1_exact(), the reference polynomial (inputs_git/reference_U.json) at L_E1 in K, the isolating interval;
    the archived decimal E1 (archive/legacy_workspace/candidate_data.json) written here as a rational-format input
    and passed to the MASTER verifier (inputs_git) must be INPUT_REJECTED (exit 2). Compared with retro's stored result.
(f) Q(sqrt2) at n = 10: own exact check (own_exact_v1.py) of retro's control_f exact files against 3 + (1/2) sqrt 2;
    and one n = 10 start (grid seed 1002 start 1) replayed with the pinned runner into control_f_own_replay/.
usage (from retro-check/): python controls_cf_own_v1.py -> controls_cf_own_result_v1.json
"""
import json
import os
import subprocess
import sys
from fractions import Fraction as F

sys.dont_write_bytecode = True
import own_exact_v1 as ox  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
RETRO = os.path.normpath(os.path.join(HERE, '..', 'retro'))
RTI = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260923-01', 'rti')


def part_c():
    sys.path.insert(0, RTI)
    import kfield  # noqa: E402
    L, contacts = kfield.check_e1_exact(verbose=False)
    ref = json.load(open(os.path.join(HERE, 'inputs_git', 'reference_U.json'), encoding='utf-8'))
    val = kfield.K.const(0)
    for c in ref['coefficients_descending']:
        val = val * L + F(c)
    lo, hi = (F(x) for x in ref['isolating_interval'])
    inside = (L - lo).sign() > 0 and (hi - L).sign() > 0
    arch = json.load(open(os.path.join(ROOT, 'archive', 'legacy_workspace', 'candidate_data.json'), encoding='utf-8'))
    p = os.path.join(HERE, 'control_c_own_e1_decimal_input.json')
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'L': str(arch['L']), 'squares': [{k: str(q[k]) for k in ('x', 'y', 'cos', 'sin')} for q in arch['squares']]}, f)
    m = subprocess.run([sys.executable, os.path.join(HERE, 'inputs_git', 'verify_rational_packing.py'), p], capture_output=True, text=True)
    mj = json.loads(m.stdout)
    try:
        ox.check(json.load(open(p, encoding='utf-8')), 17)
        own = 'accepted?!'
    except ox.Rejected as e:
        own = 'INPUT_REJECTED: ' + str(e)
    stored = json.load(open(os.path.join(RETRO, 'controls', 'control_c_result_v1.json'), encoding='utf-8'))
    same_contacts = [list(c) for c in contacts] == stored['contacts']
    ok = val.is_zero() and inside and m.returncode == 2 and mj['geometry'] == 'INPUT_REJECTED' and own.startswith('INPUT_REJECTED') and same_contacts
    return {'e1_admissible_in_K': True, 'n_contact_pairs': len(contacts), 'contacts_equal_retro_stored': same_contacts, 'L_E1_float': float(L),
            'poly_at_L_E1_zero': val.is_zero(), 'L_E1_in_isolating_interval': inside, 'master_verifier_exit_on_decimal_E1': m.returncode,
            'master_geometry': mj['geometry'], 'own_checker_on_decimal_E1': own, 'ok': ok}


def part_f():
    rows = []
    ok = True
    q = (F(3), F(1, 2))
    for name, want_feas, want_cmp in (('n10_best_raw_exact.json', True, 'greater'), ('n10_best_dil_exact.json', True, 'greater'),
                                      ('n10_synthetic_below_s10_raw_exact.json', False, 'less'),
                                      ('n10_synthetic_below_s10_dil_exact.json', True, 'greater')):
        cfg = json.load(open(os.path.join(RETRO, 'controls', 'control_f_exact', name), encoding='utf-8'))
        r = ox.check(cfg, 10)
        c = ox.cmp_q2(r['L'], *q)
        good = r['feasible'] == want_feas and c == want_cmp
        ok &= good
        rows.append({'file': name, 'L': str(r['L']), 'own_feasible': r['feasible'], 'walls': len(r['wall_violations']), 'conflicts': len(r['conflicts']),
                     'own_cmp_3_plus_half_sqrt2': c, 'expected': [want_feas, want_cmp], 'ok': good})
    # synthetic float side 3 + 1/sqrt2 - 1e-12 check: its exact L is below s(10) and the geometry fails -> not a HIT
    od = os.path.join(HERE, 'control_f_own_replay')
    if os.path.exists(os.path.join(od, 'starts.jsonl')):
        raise SystemExit('control_f_own_replay exists; remove it to rerun')
    cmd = ['node', os.path.join(RETRO, 'retro_search_v1.js'), '--n', '10', '--seed', '1002', '--family', 'grid', '--first', '1', '--starts', '1',
           '--L0', '3.7568', '--polishBelow', '3.8', '--slpBelow', '3.8', '--retainThr', '3.7071067811865475', '--out', od, '--quiet']
    subprocess.run(cmd, capture_output=True, check=True, timeout=900)
    new = json.loads(open(os.path.join(od, 'starts.jsonl'), encoding='utf-8').readline())
    old = [json.loads(x) for x in open(os.path.join(RETRO, 'controls', 'control_f_runs', 'grid', 'starts.jsonl'), encoding='utf-8')]
    old = [x for x in old if x['start'] == 1][0]
    st = lambda d: {k: v for k, v in d.items() if k not in ('ms', 'cpu_ms')}
    rep_ok = st(new) == st(old) and abs(new['L_slp'] - (3 + 2 ** 0.5 / 2)) < 1e-9
    ok &= rep_ok
    return {'exact_rows': rows, 'replay_grid_1002_k1_identical_and_at_s10': rep_ok, 'replay_L_slp': new['L_slp'], 'ok': ok}


def main():
    res = {'check': 'retro-check controls (c) and (f) re-executed', 'c': part_c(), 'f': part_f()}
    res['ALL_OK'] = res['c']['ok'] and res['f']['ok']
    with open(os.path.join(HERE, 'controls_cf_own_result_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
