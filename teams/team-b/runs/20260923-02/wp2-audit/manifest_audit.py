#!/usr/bin/env python3
"""manifest_audit.py -- wp2-audit's own check of MANIFEST_WP2_v2.json (not the producer's checker).

For every entry (pinned, new_files, external_inputs):
  * sha256 of the RAW working-tree bytes and of the LF-normalised bytes; the manifest value
    must equal the RAW hash and the file must be LF-only (no b'\\r' at all);
  * pinned files and external inputs: byte-identical to the git blob at HEAD, at 106a8fa
    (producer baseline) and, where the path exists there, at f46032f (released WP147 delivery);
  * every git-tracked file of wp147-adv/ at HEAD is listed as pinned (no tracked file
    modified or unlisted), and every file on disk in wp147-adv/ is listed or explained.
Read-only git (`git show`, `git ls-tree`).  Usage: python -B manifest_audit.py [--json OUT]
"""
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
REL = 'teams/team-b/runs/20260923-01/wp147-adv'
ADV = os.path.join(ROOT, *REL.split('/'))
COMMITS = ('HEAD', '106a8fa', 'f46032f')


def sha(b):
    return hashlib.sha256(b).hexdigest()


def git_blob(commit, path):
    p = subprocess.run(['git', '-C', ROOT, 'show', f'{commit}:{path}'], capture_output=True)
    return p.stdout if p.returncode == 0 else None


def main(argv):
    out = argv[argv.index('--json') + 1] if '--json' in argv else None
    with open(os.path.join(ADV, 'MANIFEST_WP2_v2.json'), 'rb') as f:
        mraw = f.read()
    man = json.loads(mraw)
    rows, problems = [], []
    groups = [('pinned', REL, man['pinned']), ('new', REL, man['new_files']), ('external', '', man['external_inputs'])]
    for grp, base, entries in groups:
        for rel, h in entries.items():
            path = f'{base}/{rel}' if base else rel
            with open(os.path.join(ROOT, *path.split('/')), 'rb') as f:
                b = f.read()
            row = {'group': grp, 'path': path, 'raw_sha256_ok': sha(b) == h,
                   'lf_only': b'\r' not in b, 'lf_norm_sha256_ok': sha(b.replace(b'\r\n', b'\n')) == h}
            if not row['raw_sha256_ok']:
                problems.append(f'{path}: raw sha256 differs from manifest')
            if not row['lf_only']:
                problems.append(f'{path}: contains CR bytes')
            if grp in ('pinned', 'external'):
                for c in COMMITS:
                    g = git_blob(c, path)
                    row[f'git_{c}'] = None if g is None else (g == b)
                    if c in ('HEAD', '106a8fa') and g != b:
                        problems.append(f'{path}: working bytes differ from git {c} blob (or missing)')
                    if c == 'f46032f' and g is not None and g != b:
                        problems.append(f'{path}: differs from f46032f blob')
            else:
                row['git_HEAD'] = git_blob('HEAD', path) is not None     # new files must be untracked
            rows.append(row)
    p = subprocess.run(['git', '-C', ROOT, 'ls-tree', '-r', '--name-only', 'HEAD', REL + '/'],
                       capture_output=True, text=True)
    tracked = sorted(x[len(REL) + 1:] for x in p.stdout.split('\n') if x)
    unlisted_tracked = sorted(set(tracked) - set(man['pinned']))
    pinned_not_tracked = sorted(set(man['pinned']) - set(tracked))
    if unlisted_tracked or pinned_not_tracked:
        problems.append(f'tracked/pinned mismatch: {unlisted_tracked} / {pinned_not_tracked}')
    on_disk = []
    for dp, dn, fn in os.walk(ADV):
        dn[:] = [d for d in dn if d != '__pycache__']
        for x in fn:
            on_disk.append(os.path.relpath(os.path.join(dp, x), ADV).replace(os.sep, '/'))
    listed = set(man['pinned']) | set(man['new_files']) | {'MANIFEST_WP2_v2.json', 'checkpoint_wp2.json'}
    unlisted_disk = sorted(x for x in on_disk if x not in listed)
    pyc = [x for x in on_disk if x.endswith('.pyc')]
    new_tracked = [r['path'] for r in rows if r['group'] == 'new' and r['git_HEAD']]
    res = {'manifest_sha256_raw': sha(mraw), 'manifest_lf_only': b'\r' not in mraw,
           'entries': len(rows), 'pinned': len(man['pinned']), 'new': len(man['new_files']),
           'external': len(man['external_inputs']), 'tracked_in_dir_at_HEAD': len(tracked),
           'unlisted_tracked': unlisted_tracked, 'pinned_not_tracked': pinned_not_tracked,
           'unlisted_on_disk': unlisted_disk, 'pyc_files': pyc, 'new_files_already_tracked': new_tracked,
           'f46032f_compared': sum(1 for r in rows if r.get('git_f46032f') is not None),
           'problems': problems, 'rows': rows,
           'verdict': 'MANIFEST OK' if not problems else 'MANIFEST PROBLEMS'}
    print(json.dumps({k: v for k, v in res.items() if k != 'rows'}, indent=1))
    if out:
        with open(out, 'w', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps(res, indent=1) + '\n')
    return 0 if not problems else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
