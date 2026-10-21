#!/usr/bin/env python3
"""closure-v2 provenance helper (COMPUTED; information for the write-up, not a proof).

Question: are Team A's local, gitignored Route I R-mode certificates
(teams/team-a/runs/20260923-01/joint-x-decide/certs_R/) the same certificates,
record for record, as Team B's regeneration from the committed jx_tile.py
(git show ac19a81:teams/team-b/runs/20260923-01/xaudit-a-fifteen/regen_R_hashes.json)?

The .gz bytes differ by construction (each record carries a wall-time field
'secs'), so the comparison uses the canonical digest that Team B states it used:
sha256 over the records of the file in file order, each record with 'secs'
removed and serialised by json.dumps(sort_keys=True), with no separator.
This script implements that convention itself (nothing is imported from any
producer or auditor). Calibration: the same convention must reproduce the 36
'sha256_canonical' values recorded in the committed joint-x-decide/certs/verify_X.json.

Also re-hashes the 38 local certs_R files against LARGE_CERT_MANIFEST.json.
Read-only on every input; writes only out/canonical_compare.json next to this file.
Run from the worktree root:
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/closure-v2/canonical_compare.py
Expected last line: CANONICAL COMPARE: PASS
"""
import gzip
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
RUN1 = os.path.join(ROOT, 'teams/team-a/runs/20260923-01')
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
TEAMB = 'ac19a81:teams/team-b/runs/20260923-01/xaudit-a-fifteen/regen_R_hashes.json'


def canon(path):
    h = hashlib.sha256()
    n = 0
    with gzip.open(path, 'rt') as fh:
        for line in fh:
            if not line.strip():
                continue
            rec = json.loads(line)
            rec.pop('secs', None)
            h.update(json.dumps(rec, sort_keys=True).encode())
            n += 1
    return h.hexdigest(), n


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main():
    res = {'calibration_X': {}, 'certs_R_vs_teamB': {}, 'certs_R_vs_manifest': {}}
    bad = []
    # calibration on committed X-mode certificates
    vx = json.load(open(os.path.join(RUN1, 'joint-x-decide/certs/verify_X.json')))
    for key, rec in sorted(vx.items()):
        if not isinstance(rec, dict) or 'sha256_canonical' not in rec:
            continue
        ct, r = key.split(':')
        fn = os.path.join(RUN1, 'joint-x-decide/certs', f'{ct}_r{r}.jsonl.gz')
        dg, n = canon(fn)
        ok = dg == rec['sha256_canonical']
        res['calibration_X'][key] = ok
        if not ok:
            bad.append('calibration ' + key)
    # Team B regeneration
    tb = json.loads(subprocess.run([GIT, '-C', ROOT, 'show', TEAMB], check=True,
                                   capture_output=True).stdout)['files']
    man = json.load(open(os.path.join(RUN1, 'LARGE_CERT_MANIFEST.json')))
    mfiles = {}

    def walk(o):
        if isinstance(o, dict):
            p = o.get('path') or o.get('file')
            if p and 'sha256' in o:
                mfiles[p] = o['sha256']
            for k, v in o.items():
                if isinstance(v, dict) and 'sha256' in v and k.endswith(('.gz', '.json')):
                    mfiles[k] = v['sha256']
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(man)
    d = os.path.join(RUN1, 'joint-x-decide/certs_R')
    for name in sorted(os.listdir(d)):
        fn = os.path.join(d, name)
        hs = sha(fn)
        mk = [k for k in mfiles if k.endswith('certs_R/' + name) or k == name]
        mok = bool(mk) and all(mfiles[k] == hs for k in mk)
        res['certs_R_vs_manifest'][name] = {'sha256': hs, 'manifest_match': mok}
        if not mok:
            bad.append('manifest ' + name)
        if name.endswith('.jsonl.gz'):
            dg, n = canon(fn)
            tbrec = tb.get(name)
            ok = tbrec is not None and tbrec.get('sha256_canonical') == dg
            res['certs_R_vs_teamB'][name] = {'records': n, 'canonical': dg, 'teamB_match': ok}
            if not ok:
                bad.append('teamB ' + name)
    res['summary'] = {
        'calibration_X_files': len(res['calibration_X']),
        'calibration_X_match': sum(res['calibration_X'].values()),
        'certs_R_gz_files': len(res['certs_R_vs_teamB']),
        'certs_R_teamB_canonical_match': sum(v['teamB_match'] for v in res['certs_R_vs_teamB'].values()),
        'certs_R_files': len(res['certs_R_vs_manifest']),
        'certs_R_manifest_match': sum(v['manifest_match'] for v in res['certs_R_vs_manifest'].values()),
        'failures': bad,
    }
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    with open(os.path.join(HERE, 'out', 'canonical_compare.json'), 'w') as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
    print(json.dumps(res['summary']))
    print('CANONICAL COMPARE: ' + ('PASS' if not bad else 'FAIL'))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
