"""SN-REDOCK preregistration writer, version make_prereg_v1.

Writes prereg.json (write-once; refuses to overwrite) and prereg.sha256 BEFORE any stage CPU.  Every executable and
input the pilot uses is pinned by path + sha256 (+ full source commit for copied inputs; new files of this
directory are pinned by their bytes, their source commit is the spawner's first commit containing them and is
recorded at run time by the controller via read-only git).  The controller refuses to run if any pin differs.
usage: python make_prereg_v1.py
"""
import datetime, hashlib, json, os, platform, subprocess, sys
sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
V = '11689/2500'
SEARCH_L = '4.675599'

NEW_EXEC = ['sn_redock_v1.js', 'sn_classify_v1.py', 'sn_exact_expand_v1.py', 'sn_admit_v1.py', 'winjob_v1.py', 'pilot_controller_v1.py',
            'make_pieces_v1.py', 'fetch_inputs_v1.py', 'make_prereg_v1.py', 'unit_tests_v1.py',
            'controls/control_common_v1.py', 'controls/core_energy_only_v1.js', 'controls/stage0_a_structure_v1.py',
            'controls/stage0_m4_v1.py', 'controls/stage0_c1_rigid_v1.py', 'controls/stage0_c2_admission_v1.py',
            'controls/stage0_c3_retention_v1.py', 'controls/c4_probe_v1.py', 'controls/stage0_c4_verify_v1.py']
NEW_DATA = ['pieces_E1V_v1.json', 'controls/c3_plan_v1.json', 'controls/c4_plan_cap_v1.json', 'controls/c4_plan_kill_v1.json',
            'inputs/INPUTS.json', '.gitattributes', '.gitignore', 'unit_tests/UNIT_TESTS_v1.json']


def sha(p):
    with open(os.path.join(HERE, *p.split('/')), 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def rng_h(a, b):
    return (a * 0x9E3779B1 + b * 0x85EBCA77 + 0x165667B1) % 2 ** 32


def start(sid, arm, stratum, idx, seedA, source, caps):
    return {'id': sid, 'arm': arm, 'stratum': stratum, 'index': idx, 'seedA': seedA, 'seedB': idx, 'seed_source': source,
            'rng_initial_state_h': rng_h(seedA, idx), 'caps': caps}


def main():
    out_p = os.path.join(HERE, 'prereg.json')
    if os.path.exists(out_p):
        raise SystemExit('prereg.json exists; it is never rewritten (write prereg_v2.json with a reason instead)')
    inputs = json.load(open(os.path.join(HERE, 'inputs', 'INPUTS.json')))
    pins = []
    for r in inputs['inputs']:
        path = r['copy']
        if sha(path) != r['sha256']:
            raise SystemExit('input copy changed: ' + path)
        pins.append({'path': path, 'sha256': r['sha256'], 'commit': r['commit'], 'source_path': r['source_path'], 'role': r['role']})
    for p in NEW_EXEC + NEW_DATA:
        pins.append({'path': p, 'sha256': sha(p), 'commit': None, 'source_path': 'teams/team-b/runs/20260925-01/snredock/' + p,
                     'role': 'new in this directory (bytes pinned; source commit = first spawner commit containing them)'})
    ceiling = {'max_evals': 200000, 'max_steps': 200, 'max_local_iter': 1000}
    minimal = {'max_evals': 1, 'max_steps': 0, 'max_local_iter': 1}
    smoke = [start('SMOKE-MIN-000', 'P1', 'smoke-minimal', 0, 2003, 'prereg smoke: seedA 2003 (start-up cost), seedB = index', minimal),
             start('SMOKE-MIN-001', 'P1', 'smoke-minimal', 1, 2003, 'prereg smoke: seedA 2003 (start-up cost), seedB = index', minimal),
             start('SMOKE-ID-000', 'identity', 'smoke-identity', 0, 2004, 'prereg smoke: identity arm (no random draw before the first local minimization)', ceiling)]
    for i in range(5):
        smoke.append(start(f'SMOKE-P1-{i:03d}', 'P1', 'smoke-P1', i, 2001, 'prereg smoke: seedA 2001 (P1-type), seedB = index', ceiling))
        smoke.append(start(f'SMOKE-P2-{i:03d}', 'P2', 'smoke-P2', i, 2002, 'prereg smoke: seedA 2002 (P2-type), seedB = index', ceiling))
    stageP = []
    for i in range(100):
        stageP.append(start(f'P1-{i:03d}', 'P1', 'P1', i, 1001, 'prereg stageP: seedA 1001 = P1 mild, seedB = start index', 'FINAL'))
        stageP.append(start(f'P2-{i:03d}', 'P2', 'P2', i, 1002, 'prereg stageP: seedA 1002 = P2 scramble, seedB = start index', 'FINAL'))
    other_seeds = [(3002, 0)] + [(3101 + k, k) for k in range(6)] + [(3200, i) for i in range(6)] + [(3250, i) for i in range(4)]
    hs = [s['rng_initial_state_h'] for s in smoke + stageP] + [rng_h(a, b) for a, b in other_seeds]
    if len(set(hs)) != len(hs):
        raise SystemExit('RNG initial states are not distinct')
    py = '{python}'
    stage0 = [
        {'id': 'a_structure', 'args': [py, 'controls/stage0_a_structure_v1.py'], 'result': 'controls/results/a_structure.json', 'covers': 'proposal (a)'},
        {'id': 'm4', 'args': [py, 'controls/stage0_m4_v1.py'], 'result': 'controls/results/m4.json', 'covers': 'M4 control'},
        {'id': 'c1_rigid', 'args': [py, 'controls/stage0_c1_rigid_v1.py'], 'result': 'controls/results/c1_rigid.json', 'covers': 'integration (1), proposal (c)'},
        {'id': 'c2_admission', 'args': [py, 'controls/stage0_c2_admission_v1.py'], 'result': 'controls/results/c2_admission.json', 'covers': 'integration (2), proposal (b)'},
        {'id': 'c3_run', 'args': [py, 'pilot_controller_v1.py', 'run-test', '--plan', 'controls/c3_plan_v1.json', '--ledger', 'controls/c3/ledger.jsonl',
                                  '--outdir', 'controls/c3/out'], 'result': None, 'covers': 'integration (3), proposal (d): real controller on a test plan'},
        {'id': 'c3_verify', 'args': [py, 'controls/stage0_c3_retention_v1.py'], 'result': 'controls/results/c3_retention.json', 'covers': 'integration (3), proposal (d)'},
        {'id': 'c4_cap', 'args': [py, 'pilot_controller_v1.py', 'run-test', '--plan', 'controls/c4_plan_cap_v1.json', '--ledger', 'controls/c4/ledger_cap.jsonl',
                                  '--outdir', 'controls/c4/cap', '--inject-cap-seconds', '2'], 'result': None, 'covers': 'integration (4): injected tiny cap'},
        {'id': 'c4_kill', 'args': [py, 'pilot_controller_v1.py', 'run-test', '--plan', 'controls/c4_plan_kill_v1.json', '--ledger', 'controls/c4/ledger_kill.jsonl',
                                   '--outdir', 'controls/c4/kill'], 'result': None, 'kill_after_seconds': 4, 'expect_status': 'killed_by_design', 'expect_exit': None,
         'covers': 'integration (4): abrupt termination of a controller keeps its ledger; no orphan'},
        {'id': 'c4_grandchild', 'args': [py, 'controls/c4_probe_v1.py', 'grandchild', '--burn', '1.0', '--out', 'controls/c4/grandchild.json'], 'result': None,
         'covers': 'integration (4): grandchild CPU is in the job accounting'},
        {'id': 'c4_spawn_two', 'args': [py, 'controls/c4_probe_v1.py', 'spawn-two', '--out', 'controls/c4/spawn_two.json'], 'result': None,
         'covers': 'integration (4): at most 3 live processes'},
        {'id': 'c4_verify', 'args': [py, 'controls/stage0_c4_verify_v1.py'], 'result': 'controls/results/c4_bounds.json', 'covers': 'integration (4)'},
    ]
    pr = {
        'schema': 'sn_redock_prereg_v1', 'tool': 'make_prereg_v1.py',
        'written_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'task': 'B-20260923-004 revision 11 (queue revision 28, origin/main 6943f6e7f78beb3605895f4732462cd02a3b83cb); worker snredock part 1',
        'directory': 'teams/team-b/runs/20260925-01/snredock/',
        'written_before_any_stage_cpu': True,
        'environment': {'python': sys.version, 'platform': platform.platform(),
                        'node': subprocess.run(['node', '--version'], capture_output=True, text=True).stdout.strip()},
        'stage_W_authorized': False,
        'stage_W_statement': 'Stage W (the 300-start witness run of the proposal) is NOT authorized. It does not exist in this controller. '
                             'A passed pilot authorizes nothing further; at most one bounded Stage-W RECOMMENDATION may be written, not run; the master decides.',
        'pins': pins,
        'documents': inputs['documents_pinned_not_copied'],
        'P1_P3_repairs': {
            'P1': 'The thresholds are FUNCTIONALITY gates of the new engine on a known answer (E1V pieces at V). They are not power, detection-probability '
                  'or superiority tests; P2 is not compared with the pinned route / CMP1 random-start rate (a different population).',
            'P2': 'Balanced alternating order fixed in advance: P1-000, P2-000, P1-001, P2-001, ..., P1-099, P2-099 (list stageP.starts). '
                  'On any cap the running start is UNRUN_TERMINATED and all later starts are UNRUN (neither success nor failure); at any truncation the '
                  'executed counts of the two strata differ by at most one.',
            'P3': 'Full pins: every executable and input with path + sha256, copied inputs with full source commit (inputs/INPUTS.json); governing '
                  'documents with full commit (documents); M1 ADMISSION.md pinned at 6943f6e7 where it exists; kfield.py is not used (E1 enters only '
                  'through the exact rational E1V).'},
        'M4': 'Rigid group motion does NOT preserve k or the short-neighbour graph (master exact countercheck, k 7 -> 11). The six groups are a '
              'parametrization of the initial pieces only. Every output state is classified afresh from its actual poses: float states by '
              'sn_classify_v1.classify_float (edges exact on the binary values, tilts with margin 1e-9), every exactly admitted file by '
              'classify_exact (k decided exactly, edges |c_i-c_j|^2 < 5/4 exact). No k = 7 statement is applied to any search state.',
        'target': {'V': V, 'search_L': SEARCH_L,
                   'search_L_reason': 'Energy zero is reached on boundary-touching states; the established rational reconstruction may dilate by '
                                      'k <= 1 + 1e-12. Searching in the container 4.675599 = V - 1e-6 lets such a state be admitted at exact side <= V. '
                                      'E1V itself fits (float bounding box 4.675585; exact wall slack 7.48e-6 at V).'},
        'pieces': {'path': 'pieces_E1V_v1.json', 'sha256': sha('pieces_E1V_v1.json'),
                   'groups': [[0, 3, 4, 5, 7, 8, 13], [1], [2, 6, 9, 15], [10], [11, 12, 16], [14]],
                   'source': 'E1V exact (532630f1...:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json)'},
        'parametrization': 'per group (X, Y, phi) and D4 element d (r = d & 3 quarter turns, f = d >> 2 reflection y -> -y first): '
                           'centre_i = (X, Y) + Rot(phi) M(d) o_i, theta_i = phi + (-1)^f theta_i^0; energy = core_v1 energy(expanded poses, L) '
                           '(sn_redock_v1.js header).',
        'perturbations': {
            'P1_mild': 'per group: phi = U[-0.05, 0.05] rad, (X, Y) = centroid + U[-0.05, 0.05]^2, d = identity; draw order per group: dphi, dx, dy',
            'P2_scramble': 'per group: (X, Y) = U[0, L]^2 (centroid uniform in the container), phi = U[0, pi/2), d uniform on the 8 D4 elements',
            'rng': 'core_v1 makeRng(seedA, seedB) (xoshiro128** seeded by splitmix32); all draws of a start come from this one stream'},
        'engine_constants': {'basin_hopping': 'moves: kick 0.5 (scale 10^U[-4,-1] on phi, X, Y of one group), D4 flip 0.2 (reflection parity toggled, '
                                              'random quarter turn), exchange of two group centroids 0.15, re-seat one group at a uniform point of '
                                              '[0.5, L-0.5]^2 with phi U[0, pi/2) 0.15; accept if lower energy, else with probability 0.05; best state kept',
                             'lbfgs': 'memory 8, Armijo 1e-4 with 40 halvings, first step length <= 0.05, stall 30, Etol = 0',
                             'stop': 'best energy exactly 0 (zero_overlap), or max_evals, or max_steps',
                             'not_in_pilot': 'rigid bisection upward and full-DOF polish (Stage-W items of the proposal) are not implemented or run'},
        'success_per_start': 'SUCCESS iff the engine record has rigid_zero_overlap (core_v1 energy exactly 0 at search_L, bit-equal on a fresh kernel) AND '
                             'sn_admit_v1 decides SUCCESS: exact_admit_n_v2 (rat:11689/2500) exactly feasible file with own check and verifier v2 agreeing, '
                             'master verifier geometry PASS on the same file, exact side <= V. A zero float energy or small residual alone is never success. '
                             'Forced (control) or synthetic records are never counted.',
        'duplicate_rule': 'Distinct-success count: a SUCCESS is a packing duplicate if its best expanded poses match an earlier SUCCESS of the same stage '
                          '(ledger order) label-free under one of the 8 container symmetries with |dx|,|dy| <= 1e-3 and frame angle modulo pi/2 within 1e-3 rad; '
                          'ambiguous matches count as duplicates (sn_classify_v1.same_packing). D4 elements and continuous rotations that describe the '
                          'same squares give the same poses, so they cannot create a distinct success. A start whose expanded INITIAL poses equal an '
                          'earlier start label-wise within 1e-9 (angles mod pi/2) is duplicate_start and counts once. The functionality gate counts '
                          'successful preregistered starts (each at most once, duplicate_start excluded); the distinct count is reported beside it.',
        'thresholds': {'P1': 80, 'P2': 10, 'out_of': 100,
                       'gate_rule': 'PASS if successes >= threshold; FAIL if successes + unrun < threshold; otherwise INCOMPLETE. Functionality only.',
                       'unchanged_from_proposal': True},
        'budgets': {'stage0_cpu_s': 600.0, 'smoke_cpu_s': 600.0, 'stageP_cpu_s': 1800.0, 'total_cpu_s': 3000.0, 'elapsed_s': 3600.0, 'max_processes': 3,
                    'measured_separately': ['CPU = job accounting of all task processes and descendants + controller process CPU',
                                            'summed per-start wall time (engine + admission task wall)', 'elapsed controller time (summed invocations)']},
        'stage0': {'tasks': stage0, 'criteria': {
            'energy': 'bit equality (identical IEEE-754 bits) of engine energy with and without gradient and of unchanged core_v1 alone in a separate '
                      'process on the exported expanded poses, 20 rigid poses; no tolerance',
            'geometry': 'float expansion within 1e-12 of the exact expansion (centres, frame angle mod pi/2); internal geometry exact',
            'cap_overshoot_bound_s': 1.0}},
        'smoke': {'starts': smoke, 'ceiling_ids': [s['id'] for s in smoke if s['stratum'] in ('smoke-P1', 'smoke-P2')],
                  'minimal_ids': ['SMOKE-MIN-000', 'SMOKE-MIN-001'], 'admission_cost_record': 'SMOKE-ID-000 (admitted 3 extra times)',
                  'purpose': 'COST ONLY: CPU per energy evaluation, per-start start-up CPU, admission CPU. Smoke outcomes are never used.'},
        'final_limits_rule': {'n_starts': 200, 'max_evals_ceiling': 200000, 'max_steps_ceiling': 200, 'max_local_iter': 1000,
                              'admission_factor': 2.0, 'use_fraction': 0.9, 'elapsed_fraction': 0.9, 'min_evals_to_run': 1000,
                              'formula': 'c_eval = (sum engine CPU of the 10 ceiling smoke starts) / (sum of their evaluations); c_start = max CPU of the 2 '
                                         'minimal starts; c_adm = 2 x max CPU of the 3 fixed admissions of SMOKE-ID-000; B_P = min(1800, 3000 - CPU used '
                                         'so far, 0.9 x (3600 - elapsed so far)); b = (0.9 B_P - 200 (c_start + c_adm)) / 200; max_evals = min(200000, '
                                         'floor(b / c_eval)); max_steps = 200 if max_evals = 200000 else max(1, floor(200 max_evals / 200000)); '
                                         'max_local_iter = 1000; Stage P runs only if max_evals >= 1000.',
                              'ceiling_reason': 'the ceilings are the proposal\'s Stage-W per-start caps (200 steps, 2e5 evaluations), so Stage P tests the '
                                                'engine at the effort a later W would use; the smoke can only lower them',
                              'frozen_in': 'prereg_final_limits.json (+ .sha256, ledger event final_limits_frozen) before any Stage-P CPU'},
        'stageP': {'starts': stageP, 'order': 'balanced alternating P1, P2 (as listed)', 'thresholds': {'P1': 80, 'P2': 10},
                   'pieces': "E1V's own six components", 'search_L': SEARCH_L, 'admission_reference': 'rat:' + V},
        'stop_rules': {
            'S1': 'any Stage-0 control fails (PASS false, wrong exit/status, missing result, or the Stage-0 cap): stop; no smoke, no Stage P; repair only '
                  'as a new versioned file with prereg_v2.json and a new non-author check',
            'S2': 'P1 or P2 FAIL under the gate rule: record "no demonstrated re-docking functionality"; Stage W is not run (not authorized in any case)',
            'S3': 'any exact L < U (exactly feasible file; master verifier less and --require-improvement exit 0; Team A admit_indep_R2.py '
                  '--require-improvement exit 0): stop all CPU at once, preserve every byte, deliver the admission evidence (CONSTRUCTION_RULES_v2 section 4)',
            'S4': 'consistency flag on an exactly admitted packing (side <= 461300/99853; fewer than three tilts > 1/64 at side <= V; max tilt <= 9 degrees '
                  'at side <= V) or disagreement between exact checkers: stop and escalate to the master before any claim',
            'S5': 'any budget cap: stop, list unrun starts (neither success nor failure); a truncated stratum is incomplete'},
        'retention': 'CONSTRUCTION_RULES_v2: every raw engine record kept (stages/<stage>/records); FROZEN/ for container side < U or zero-overlap tight '
                     'side < U; NEAR_U/ for side in [U, U+1e-6] or residual in (-1e-9, 0); copies made before any exact repair, write-once; best '
                     'candidate per stratum; failed and unrun starts with seed, seed source and caps in the ledger.',
        'what_results_mean': 'Functionality of the engine on a known answer only. A pass or failure is no theorem about packings, no lower bound, '
                             'no coverage and no evidence about U or s17.',
    }
    with open(out_p, 'x', encoding='utf-8', newline='\n') as f:
        json.dump(pr, f, indent=1)
        f.write('\n')
    h = sha('prereg.json')
    with open(os.path.join(HERE, 'prereg.sha256'), 'x', encoding='utf-8', newline='\n') as f:
        f.write(h + '  prereg.json\n')
    print(json.dumps({'prereg.json': h, 'pins': len(pins), 'stageP_starts': len(stageP), 'smoke_starts': len(smoke)}))


if __name__ == '__main__':
    main()
