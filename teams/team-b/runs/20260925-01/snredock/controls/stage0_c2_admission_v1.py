"""Stage-0 control (2) and proposal item (b), version stage0_c2_admission_v1.

Exercises the ACTUAL new admission wiring (sn_admit_v1.decide, the function its CLI calls; exact_admit_n_v2 +
verifier v2 + master verifier; Team A's admit_indep_R2.py on exact files):
  E1V-a  the engine itself (node sn_redock_v1.js start, arm 'identity' = reference placement of E1V's six pieces) at
         the preregistered search side 4.675599: must reach rigid zero overlap and be decided SUCCESS (exact side <= V);
  E1V-b  a record built from the exact E1V at L = V (container 4.6756): SUCCESS with own/verifier comparison 'equal';
         the master verifier compares the admitted file 'greater' than U; directly on the exact E1V file the master
         verifier PASSes with 'greater', Team A's checker exits 0 and, with --require-improvement, exits 1;
  W      (NOT a packing, L = 2337/500): its core_v1 energy is > 0, so the normal path stops at the engine gate
         (FAILURE_NO_RIGID_ZERO); forced through the exact path (--force, controls only) it is rejected: the raw exact
         reconstruction lists exactly the ten M2 overlaps and no exact file is admitted at side <= V; directly the
         master verifier FAILs, verifier v2 --all-conflicts lists the ten pairs, Team A's checker exits 1;
  SAC17  both pose choices (L = V; t = -1/50000 -> single conflict (7,15); t = +1/50000 -> (3,15)): energy > 0 ->
         FAILURE_NO_RIGID_ZERO; forced: rejected with exactly the named single conflict, nothing admitted at side <= V;
         directly: master verifier FAIL on the named pair, verifier v2 --all-conflicts the single pair, Team A exit 1.
No forced or synthetic record can be a success; S3 must be false everywhere.
usage: python controls/stage0_c2_admission_v1.py [--out controls/results/c2_admission.json] [--work controls/c2]
"""
import argparse, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import control_common_v1 as K  # noqa: E402
import sn_admit_v1 as A  # noqa: E402
import sn_classify_v1 as C  # noqa: E402

V_STR = '4.6756'
W_STR = '4.674'


def v2_all_conflicts(path):
    return A.all_conflicts(path)


def direct(path, want_pairs=None):
    mv = A.master_verify(path)
    ac = v2_all_conflicts(path)
    ta0 = A.teamA(path, require=False)
    ta1 = A.teamA(path, require=True)
    return {'file': os.path.relpath(path, K.ROOT).replace(os.sep, '/'), 'sha256': K.sha_file(path), 'master_verifier': mv,
            'v2_all_conflicts': ac, 'teamA_exit': ta0['exit'], 'teamA_require_improvement_exit': ta1['exit']}


def record_from_exact(rid, data, L_str, work, note):
    L, rows = C.exact_rows(data)
    exp = K.float_poses_from_exact(rows)
    E = K.core_energy(L_str, [exp], work, rid)[0]
    rec = K.synthetic_record(rid, L_str, exp, E['E_hex'] == '0000000000000000', note)
    rec['best']['E_hex_core_only'] = E['E_hex']
    path = os.path.join(work, f'{rid}_record.json')
    K.dump(path, rec)
    return path, E


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=K.p('controls/results/c2_admission.json'))
    ap.add_argument('--work', default=K.p('controls/c2'))
    a = ap.parse_args()
    t = K.Timer()
    os.makedirs(a.work, exist_ok=True)
    out, checks = {}, {}
    # E1V-a: the engine path
    job = {'id': 'C2-E1V-ENGINE', 'stage': 'stage0-control', 'arm': 'identity', 'index': 0, 'seedA': 3002, 'seedB': 0,
           'seed_source': 'stage0 control c2 (identity arm draws no random numbers)', 'pieces': 'pieces_E1V_v1.json',
           'pieces_sha256': K.sha_file(K.p('pieces_E1V_v1.json')), 'L': K.SEARCH_L,
           'caps': {'max_evals': 2000, 'max_steps': 5, 'max_local_iter': 200}}
    jp, rp = os.path.join(a.work, 'e1v_engine_job.json'), os.path.join(a.work, 'e1v_engine_record.json')
    K.dump(jp, job)
    K.node([K.p('sn_redock_v1.js'), 'start', jp, rp])
    d = A.decide(rp, os.path.join(a.work, 'adm_e1v_engine'))
    out['E1V_engine'] = {k: d.get(k) for k in ('decision', 'L_exact', 'S3', 'S4', 'rigid_gate', 'master_verifier')}
    checks['E1V_engine_SUCCESS_side_le_V'] = d['decision'] == 'SUCCESS' and d['L_exact_le_V'] and not d['S3'] and not d['S4']
    checks['E1V_engine_master_greater_than_U'] = d['master_verifier']['comparison_to_reference_U'] == 'greater'
    # E1V-b: exact E1V at V
    e1v = K.load_pinned('inputs/e1_rational_at_V.json')
    rp2, E2 = record_from_exact('C2-E1V-AT-V', e1v, V_STR, a.work, 'E1V exact -> doubles at L = V')
    d2 = A.decide(rp2, os.path.join(a.work, 'adm_e1v_at_V'))
    ea = d2.get('exact_admit_V', {})
    key, r = A.feasible_file(ea) if ea else (None, None)
    out['E1V_at_V'] = {'decision': d2['decision'], 'L_exact': d2.get('L_exact'), 'own_cmp': r and r['own_cmp'],
                       'master_verifier': d2.get('master_verifier'), 'energy_hex': E2['E_hex']}
    checks['E1V_at_V_SUCCESS_equal'] = d2['decision'] == 'SUCCESS' and r is not None and r['own_cmp'] == 'equal' and r['verifier_comparison'] == 'equal'
    checks['E1V_at_V_master_greater'] = (d2.get('master_verifier') or {}).get('comparison_to_reference_U') == 'greater'
    de = direct(K.p('inputs/e1_rational_at_V.json'))
    out['E1V_direct'] = de
    checks['E1V_direct_master_PASS_greater'] = de['master_verifier']['geometry'] == 'PASS' and de['master_verifier']['comparison_to_reference_U'] == 'greater'
    checks['E1V_direct_teamA'] = de['teamA_exit'] == 0 and de['teamA_require_improvement_exit'] == 1
    # W
    w = K.load_pinned('inputs/WITNESS_SIMPLE.json')
    rpw, Ew = record_from_exact('C2-W', w, W_STR, a.work, 'W exact (NOT a packing) -> doubles at L = 2337/500')
    dw = A.decide(rpw, os.path.join(a.work, 'adm_W'))
    dwf = A.decide(rpw, os.path.join(a.work, 'adm_W_forced'), force=True, diagnose=True)
    dwd = direct(K.p('inputs/WITNESS_SIMPLE.json'))
    out['W'] = {'energy_hex': Ew['E_hex'], 'normal': dw['decision'], 'forced': dwf['decision'], 'forced_raw_conflicts': dwf.get('raw_all_conflicts'),
                'forced_L_exact': dwf.get('L_exact'), 'direct': dwd}
    checks['W_gate_rejects'] = dw['decision'] == 'FAILURE_NO_RIGID_ZERO'
    checks['W_forced_rejected_ten_overlaps'] = (dwf['decision'].startswith('CONTROL_FORCED_REJECTED_') and
                                               sorted((dwf.get('raw_all_conflicts') or {}).get('overlapping_pairs', [])) == K.W_OVERLAPS and
                                               not dwf.get('L_exact_le_V', False) and not dwf['S3'])
    checks['W_direct_rejected'] = (dwd['master_verifier']['geometry'] == 'FAIL' and sorted(dwd['v2_all_conflicts']['overlapping_pairs']) == K.W_OVERLAPS
                                   and dwd['v2_all_conflicts']['n_wall_violations'] == 0 and dwd['teamA_exit'] == 1)
    # SAC17
    for tag, fname, pair in (('minus', 'inputs/sac17_choice_minus.json', [7, 15]), ('plus', 'inputs/sac17_choice_plus.json', [3, 15])):
        sac = K.load_pinned(fname)
        rps, Es = record_from_exact(f'C2-SAC17-{tag}', sac, V_STR, a.work, f'SAC17 pose choice {tag} (NOT a packing) -> doubles at L = V')
        ds = A.decide(rps, os.path.join(a.work, f'adm_sac17_{tag}'))
        dsf = A.decide(rps, os.path.join(a.work, f'adm_sac17_{tag}_forced'), force=True, diagnose=True)
        dsd = direct(K.p(fname))
        out[f'SAC17_{tag}'] = {'energy_hex': Es['E_hex'], 'normal': ds['decision'], 'forced': dsf['decision'],
                               'forced_raw_conflicts': dsf.get('raw_all_conflicts'), 'forced_L_exact': dsf.get('L_exact'), 'direct': dsd}
        checks[f'SAC17_{tag}_gate_rejects'] = ds['decision'] == 'FAILURE_NO_RIGID_ZERO'
        checks[f'SAC17_{tag}_forced_single_conflict'] = (dsf['decision'].startswith('CONTROL_FORCED_REJECTED_') and
                                                         (dsf.get('raw_all_conflicts') or {}).get('overlapping_pairs') == [pair] and
                                                         (dsf.get('raw_all_conflicts') or {}).get('n_wall_violations') == 0 and
                                                         not dsf.get('L_exact_le_V', False) and not dsf['S3'])
        checks[f'SAC17_{tag}_direct'] = (dsd['master_verifier']['geometry'] == 'FAIL' and dsd['master_verifier']['pair'] == pair and
                                         dsd['v2_all_conflicts']['overlapping_pairs'] == [pair] and dsd['teamA_exit'] == 1)
    res = {'control': '(2)/(b) admission wiring: E1V passes at side <= V; W and both SAC17 choices rejected through the new path',
           'tool': 'controls/stage0_c2_admission_v1.py', 'results': out, 'checks': checks, 'PASS': all(checks.values()), 'cost': t.done(),
           'scope': 'wiring control on known objects; no new packing, bound or class statement'}
    K.write_result(a.out, res)
    print({'PASS': res['PASS'], 'checks': checks})
    return 0 if res['PASS'] else 1


if __name__ == '__main__':
    sys.exit(main())
