#!/usr/bin/env python3
"""Pinned manifest of all inputs and outputs of claim WP147 (worker wpoint, B-20260923-003).

Writes MANIFEST_WP147.json with the SHA-256 of the bytes of every listed file.  All text files
are required to use LF line endings (no CR byte), so the hashes equal those of the committed
blobs (core.autocrlf=input).  For files that were already committed, the committed blob at the
cited commit is compared read-only via `git show` when git is available.
Usage:  python make_manifest_wp147.py          (write MANIFEST_WP147.json)
        python make_manifest_wp147.py --check  (recompute; print MANIFEST OK or the mismatches)
Python 3.12 standard library only.
"""
import hashlib, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
REL = 'teams/team-b/runs/20260922-01/wpoint/'
OUT = os.path.join(HERE, 'MANIFEST_WP147.json')

FILES = [
    # (path relative to the worker dir, role, committed-at commit or None)
    ('certs/WP_L1176_256.txt', 'frozen positive certificate (input; unchanged bytes)',
     '58f2fd1b8b5d8e044d74ae3ad415a4964d6f5e4c'),
    ('wp_verify.py', 'frozen v1 verifier (provenance; has objection WP-1)',
     '58f2fd1b8b5d8e044d74ae3ad415a4964d6f5e4c'),
    ('wp_recheck.py', 'frozen v1 second checker (provenance; same empty-grid defect)',
     'd1b700c6743eb307e0b1947bf0c3e0b64a416481'),
    ('tests/neg_W0_up.txt', 'negative control input (W0 raised 0.5%)',
     'd1b700c6743eb307e0b1947bf0c3e0b64a416481'),
    ('claim_previous_TEAM-B-R01-WP.json', 'previous claim record (1178/256 + ceiling), superseded by claim.json for WP147',
     'd1b700c6743eb307e0b1947bf0c3e0b64a416481:claim.json'),
    ('wp_verify_v2.py', 'repaired verifier used by the proof', None),
    ('wp_recheck_v2.py', 'repaired second checker (same author)', None),
    ('tests/test_v2_controls.py', 'regression controls', None),
    ('tests/v2_controls_result.json', 'regression control record (seconds fields vary)', None),
    ('tests/v2_controls_output.txt', 'regression control console output', None),
    ('certs/v2_replay_WP_L1176_256.json', 'positive v2 replay record', None),
    ('certs/v2_replay_WP_L1176_256.txt', 'positive v2 replay console output', None),
    ('certs/v2_recheck_WP_L1176_256.json', 'positive recheck_v2 record', None),
    ('certs/v2_recheck_WP_L1176_256.txt', 'positive recheck_v2 console output', None),
    ('WP147_PROOF.tex', 'standalone English proof (no \\input)', None),
    ('claim.json', 'claim record WP147', None),
    ('make_manifest_wp147.py', 'this script', None),
]
EXTERNAL = [
    ('research/master/wp-review-20260923/PROVENANCE.json', 'master provenance (read only)'),
    ('research/master/wp-review-20260923/inputs/WP_L1176_256.txt', 'master frozen copy of the certificate'),
    ('research/master/wp-review-20260923/inputs/wp_verify.py', 'master frozen copy of v1'),
]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def committed(commit_spec, path):
    if commit_spec is None:
        return None
    commit, _, alt = commit_spec.partition(':')
    try:
        b = subprocess.run(['git', '-C', ROOT, 'show', f'{commit}:{REL}{alt or path}'],
                           capture_output=True, timeout=60).stdout
    except (OSError, subprocess.SubprocessError):
        return 'git unavailable'
    return sha(b) if b else 'not found'


def build():
    rows = []
    for path, role, commit in FILES:
        b = open(os.path.join(HERE, path), 'rb').read()
        row = {'path': REL + path, 'role': role, 'bytes': len(b), 'sha256': sha(b),
               'lf_only': b'\r' not in b}
        if commit:
            row['committed_at'] = commit
            row['committed_blob_sha256'] = committed(commit, path)
        rows.append(row)
    ext = []
    for path, role in EXTERNAL:
        b = open(os.path.join(ROOT, path), 'rb').read()
        ext.append({'path': path, 'role': role, 'sha256': sha(b)})
    return {'claim': 'WP147: s_17 >= 147/32', 'worker': 'wpoint', 'queue_task': 'B-20260923-003',
            'note': 'sha256 of LF bytes = committed bytes (core.autocrlf=input); files without '
                    'committed_at are new in this assignment and get the spawner commit',
            'files': rows, 'external_read_only': ext}


def main():
    m = build()
    probs = [r['path'] for r in m['files'] if not r['lf_only']]
    probs += [f"{r['path']} differs from committed blob" for r in m['files']
              if r.get('committed_blob_sha256') not in (None, r['sha256'])]
    if '--check' in sys.argv:
        old = json.load(open(OUT, encoding='utf-8'))
        oldh = {r['path']: r['sha256'] for r in old['files'] + old['external_read_only']}
        for r in m['files'] + m['external_read_only']:
            if r['path'].endswith('MANIFEST_WP147.json'):
                continue
            if oldh.get(r['path']) != r['sha256']:
                probs.append(f"{r['path']} sha256 changed")
        print('MANIFEST OK' if not probs else 'MANIFEST MISMATCH: ' + '; '.join(probs))
        return 0 if not probs else 1
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(m, f, indent=1)
        f.write('\n')
    print('written', OUT, '| problems:', probs or 'none')
    return 0 if not probs else 1


if __name__ == '__main__':
    sys.exit(main())
