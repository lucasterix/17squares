"""Write or check MANIFEST_H16_v2.json (version 2 of TEAM-B-R02-H16-R3; wording/robustness only).

The manifest lists
  * every NEW v2 file with the SHA-256 of its LF bytes (CRLF -> LF normalised before hashing;
    the files are written with LF, so this equals the raw bytes);
  * the PINNED v1 files at producer commit 370fcae (byte-identical, never modified) with the
    SHA-256 of their committed bytes (`git show 370fcae:<path>`), and for claim.json the SHA-256
    of the unchanged "statement" field (the rest of claim.json is spawner bookkeeping);
  * the unchanged replay inputs (control configurations and the E1V packing).

usage (repository root):
  python teams/team-b/runs/20260923-01/h16/make_manifest_h16_v2.py          # (re)write the manifest
  python teams/team-b/runs/20260923-01/h16/make_manifest_h16_v2.py --check  # verify it
Expected last line of --check: MANIFEST H16 V2 CHECK PASS
--check recomputes every hash from the working tree and compares it with the manifest; when `git`
and commit 370fcae are available it also compares the pinned files and replay inputs with
`git show 370fcae:<path>` (read-only).  Without git that comparison is reported as skipped.
"""
import hashlib
import json
import os
import subprocess
import sys

H = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(H, '..', '..', '..', '..', '..'))
REL = 'teams/team-b/runs/20260923-01/h16'
MANIFEST = os.path.join(H, 'MANIFEST_H16_v2.json')
COMMIT = '370fcae2fe3293c676aca305052481c7cf7ddf37'

NEW = [
    ('H16_v2.tex', 'proof text, version 2 (wording only; version note with v1 -> v2 line numbers at the top)'),
    ('r3_certificate_v2.py', 'Theorem R3 certificate, v2 (assert -> explicit raise); last line R3 CERTIFICATE PASS (v2)'),
    ('r2_certificate_v2.py', 'Proposition R2 certificate, v2; last line R2 CERTIFICATE PASS (v2)'),
    ('h16_exact_v2.py', 'exact configuration checker, v2 (selftest asserts -> raises); selftest last line H16 EXACT SELFTEST PASS (v2)'),
    ('controls/random_control_v2.py', 'random exact control of Lemmas C, D, E, v2; last line RANDOM CONTROL PASS (v2)'),
    ('tests/test_v2_raises.py', 'mutation tests under python -O (M1-M5 must fail, P1 must pass); last line V2 MUTATION TESTS PASS'),
    ('tests/check_v2_equivalence.py', 'AST equivalence v1 <-> v2 after assert -> raise, and identical stdout; last line V2 EQUIVALENCE PASS'),
    ('make_manifest_h16_v2.py', 'this manifest writer/checker; --check last line MANIFEST H16 V2 CHECK PASS'),
]
PINNED = ['H16.tex', 'r3_certificate.py', 'r2_certificate.py', 'h16_exact.py', 'controls/random_control.py']
CLAIM = 'claim.json'
INPUTS = [
    REL + '/controls/exact_disk_cross_s11.json',
    REL + '/controls/exact_disk_stagger_s12.json',
    REL + '/controls/exact_disk_diskcorner_s13.json',
    REL + '/controls/exact_disk_e1derived_s13.json',
    'teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json',
]
REPLAY = [
    ('python %s/r3_certificate_v2.py' % REL, 'R3 CERTIFICATE PASS (v2)'),
    ('python %s/r2_certificate_v2.py' % REL, 'R2 CERTIFICATE PASS (v2)'),
    ('python %s/h16_exact_v2.py selftest' % REL, 'H16 EXACT SELFTEST PASS (v2)'),
    ('python %s/controls/random_control_v2.py' % REL, 'RANDOM CONTROL PASS (v2)'),
    ('python %s/tests/test_v2_raises.py' % REL, 'V2 MUTATION TESTS PASS'),
    ('python %s/tests/check_v2_equivalence.py' % REL, 'V2 EQUIVALENCE PASS'),
    ('python %s/make_manifest_h16_v2.py --check' % REL, 'MANIFEST H16 V2 CHECK PASS'),
]


class ManifestError(Exception):
    pass


def check(cond, msg):
    if not cond:
        raise ManifestError(msg)


def lf(b):
    return b.replace(b'\r\n', b'\n')


def sha(b):
    return hashlib.sha256(lf(b)).hexdigest()


def read_rel(rel):
    with open(os.path.join(ROOT, *rel.split('/')), 'rb') as fh:
        return fh.read()


def git_show(rel):
    """committed bytes at COMMIT, or None if git / the commit is unavailable"""
    try:
        r = subprocess.run(['git', '-C', ROOT, 'show', '%s:%s' % (COMMIT, rel)], capture_output=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout if r.returncode == 0 else None


def statement_sha(claim_bytes):
    return hashlib.sha256(json.loads(lf(claim_bytes).decode('utf-8'))['statement'].encode('utf-8')).hexdigest()


def build(require_git):
    new = []
    for rel, role in NEW:
        b = read_rel(REL + '/' + rel)
        new.append({'path': REL + '/' + rel, 'sha256_lf': sha(b), 'bytes_lf': len(lf(b)), 'role': role})
    pinned = []
    for rel in PINNED:
        g = git_show(REL + '/' + rel)
        if g is None:
            check(not require_git, 'git show %s:%s failed' % (COMMIT[:7], REL + '/' + rel))
            continue
        pinned.append({'path': REL + '/' + rel, 'sha256_at_370fcae': sha(g), 'bytes': len(g)})
    g = git_show(REL + '/' + CLAIM)
    check(g is not None or not require_git, 'git show of claim.json failed')
    claim = None if g is None else {
        'path': REL + '/' + CLAIM, 'sha256_at_370fcae': sha(g),
        'statement_sha256_utf8': statement_sha(g),
        'note': 'only the "statement" field is pinned; other fields are spawner bookkeeping after 370fcae'}
    inputs = []
    for rel in INPUTS:
        g = git_show(rel)
        check(g is not None or not require_git, 'git show of %s failed' % rel)
        inputs.append({'path': rel, 'sha256_lf': sha(read_rel(rel)),
                       'sha256_at_370fcae': None if g is None else sha(g)})
    return {
        'claim_id': 'TEAM-B-R02-H16-R3',
        'version': 2,
        'date': '2026-09-23',
        'summary': ('Version 2 changes wording and checker robustness only: Theorem R3, Corollary M, '
                    'Proposition R2, Lemmas A-F, all proofs and the covering certificate are unchanged. '
                    'The v2 checkers equal the pinned v1 checkers with every assert replaced by an explicit '
                    'raise (Team A note N1); H16_v2.tex addresses h16-adv O1-O4 and Team A N2, N3.'),
        'audits_addressed': {'internal_adversary': 'teams/team-b/runs/20260923-01/h16-adv/AUDIT.md (commit 15ace68), O1-O4',
                             'team_a_cross_audit': 'ef27daf:teams/team-a/runs/20260923-03/xaudit-b-h16/RESULT.md, N1-N3'},
        'hash_convention': 'sha256 of the file bytes after CRLF -> LF normalisation (LF bytes)',
        'new_files': new,
        'pinned_v1': {'commit': COMMIT, 'files': pinned, 'claim_json': claim},
        'replay_inputs_unchanged': inputs,
        'replay': [{'command': c, 'expected_last_line': e} for c, e in REPLAY],
    }


def dump(m):
    return json.dumps(m, indent=1, sort_keys=False) + '\n'


def main(argv):
    if len(argv) > 1 and argv[1] == '--check':
        check(os.path.exists(MANIFEST), 'manifest missing')
        with open(MANIFEST, encoding='utf-8') as fh:
            stored = json.load(fh)
        git_ok = git_show(REL + '/H16.tex') is not None
        fresh = build(require_git=False)
        # new files: recomputed from the working tree
        check(fresh['new_files'] == stored['new_files'], 'new-file hashes differ from the manifest: %s' % [
            (a['path'], a['sha256_lf'][:12], b['sha256_lf'][:12]) for a, b in zip(fresh['new_files'], stored['new_files'])
            if a != b])
        # pinned v1 files: working copy must equal the manifest (and the commit, if git is available)
        for p in stored['pinned_v1']['files']:
            w = sha(read_rel(p['path']))
            check(w == p['sha256_at_370fcae'], 'pinned file differs from its manifest hash: %s' % p['path'])
        cl = stored['pinned_v1']['claim_json']
        check(statement_sha(read_rel(cl['path'])) == cl['statement_sha256_utf8'], 'claim.json statement changed')
        for p in stored['replay_inputs_unchanged']:
            check(sha(read_rel(p['path'])) == p['sha256_lf'], 'replay input changed: %s' % p['path'])
        if git_ok:
            check(fresh['pinned_v1'] == stored['pinned_v1'], 'pinned hashes differ from git show %s' % COMMIT[:7])
            check(fresh['replay_inputs_unchanged'] == stored['replay_inputs_unchanged'], 'replay inputs differ from %s' % COMMIT[:7])
            gmsg = 'pinned files and inputs also equal git show %s' % COMMIT[:7]
        else:
            gmsg = 'git unavailable: comparison with commit %s skipped' % COMMIT[:7]
        check(fresh['replay'] == stored['replay'], 'replay list differs')
        check(dump(stored) == open(MANIFEST, encoding='utf-8', newline='').read(), 'manifest file not in canonical form')
        print('new files: %d (sha256 of LF bytes match); pinned v1 files: %d byte-identical; claim.json statement '
              'unchanged; replay inputs: %d unchanged; %s'
              % (len(stored['new_files']), len(stored['pinned_v1']['files']), len(stored['replay_inputs_unchanged']), gmsg))
        print('MANIFEST H16 V2 CHECK PASS')
        return 0
    m = build(require_git=True)
    for p in m['pinned_v1']['files']:
        check(sha(read_rel(p['path'])) == p['sha256_at_370fcae'], 'working copy differs from %s: %s' % (COMMIT[:7], p['path']))
    with open(MANIFEST, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(dump(m))
    print('wrote', MANIFEST)
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main(sys.argv))
    except ManifestError as exc:
        print('MANIFEST H16 V2 CHECK FAIL: %s' % (exc,))
        sys.exit(1)
