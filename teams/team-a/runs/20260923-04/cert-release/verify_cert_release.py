#!/usr/bin/env python3
"""Verify an extracted Team A certificate release against the committed hash manifests.

Usage (from the repository root, after extracting the release tarballs there,
or into DATA_ROOT):
    python3 teams/team-a/runs/20260923-04/cert-release/verify_cert_release.py [--data-root DATA_ROOT]

Manifests are read from the committed repository (--manifest-root, default
'.'). Every listed certificate file must exist under DATA_ROOT with the
recorded sha256 and size. Exit 0 only if every file of every covered set
matches; exit 1 on any missing or mismatching file; exit 2 on usage errors.
Standard library only. No `assert`, so the checks also run under `python -O`.
"""
import argparse, hashlib, json, os, sys

RUN01 = 'teams/team-a/runs/20260923-01'

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

def expected(manifest_root):
    exp = {}
    m = json.load(open(os.path.join(manifest_root, RUN01, 'c14-merge', 'MERGED_CERT_MANIFEST.json')))
    for d in ('certs', 'certs_alt'):
        for name, rec in m['dirs'][d]['files'].items():
            exp[f'{RUN01}/c14-merge/{d}/{name}'] = (rec['sha256'], rec['bytes'], 'c14-merge')
    lm = json.load(open(os.path.join(manifest_root, RUN01, 'LARGE_CERT_MANIFEST.json')))
    prefixes = ('joint-x-decide/certs_R/', 'joint-lp-decide/certs/', 'joint-lp-decide/certs_full/', 'joint-lp-decide/certs_patch/')
    for path, rec in lm['files'].items():
        if path.startswith(prefixes):
            exp[f'{RUN01}/{path}'] = (rec['sha256'], rec['bytes'], 'f15-routes')
    return exp

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--manifest-root', default='.')
    ap.add_argument('--data-root', default='.')
    a = ap.parse_args()
    try:
        exp = expected(a.manifest_root)
    except (OSError, KeyError, ValueError) as e:
        print(f'USAGE ERROR: cannot read manifests: {e}'); return 2
    bad, missing, ok = [], [], {}
    for rel, (h, n, group) in sorted(exp.items()):
        p = os.path.join(a.data_root, rel)
        if not os.path.isfile(p):
            missing.append(rel); continue
        if os.path.getsize(p) != n or sha256(p) != h:
            bad.append(rel); continue
        ok[group] = ok.get(group, 0) + 1
    tot = {}
    for _, _, g in exp.values():
        tot[g] = tot.get(g, 0) + 1
    for g in sorted(tot):
        print(f'{g}: {ok.get(g, 0)}/{tot[g]} files match')
    if missing or bad:
        for r in missing[:20]: print('MISSING', r)
        for r in bad[:20]: print('MISMATCH', r)
        print(f'CERT RELEASE CHECK: FAIL ({len(missing)} missing, {len(bad)} mismatching)'); return 1
    print('CERT RELEASE CHECK: ALL MATCH'); return 0

if __name__ == '__main__':
    sys.exit(main())
