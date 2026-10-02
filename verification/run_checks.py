"""Offline integrity and exact arithmetic replay; not an analytic proof audit."""
import ast
import hashlib
import json
import re
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tempfile
from check_master_review import PACKAGES, verify_records

ROOT = Path(__file__).resolve().parents[1]

def main():
    if not __debug__:
        raise RuntimeError('Do not disable assertions with python -O.')
    verify_records(ROOT)
    manifest = json.loads((ROOT/'archive/SNAPSHOT_MANIFEST.json').read_text())
    for row in manifest['files']:
        p = ROOT / row['destination']
        assert p.is_file(), str(p)
        assert hashlib.sha256(p.read_bytes()).hexdigest() == row['sha256'], str(p)
    registry = json.loads((ROOT/'control/claims.json').read_text())
    assert registry['primary_objective'] == 'OPT' and registry['outcome_open'] is True
    assert registry['global_upper_bound']['optimality_assumed'] is False
    ids = [c['id'] for c in registry['claims']]
    assert len(ids) == len(set(ids))
    for claim in registry['claims']:
        assert claim['statement'] and claim['domain']
        assert all(d in ids for d in claim['dependencies'])
        for path in claim['evidence']:
            assert (ROOT/path).is_file(), path
    for team in ('A', 'B'):
        assert (ROOT/f'prompts/SPAWNER_TEAM_{team}.md').is_file()
    task_ids = set()
    queued_audits = set()
    for team in ('team-a', 'team-b'):
        queue = json.loads((ROOT/f'control/dispatch/{team}.json').read_text())
        assert queue['schema_version'] == 1 and queue['team'] == team
        assert isinstance(queue['queue_revision'], int) and queue['queue_revision'] > 0
        for task in queue['tasks']:
            assert task['id'] not in task_ids
            task_ids.add(task['id'])
            assert task['id'].startswith(team[-1].upper()+'-')
            assert task['revision'] > 0 and task['priority'] > 0
            assert task['trigger'] == 'next_run'
            assert task['status'] in ('queued', 'closed', 'superseded', 'cancelled')
            assert re.fullmatch('[0-9a-f]{40}', task['input_commit'])
            assert task['action'] and task['deliverables'] and task['input_paths']
            for path in task['input_paths']:
                # Inputs may belong to a producer's team commit, not main.
                relative = PurePosixPath(path)
                assert path and not relative.is_absolute() and '..' not in relative.parts, path
                assert '\\' not in path and ':' not in path, path
            for claim_id in task.get('claim_ids', []):
                assert claim_id in ids, claim_id
                if task['status'] == 'queued' and task['kind'].endswith('audit'):
                    queued_audits.add(claim_id)
    for claim in registry['claims']:
        if claim['status'] == 'master-proof-audit-pending':
            assert claim['id'] in queued_audits, 'Pending master proof needs an audit dispatch: '+claim['id']
    print(f'Next-run queues: {len(task_ids)} tasks validated; all pending master proofs have audit assignments.')
    rel = Path('research/master/reflected-probes-20260922')
    adjacent = Path('research/master/adjacent-chord-budgets-20260922')
    mass = Path('research/master/chain-chord-mass-20260922')
    wp_review = Path('research/master/wp-review-20260923')
    admission = Path('research/master/open-search-20260923')
    for package in (adjacent, mass, wp_review, admission):
        newer_manifest = json.loads((ROOT/package/'MANIFEST.json').read_text())
        for row in newer_manifest['files']:
            assert hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest() == row['sha256'], row['path']
    # Match the comparison polynomial to archived literal data without executing
    # the old program. Root isolation itself is replayed by admission controls.
    reference = json.loads((ROOT/admission/'reference_U.json').read_text())
    source = (ROOT/reference['source_path']).read_bytes()
    assert hashlib.sha256(source).hexdigest() == reference['source_sha256']
    definitions = [ast.literal_eval(node.value) for node in ast.parse(source).body
                   if isinstance(node, ast.Assign)
                   and any(isinstance(name, ast.Name) and name.id == 'PL_c'
                           for name in node.targets)]
    assert definitions == [reference['coefficients_descending']]
    provenance = json.loads((ROOT/admission/'CONTROL_PROVENANCE.json').read_text())
    assert hashlib.sha256((ROOT/admission/'control_packing_at_V.json').read_bytes()).hexdigest() == provenance['sha256']
    with tempfile.TemporaryDirectory(prefix='17squares-replay-') as tmp:
        target = Path(tmp)
        shutil.copytree(ROOT/rel, target/rel, ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copytree(ROOT/adjacent, target/adjacent, ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copytree(ROOT/mass, target/mass, ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copytree(ROOT/wp_review, target/wp_review, ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copytree(ROOT/admission, target/admission, ignore=shutil.ignore_patterns('__pycache__'))
        for name in PACKAGES:
            package = Path('research/master') / name
            shutil.copytree(ROOT/package, target/package, ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copytree(ROOT/'verification/kernels', target/'verification/kernels', ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copy2(ROOT/'verification/si20_admission_portable.py', target/'verification/si20_admission_portable.py')
        for script in ('certify_chord_core.py', 'certify_four_tilted.py', 'replay_with_independent_kernel.py'):
            result = subprocess.run([sys.executable, str(target/rel/script)], cwd=target,
                                    text=True, capture_output=True, timeout=180)
            if result.returncode:
                print(result.stdout); print(result.stderr, file=sys.stderr)
                raise RuntimeError(script+' failed')
            print(script+': PASS')
        for name in ('chord_core_certificate.json', 'four_tilted_certificate.json', 'independent_replay.json'):
            assert json.loads((target/rel/name).read_text()) == json.loads((ROOT/rel/name).read_text()), name
        for script in ('certify.py', 'replay.py'):
            result = subprocess.run([sys.executable, str(target/adjacent/script)], cwd=target,
                                    text=True, capture_output=True, timeout=180)
            if result.returncode:
                print(result.stdout); print(result.stderr, file=sys.stderr)
                raise RuntimeError('Adjacent-chord '+script+' failed')
            print('Adjacent-chord '+script+': PASS')
        for name in ('certificate.json', 'replay.json'):
            assert json.loads((target/adjacent/name).read_text()) == json.loads((ROOT/adjacent/name).read_text()), name
        for script in ('certify.py', 'replay.py'):
            result = subprocess.run([sys.executable, str(target/mass/script)], cwd=target,
                                    text=True, capture_output=True, timeout=180)
            if result.returncode:
                print(result.stdout); print(result.stderr, file=sys.stderr)
                raise RuntimeError('Chain-chord mass '+script+' failed')
            print('Chain-chord mass '+script+': PASS')
        for name in ('certificate.json', 'replay.json'):
            assert json.loads((target/mass/name).read_text()) == json.loads((ROOT/mass/name).read_text()), name
        result = subprocess.run([sys.executable, str(target/wp_review/'check_cli_objection.py')],
                                cwd=target, text=True, capture_output=True, timeout=120)
        if result.returncode:
            print(result.stdout); print(result.stderr, file=sys.stderr)
            raise RuntimeError('Frozen WP-1 counterexample replay failed')
        assert json.loads((target/wp_review/'cli_objection.json').read_text()) == json.loads((ROOT/wp_review/'cli_objection.json').read_text())
        print('Historical frozen WP-1 counterexamples: reproduced (release repair is separately accepted).')
        result = subprocess.run([sys.executable, str(target/admission/'test_verifier.py')],
                                cwd=target, text=True, capture_output=True, timeout=120)
        if result.returncode:
            print(result.stdout); print(result.stderr, file=sys.stderr)
            raise RuntimeError('Exact packing admission controls failed')
        print('Original admission controls: PASS (versioned production release integration is separate).')
        wp_master = Path('research/master/wp-master-audit-20260923')
        result = subprocess.run([sys.executable, str(target/wp_master/'check_master_controls.py')],
                                cwd=target, text=True, capture_output=True, timeout=120)
        if result.returncode:
            print(result.stdout); print(result.stderr, file=sys.stderr)
            raise RuntimeError('WP repair and checkpoint objection controls failed')
        controls = json.loads((target/wp_master/'master_controls.json').read_text())
        assert controls['status'] == 'WP1_REPAIR_CONFIRMED_AND_WP2_REPRODUCED'
        print('WP-1 release guards PASS; separate historical WP-2 false-resume acceptance reproduced.')
        review = Path('research/master/state-review-20260923')
        result = subprocess.run([sys.executable, str(target/'research/master/h16-c14-review-20260923/replay_candidates_portable.py')],
                                cwd=target, text=True, capture_output=True, timeout=120)
        if result.returncode:
            print(result.stdout); print(result.stderr, file=sys.stderr)
            raise RuntimeError('Frozen candidate replay failed')
        assert json.loads((target/review/'master_candidates_replay.json').read_text()) == json.loads((ROOT/review/'master_candidates_replay.json').read_text())
        print('49 exact construction exports: feasible, all strictly above pinned U.')
        recent = Path('research/master/h16-c14-review-20260923')
        for script in ('check_master_math.py', 'replay_scoped.py'):
            result = subprocess.run([sys.executable, str(target/recent/script)], cwd=target,
                                    text=True, capture_output=True, timeout=120)
            if result.returncode:
                print(result.stdout); print(result.stderr, file=sys.stderr)
                raise RuntimeError('H16/C14 '+script+' failed')
            print(result.stdout.strip())
        for filename in ('master_constants.json', 'scoped_replay.json'):
            assert json.loads((target/recent/'results'/filename).read_text()) == json.loads((ROOT/recent/'results'/filename).read_text()), filename
        new = Path('research/master/new-routes-20260924')
        for script in ('replay_moment.py', 'replay_capacity.py',
                       'robust_erosion.py', 'line_capacity.py'):
            result = subprocess.run([sys.executable, str(target/new/script)], cwd=target,
                                    text=True, capture_output=True, timeout=120)
            if result.returncode:
                print(result.stdout); print(result.stderr, file=sys.stderr)
                raise RuntimeError('New routes '+script+' failed')
            print('New routes '+script+': PASS')
        for filename in ('moment_replay.json', 'capacity_replay.json',
                         'robust_erosion_result.json', 'line_comparison.json'):
            assert json.loads((target/new/filename).read_text()) == json.loads((ROOT/new/filename).read_text()), filename
        print('MOM/ER6 exact arithmetic reproduced; non-author audits delivered, final master integration pending.')
        update = Path('research/master/update-review-20260924')
        result = subprocess.run([sys.executable, str(target/update/'check_updates.py')],
                                cwd=target, text=True, capture_output=True, timeout=120)
        if result.returncode:
            print(result.stdout); print(result.stderr, file=sys.stderr)
            raise RuntimeError('Update-review geometry and conditional counting checks failed')
        assert json.loads((target/update/'MASTER_CHECKS.json').read_text()) == json.loads((ROOT/update/'MASTER_CHECKS.json').read_text())
        print(result.stdout.strip())
        progress = Path('research/master/progress-review-20260924')
        result = subprocess.run([sys.executable, str(target/progress/'check_records.py')],
                                cwd=target, text=True, capture_output=True)
        if result.returncode:
            print(result.stdout); print(result.stderr, file=sys.stderr)
            raise RuntimeError('Completed audit record reconciliation failed')
        assert json.loads(result.stdout) == json.loads((ROOT/progress/'MASTER_CHECKS.json').read_text())
        print('EXT461 full recorded rows reconciled; historical SI20 counting reproduced.')
        for name in ('h16w-admission-20260924', 'si20-admission-20260924'):
            package = Path('research/master') / name
            checker = (target/'verification/si20_admission_portable.py'
                       if name == 'si20-admission-20260924'
                       else target/package/'check_admission.py')
            result = subprocess.run([sys.executable, str(checker)],
                                    cwd=target, text=True, capture_output=True, timeout=180)
            if result.returncode:
                print(result.stdout); print(result.stderr, file=sys.stderr)
                raise RuntimeError(name+' admission evidence check failed')
            assert json.loads(result.stdout) == json.loads((ROOT/package/'CHECKS.json').read_text())
        print('H16W105/SI20 admission records and exact closed angle union PASS; full geometric replays are frozen.')
    print(f'PASS: {len(manifest["files"])} snapshot hashes, {len(ids)} claims, scoped certificates and independent-kernel replays.')
    print('Scope: integrity, arithmetic, closed angle union and admission controls. Full geometric traversals are recorded, not rerun here. OPT and G remain unresolved.')

if __name__ == '__main__':
    main()
