"""Integrity and consistency of accepted review records, not a proof audit."""
import hashlib
import json


PACKAGES = ('wp-master-audit-20260923', 'fifteen-review-20260923',
            'state-review-20260923', 'h16-c14-review-20260923')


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
    assert registry['global_lower_bound'] == '147/32'
    assert registry['global_optimality_proved'] is False
    claims = {c['id']: c for c in registry['claims']}
    for name in ('WP147', 'F15', 'CM9', 'RC1', 'H16-R3', 'C14-FOUND', 'C14-O20-POINT'):
        assert claims[name]['status'] == 'accepted-master-audited'
    assert claims['OPT']['status'] == claims['G']['status'] == 'unresolved'
    print('Master review: four package manifests, fresh-run records and scoped claim consistency PASS.')
