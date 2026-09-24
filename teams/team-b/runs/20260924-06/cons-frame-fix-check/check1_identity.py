"""Item 1 (cons-frame-fix-check): byte identity of committed cons-frame files.

For each commit in COMMITS, list every blob under the cons-frame directory and
compare sha256(committed bytes) with sha256(working-tree bytes).  Also checks
the git-excluded census_v1.json against EXCLUDED_FILES_MANIFEST.json and the
files pinned in pins.json (working tree) against the committed pins.
Read-only git (ls-tree, cat-file).  Replay:
  python teams/team-b/runs/20260924-06/cons-frame-fix-check/check1_identity.py
Output: check1_identity.json next to this script.
"""
import hashlib
import json
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..'))
D = 'teams/team-b/runs/20260924-05/cons-frame'
COMMITS = ['c02f73e3', '702954e5']
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check1_identity.json')


def git(*args):
    return subprocess.run(['git', '-C', ROOT] + list(args), check=True,
                          capture_output=True).stdout


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    res = {'commits': {}, 'all_ok': True}
    for c in COMMITS:
        full = git('rev-parse', c).decode().strip()
        lines = git('ls-tree', '-r', c, '--', D).decode().splitlines()
        entries = []
        for ln in lines:
            meta, path = ln.split('\t', 1)
            _mode, typ, oid = meta.split()
            if typ != 'blob':
                raise RuntimeError('unexpected type ' + typ)
            entries.append((path, oid))
        inp = ''.join(oid + '\n' for _, oid in entries).encode()
        p = subprocess.run(['git', '-C', ROOT, 'cat-file', '--batch'], input=inp,
                           capture_output=True, check=True)
        buf = p.stdout
        pos = 0
        diffs, missing = [], []
        for path, oid in entries:
            nl = buf.index(b'\n', pos)
            hdr = buf[pos:nl].split()
            if hdr[0].decode() != oid:
                raise RuntimeError('cat-file order mismatch')
            size = int(hdr[2])
            data = buf[nl + 1:nl + 1 + size]
            pos = nl + 1 + size + 1
            wt = os.path.join(ROOT, path)
            if not os.path.exists(wt):
                missing.append(path)
                continue
            with open(wt, 'rb') as f:
                wb = f.read()
            if sha(wb) != sha(data):
                diffs.append({'path': path, 'committed': sha(data), 'worktree': sha(wb)})
        res['commits'][c] = {'full': full, 'files': len(entries), 'diff': diffs,
                             'missing': missing}
        # checkpoint.json is expected to differ (producer updates it)
        unexpected = [d for d in diffs if not d['path'].endswith('/checkpoint.json')]
        if unexpected or missing:
            res['all_ok'] = False
    # excluded census_v1.json
    man = json.loads(git('show', COMMITS[1] + ':' + D + '/EXCLUDED_FILES_MANIFEST.json'))
    ex = []
    for e in man['files']:
        p = os.path.join(ROOT, D, e['path'])
        with open(p, 'rb') as f:
            b = f.read()
        ok = sha(b) == e['sha256'] and len(b) == e['bytes']
        ex.append({'path': e['path'], 'ok': ok, 'sha256': sha(b)})
        res['all_ok'] &= ok
    res['excluded'] = ex
    # pins.json (committed) vs working tree
    pins = json.loads(git('show', COMMITS[1] + ':' + D + '/pins.json'))
    pin_bad = []
    for rel, h in pins['files'].items():
        with open(os.path.join(ROOT, D, rel), 'rb') as f:
            if sha(f.read()) != h:
                pin_bad.append(rel)
    res['pins_json_mismatch'] = pin_bad
    res['all_ok'] &= not pin_bad
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write('\n')
    for c, r in res['commits'].items():
        print(c, r['full'][:12], 'files', r['files'], 'diff', [d['path'] for d in r['diff']],
              'missing', len(r['missing']))
    print('excluded', ex)
    print('pins mismatch', pin_bad)
    print('all_ok', res['all_ok'])
    return 0 if res['all_ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
