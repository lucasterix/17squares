"""Integrity and consistency of accepted review records, not a proof audit."""
import hashlib
import json
from fractions import Fraction


PACKAGES = ('wp-master-audit-20260923', 'fifteen-review-20260923',
            'state-review-20260923', 'h16-c14-review-20260923',
            'new-routes-20260924', 'literature-review-20260924',
            'update-review-20260924', 'progress-review-20260924',
            'progress-review-20260924-late', 'status-review-20260924-r10',
            'h16w-admission-20260924', 'si20-admission-20260924')


def verify_records(root):
    def read(path):
        return json.loads((root / path).read_text())

    def digest(path):
        return hashlib.sha256((root / path).read_bytes()).hexdigest()

    for name in PACKAGES:
        base = 'research/master/' + name + '/'
        for row in read(base + 'MANIFEST.json')['files']:
            assert digest(row['path']) == row['sha256'], row['path']
        prov = read(base + 'PROVENANCE.json')
        for row in prov['files'] + prov.get('certificates', []):
            assert digest(row['path']) == row['sha256'], row['path']

    wp = 'research/master/wp-master-audit-20260923/'
    p = read(wp + 'master_producer_replay.json')
    a = read(wp + 'master_independent_replay.json')
    assert p['status'] == a['verdict'] == 'VERIFIED'
    assert p['exit_code'] == a['exit_code'] == 0
    assert p['verifier_sha256'] == digest(wp + 'inputs/producer/wp_verify_v2.py')
    assert a['checker_sha256'] == digest(wp + 'inputs/adversary/wp_adv_check.py')
    cert = digest(wp + 'inputs/producer/WP_L1176_256.txt')
    assert p['certificate_sha256'] == a['cert_sha256'] == cert
    assert p['options']['nsq'] == 17
    assert p['stats']['top_level_tasks'] == p['stats']['tasks_complete'] == 2048
    assert p['stats']['tasks_returned'] == 2048
    assert p['stats']['failures'] == p['stats']['tasks_missing'] == 0
    assert a['top_tasks'] == a['tasks_done'] == 864 and a['resumed'] == 0
    assert a['duplicates'] == 0 and a['volume_done_equals_domain'] is True
    comparisons = read(wp + 'RELEASE_COMPARISON.json')
    assert len(comparisons) == 6
    for row in comparisons:
        assert row['byte_identical'] is True
        assert row['sha256'] == digest(row['frozen_path'])

    f15 = 'research/master/fifteen-review-20260923/'
    replay = read(f15 + 'master_replay_X.json')
    classes = ('C0', 'C1c', 'C2c', 'C3', 'C1i', 'C1f', 'C2i', 'C2f', 'SW')
    assert set(replay['classes']) == {f'{c}:r{r}' for c in classes for r in range(4)}
    assert replay['mode'] == 'X' and replay['scale'] == '3937/4000'
    assert replay['sc1'] is False and replay['pass'] is True
    assert replay['total'] == dict(pairs=20844, farkas=755924, empty=128, sc1=0, err=0)
    for key, row in replay['classes'].items():
        assert row['ok'] is True and row['coverage'] is True
        assert row['n_err'] == 0 and row['errors'] == []
        filename = key.replace(':', '_') + '.jsonl.gz'
        assert row['file_sha256_gz'] == digest(f15 + 'inputs/certs/' + filename)
    tamper = (root / f15 / 'master_tamper.txt').read_text()
    assert tamper.count('OK ') == 15 and 'BAD' not in tamper
    assert tamper.rstrip().endswith('TAMPER PASS')

    state = 'research/master/state-review-20260923/'
    candidates = read(state + 'master_candidates_replay.json')
    assert candidates['status'] == '49_FEASIBLE_ALL_STRICTLY_ABOVE_U'
    assert len(candidates['records']) == 49
    for name, sha in candidates['pins'].items():
        assert digest('research/master/open-search-20260923/' + name) == sha
    for row in candidates['records']:
        assert row['sha256'] == digest(state + row['path'])
        assert row['geometry'] == 'PASS' and row['comparison_to_U'] == 'greater'
        assert row['pairs_checked'] == 136 and row['vertices_checked'] == 68
    registry = read('control/claims.json')
    assert registry['global_lower_bound'] == '23099/5000'
    assert registry['global_lower_bound_strict'] is True
    assert registry['global_optimality_proved'] is False
    claims = {c['id']: c for c in registry['claims']}
    for name in ('WP147', 'F15', 'CM9', 'RC1', 'H16-R3', 'C14-FOUND', 'C14-O20-POINT', 'EXT461', 'EXT46198'):
        assert claims[name]['status'] == 'accepted-master-audited'
    # A new unrestricted bound requires its own complete new-domain evidence.
    # This checks recorded execution integrity; it does not rerun the sweeps.
    admitted = 'research/master/collective-charge-20260925/'
    for row in read(admitted + 'MANIFEST.json')['files']:
        assert digest(row['path']) == row['sha256'], row['path']
    for row in read(admitted + 'PROVENANCE.json')['copies']:
        assert digest(admitted + row['copy']) == row['sha256'], row['copy']
    new_replay = read(admitted + 'RECONCILIATION_REPLAY.json')
    assert new_replay['overall'] == 'ALL_PASS'
    assert all(v['pass'] is True for k, v in new_replay.items() if k != 'overall')
    assert new_replay == read(admitted + 'inputs/a/reconcile46198/reconcile.out.json')
    coverage = new_replay['3_coverage']['detail']
    assert coverage['records'] == coverage['distinct_rows'] == 7853
    assert coverage['n_gaps'] == coverage['n_duplicates'] == coverage['n_malformed'] == 0
    assert new_replay['5_exact_agreement']['detail']['n_mismatches'] == 0
    threshold = new_replay['6_threshold']['detail']
    assert threshold['n_below'] == 0 and threshold['global_min_replay'] == 1000020517
    assert threshold['17*global_min - M'] == 1921433
    assert Fraction(threshold['bound']) == Fraction(23099, 5000)
    assert Fraction(threshold['gain_over_EXT461']) == Fraction(4447, 499265000)
    assert claims['OPT']['status'] == claims['G']['status'] == 'unresolved'
    new = 'research/master/new-routes-20260924/'
    moment = read(new + 'moment_replay.json')
    assert moment['status'] == 'MOMENT_EXACT_PASS'
    assert moment['degree'] == 8 and moment['basis_size'] == 45
    assert Fraction(moment['point_gap']) > Fraction(89, 1000)
    assert Fraction(moment['neighbourhood_radius']) == Fraction(1, 65536)
    assert Fraction(moment['neighbourhood_gap_lower']) > Fraction(21, 1000)
    assert Fraction(moment['E1_upper_sum_gap']) > 0
    assert moment['constant_duplicate_control'] == 'REJECTED'
    assert moment['zero_polynomial_control'] == 'NO_EXCLUSION'
    erosion = read(new + 'robust_erosion_result.json')
    assert erosion['status'] == 'ROBUST_EROSION_PASS'
    assert Fraction(erosion['L']) == Fraction(11689, 2500)
    assert {c['omitted_index'] for c in erosion['cases']} == {0, 4, 5, 8, 13}
    assert len(erosion['cases']) == 5
    for c in erosion['cases']:
        assert set(c['obstacle_indices']) == {0, 3, 4, 5, 7, 8, 13} - {c['omitted_index']}
        assert Fraction(c['rho']) == Fraction(1, 128)
        assert Fraction(c['inner_side']) == Fraction(15, 16)
        assert Fraction(c['near_axis_core_side']) == Fraction(64, 65)
        assert c['capacity'] == sum(s['capacity'] for s in c['strips']) == 10
    lines = read(new + 'line_comparison.json')['cases']
    assert len(lines) == 5
    assert {c['omitted_index'] for c in lines} == {0, 4, 5, 8, 13}
    for c in lines:
        assert Fraction(c['vertical_capacity']) >= 11
        assert Fraction(c['horizontal_capacity']) >= 11
        assert c['erosion_strip_capacity'] == 10
    literature = 'research/master/literature-review-20260924/'
    triage = read(literature + 'EXTERNAL_TRIAGE.json')
    assert triage['status'] == 'LIMITED_PREMISE_TRIAGE_PASS_NOT_FULL_VERIFICATION'
    assert triage['certificate_sha256'] == '0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec'
    assert triage['point_sites'] == 8988 and triage['triple_instances'] == 2008
    assert triage['angle_intervals'] == 7853
    assert triage['signed_quadratic_containment_checks'] == 31412
    assert triage['source_minimum_charge_reverified'] is False
    assert triage['all_centre_coverage_replayed'] is False
    assert triage['full_external_bound_accepted_in_this_repository'] is False
    assert claims['EXT461']['status'] == 'accepted-master-audited'
    external = registry['external_lower_bound_admitted']
    assert external['value'] == '461300/99853' and external['strict'] is True
    assert external['internally_accepted'] is True
    sources = read(literature + 'SOURCES.json')['sources']
    assert len(sources) == 21 and all(s['reading_depth'] for s in sources)
    assert all(s['url'].startswith('https://') for s in sources)
    updates = read('research/master/update-review-20260924/MASTER_CHECKS.json')
    assert updates['status'] == 'EXACT_GEOMETRY_AND_CONDITIONAL_COUNTING_PASS'
    assert len(updates['pack16']) == 9
    for row in updates['pack16']:
        assert row['squares'] == 16 and row['pairs'] == 120
        assert Fraction(row['minimum_wall_margin']) >= 0
        assert Fraction(row['minimum_SAT_gap']) >= 0
        assert row['duplicate_control'] == 'REJECTED'
    assert updates['si20_counting']['triples'] == 1140
    assert updates['si20_counting']['remaining'] == 0
    assert updates['si20_counting']['continuum_certificate_premises_reverified'] is False
    assert updates['global_lower_bound_changed'] is False
    assert claims['H16W105']['status'] == 'accepted-master-audited'
    assert claims['C14-SI20-FULL']['status'] == 'accepted-master-audited'
    assert claims['S2']['status'] == 'accepted-master-audited'
    for team in ('a', 'b'):
        receipt = read('research/master/update-review-20260924/inputs/'+team+'/intake-v7.json')
        assert receipt['source_queue_revision'] == 7
        assert receipt['source_queue_commit'] == 'c5e9ba0011d105e155f7e9f7ac5516bb9ea21ed7'
    progress = 'research/master/progress-review-20260924/'
    latest = read(progress + 'MASTER_CHECKS.json')
    assert latest['status'] == 'RECORDED_EXECUTIONS_RECONCILED'
    assert latest['full_independent_rows'] == latest['full_fresh_python_rows'] == 7853
    assert latest['fresh_js_histogram_rows'] == 7853
    assert latest['all_row_minima_equal'] is True
    assert latest['minimum_units'] == 1000020517
    assert latest['budget_units'] == 16998427356
    assert latest['counting_surplus_units'] == 17 * latest['minimum_units'] - latest['budget_units'] == 1921433
    assert latest['master_fresh_full_geometric_replay'] is False
    assert latest['master_fresh_selected_rows'] == [0, 6237, 7852]
    assert latest['si20_master_full_geometric_replay'] is False
    transfer = read(progress + 'H16W_TRANSFER.json')
    assert transfer['all_identical'] is True and len(transfer['files']) == 20
    for row in transfer['files']:
        assert row['identical'] is True and row['old_sha256'] == row['new_sha256']
    for team in ('a', 'b'):
        receipt = read(progress + 'inputs/' + team + '/intake-v8.json')
        assert receipt['source_queue_revision'] == 8
        assert receipt['source_queue_commit'] == '8aa475bdfee6a1ffa1321e29f94b4032d79f6118'
    latest_status = 'research/master/status-review-20260924-r10/'
    assert claims['RDZB']['status'] == 'candidate-master-integration-pending'
    assert len(read(latest_status + 'inputs/zb-spec.json')['orthants']) == 60
    for team in ('a', 'b'):
        receipt = read(latest_status + 'inputs/' + team + '-intake-v9.json')
        assert receipt['source_queue_revision'] == 9
        assert receipt['source_queue_commit'] == 'e4cc84d4ed4b0d18d21a996f0d9ac5d545bb1078'
    h16w = 'research/master/h16w-admission-20260924/'
    h = read(h16w + 'CHECKS.json')
    assert h['status'] == 'H16W_ADMISSION_RECORDS_AND_RATIONAL_CUTS_PASS'
    assert h['fresh_full_master_replays'] == 2 and h['leaves_each'] == 113923
    assert h['independent_quartic_checks'] == 60864 and h['negative_controls'] == 19
    assert h['certificate_sha256'] == digest(h16w + 'inputs/producer/cert/cert_w1050.json.gz')
    assert claims['H16W105']['dependencies'] == []  # Foundations re-derived, not R3's exclusion.
    si20 = read('research/master/si20-admission-20260924/CHECKS.json')
    assert si20['status'] == 'SI20_COMPLETE_MASTER_ADMISSION_CHECK_PASS'
    assert si20['jobs'] == 34 and si20['records'] == 4854
    assert si20['fresh_master_geometric_leaves'] == 7732624
    assert si20['closed_angle_unions'] == 20 and si20['open_multisets'] == 0
    assert si20['multisets'] == 1140 and si20['fresh_full_geometric_replay_recorded'] is True
    assert claims['C14-SI20-FULL']['dependencies'] == ['C14-FOUND', 'S2']
    # Bind the new SI12 single-type admission without rerunning its geometry.
    si12 = 'research/master/si12-singles-admission-20260927/'
    for name, row in read(si12 + 'MANIFEST.json').items():
        assert digest(si12 + name) == row['sha256'], name
        assert (root / si12 / name).stat().st_size == row['bytes'], name
    provenance12 = read(si12 + 'PROVENANCE.json')
    for row in provenance12['files']:
        assert digest(si12 + row['path']) == row['sha256'], row['path']
    for row in provenance12['inherited_kernel_identity']:
        assert digest(si12 + row['si12_path']) == digest(row['accepted_si20_path']) == row['sha256']
    check12, execution12 = read(si12 + 'CHECKS.json'), read(si12 + 'EXECUTION.json')
    plan12 = read(si12 + 'REPLAY_PLAN.json')
    assert check12['ok'] and execution12['ok'] and execution12['resumed'] is False
    assert execution12['replay_sha256'] == digest(si12 + 'replay.py')
    assert execution12['plan_sha256'] == digest(si12 + 'REPLAY_PLAN.json')
    assert 0 < execution12['child_cpu_seconds'] < plan12['cpu_limit_seconds'] == 90
    assert 0 < execution12['elapsed_seconds'] < plan12['elapsed_limit_seconds'] == 120
    assert all(c['returncode'] == 0 for c in execution12['commands'])
    records12 = [json.loads(line) for line in (root / si12 / 'master_records.jsonl').read_text().splitlines()]
    assert len(records12) == len({(r['job'], r['i']) for r in records12}) == 535
    assert all(r['v'] == 'PASS' for r in records12)
    assert sum(r['n'] for r in records12) == check12['totals']['leaves'] == 16186
    assert len(check12['jobs']) == 14 and all(j['complete_closed_interval'] for j in check12['jobs'])
    assert check12['residual_multisets'] == read(si12 + 'MASTER_CLOSURE.json')['multisets_open'] == 20
    assert claims['C14-SI12-SINGLES']['status'] == 'accepted-master-audited'
    assert claims['C14-SI12-SINGLES']['dependencies'] == ['C14-FOUND', 'S2']
    assert claims['GRID-DEFICIT']['status'] == 'accepted-master-audited'
    # The new admission is conditional geometry, supported by analytic audits.
    # These checks bind the recorded controls; samples do not prove the theorems.
    gdef = 'research/master/gdef-admission-20260927/'
    for name, row in read(gdef + 'MANIFEST.json').items():
        assert digest(gdef + name) == row['sha256'], name
        assert (root / gdef / name).stat().st_size == row['bytes'], name
    for name, row in read(gdef + 'PROVENANCE.json')['source_snapshots'].items():
        assert digest(gdef + 'inputs/' + name) == row['sha256'], name
    assert digest(gdef + 'inputs/DEFICIT_SATURATION.tex') == digest(h16w + 'DEFICIT_SATURATION.tex')
    replay = read(gdef + 'REPLAY.json')
    plan = read(gdef + 'REPLAY_PLAN.json')
    assert replay['pass'] is True and replay['exit_code'] == 0
    assert replay['source_sha256'] == digest(gdef + 'inputs/check_addenda.py')
    assert 0 < replay['cpu_seconds'] < plan['cpu_seconds'] == 45
    assert 0 < replay['elapsed_seconds'] < plan['elapsed_seconds'] == 60
    assert digest(gdef + 'REPLAY.log') == digest(gdef + 'STDOUT.log')
    assert (root / gdef / 'STDERR.log').read_bytes() == b''
    assert (root / gdef / 'REPLAY.log').read_text().endswith('GDEF ADDENDA CHECKS PASS\n')
    review = next(r for r in read('control/RESULT_REVIEWS.json')['reviews']
                  if r['id'] == 'RR-20260927-125')
    assert review['source_commit'] == claims['GRID-DEFICIT']['admission_commit']
    assert review['validity_stage'] == 'master accepted' and review['bound_change'] is None
    for team in ('a', 'b'):
        receipt = read(h16w + 'inputs/dispatch/' + team + '-intake-v10.json')
        assert receipt['source_queue_revision'] == 10
        assert receipt['source_queue_commit'] == '8425ba2318e4814f75456848a4508ed10caf7ed5'
    print(f'Master review: {len(PACKAGES)} historical manifests, GDEF evidence, exact records and scoped claim consistency PASS.')
    print('EXT46198 accepted from completed new audited executions; fast CI reconciles records, not geometric sweeps.')
