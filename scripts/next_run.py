"""Fetch/read a team's master queue; optionally record receipt in its own run.

No checkout, merge, reset, worker launch or task acceptance is performed.
"""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def find_git():
    candidates = [shutil.which('git'), '/Library/Developer/CommandLineTools/usr/bin/git']
    for path in candidates:
        if path and Path(path).is_file():
            probe = subprocess.run([path, '--version'], capture_output=True, text=True)
            if probe.returncode == 0:
                return path
    raise RuntimeError('No working Git executable; no receipt was written.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--team', required=True, choices=('team-a', 'team-b'))
    parser.add_argument('--run', help='Record receipt in this new team run; does not mark tasks started.')
    parser.add_argument('--local', action='store_true', help='Preview checkout queue without fetching; cannot record receipt.')
    args = parser.parse_args()
    if args.run and (args.local or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*', args.run)):
        parser.error('--run needs a simple run name and a fresh remote read, without --local')
    git = find_git()

    def command(*parts):
        return subprocess.check_output([git, *parts], cwd=ROOT, text=True).strip()

    path = f'control/dispatch/{args.team}.json'
    if args.local:
        queue = json.loads((ROOT/path).read_text(encoding='utf-8'))
        source = 'LOCAL_PREVIEW_NOT_A_RECEIPT'
    else:
        remote = command('remote', 'get-url', 'origin').rstrip('/')
        if remote not in ('https://github.com/lucasterix/17squares.git',
                          'https://github.com/lucasterix/17squares',
                          'git@github.com:lucasterix/17squares.git'):
            raise RuntimeError('Unexpected origin repository; inspect locally. No receipt written.')
        subprocess.run([git, 'fetch', 'origin', 'refs/heads/main:refs/remotes/origin/main'],
                       cwd=ROOT, check=True)
        source = command('rev-parse', 'refs/remotes/origin/main')
        queue = json.loads(command('show', f'{source}:{path}'))
    if queue['team'] != args.team:
        raise RuntimeError('Queue owner mismatch; no receipt written.')
    tasks = sorted((t for t in queue['tasks'] if t['status'] == 'queued'),
                   key=lambda t: (t['priority'], t['id']))
    print(f"{args.team}: queue revision {queue['queue_revision']} at {source}")
    print('Read the latest spawner prompt and protocol from that commit before planning.')
    for task in tasks:
        print('\n'+json.dumps(task, indent=2, ensure_ascii=True))
    if args.run:
        branch = command('branch', '--show-current')
        prefix = 'codex/'+args.team
        if not (branch == prefix or branch.startswith(prefix+'-')):
            raise RuntimeError('Record receipt only on the matching team branch; nothing written.')
        receipt = ROOT/'teams'/args.team/'runs'/args.run/'INTAKE.json'
        if receipt.exists():
            raise RuntimeError('This run already has an intake receipt; preserve it and use its task IDs.')
        record = {'schema_version': 1, 'team': args.team, 'run': args.run,
                  'received_at_utc': datetime.now(timezone.utc).isoformat(),
                  'source_queue_commit': source, 'source_queue_revision': queue['queue_revision'],
                  'items': [{'id': t['id'], 'revision': t['revision'], 'state': 'received',
                             'decision': 'pending_plan', 'worker_directory': None,
                             'evidence': []} for t in tasks]}
        receipt.parent.mkdir(parents=True, exist_ok=True)
        receipt.write_text(json.dumps(record, indent=2)+'\n', encoding='utf-8')
        print('\nReceipt written: '+str(receipt.relative_to(ROOT)))
        print('Fill task decisions in PLAN.md/INTAKE.json, then commit on your team branch.')
        print('Received does not mean started, completed, independently audited or master-accepted.')


if __name__ == '__main__':
    try:
        main()
    except (RuntimeError, subprocess.CalledProcessError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
