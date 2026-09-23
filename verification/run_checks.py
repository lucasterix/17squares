"""Offline integrity and exact arithmetic replay; not an analytic proof audit."""
import hashlib
import json
import re
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]

def main():
    if not __debug__:
        raise RuntimeError('Do not disable assertions with python -O.')
    manifest = json.loads((ROOT/'archive/SNAPSHOT_MANIFEST.json').read_text())
    for row in manifest['files']:
        p = ROOT / row['destination']
        assert p.is_file(), str(p)
        assert hashlib.sha256(p.read_bytes()).hexdigest() == row['sha256'], str(p)
    registry = json.loads((ROOT/'control/claims.json').read_text())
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
    for package in (adjacent, mass, wp_review):
        newer_manifest = json.loads((ROOT/package/'MANIFEST.json').read_text())
        for row in newer_manifest['files']:
            assert hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest() == row['sha256'], row['path']
    with tempfile.TemporaryDirectory(prefix='17squares-replay-') as tmp:
        target = Path(tmp)
        shutil.copytree(ROOT/rel, target/rel, ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copytree(ROOT/adjacent, target/adjacent, ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copytree(ROOT/mass, target/mass, ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copytree(ROOT/wp_review, target/wp_review, ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copytree(ROOT/'verification/kernels', target/'verification/kernels', ignore=shutil.ignore_patterns('__pycache__'))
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
        print('Frozen WP-1 counterexamples: reproduced (producer repair required; no bound promoted).')
    print(f'PASS: {len(manifest["files"])} snapshot hashes, {len(ids)} claims, 30 certificates and independent-kernel replays.')
    print('Scope: integrity and arithmetic only. Independent analytic audit and G remain pending.')

if __name__ == '__main__':
    main()
