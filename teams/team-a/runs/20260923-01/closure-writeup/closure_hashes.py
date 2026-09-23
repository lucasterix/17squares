#!/opt/homebrew/bin/python3
"""closure_hashes.py -- certificate provenance check for TEAM-A-R02-FIFTEEN.

Own code of worker closure-writeup (Team A run 20260923-01, wave 4).
Standard library only. Reads files; writes CERT_HASHES.json in this directory.
Git is used read-only (`git show <commit>:<path>`, `git ls-tree`).

What it checks (every check is exact byte equality of SHA-256 digests):
  (H1) every gitignored large certificate file listed in LARGE_CERT_MANIFEST.json
       exists locally with the recorded sha256 and byte size;
  (H2) every tracked certificate/summary file of the three routes is byte-identical
       to its blob at the immutable input commit c6f8e6f;
  (H3) the hashes pinned by the non-author adversaries match the current files:
       xaudit-joint-x-decide/ax_cert_hashes.json (all three JX sets + producer text),
       xaudit-joint-lp-decide prefixes (JOINT_BUDGET.md, verify_certs.py, certs/const11,
       certs_patch), xaudit-core-plus-x/out/checker_hashes.txt (bb2.py, bb2_verify.py),
       core-plus-x/out/engine_hashes.txt;
  (H4) the SC1 certificate files in the archive match family-B/SHA256SUMS.txt.
Per set it also records a set digest:
  set_digest = sha256( concat over files sorted by name of  "<sha256hex>  <name>\\n" ).

Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/closure-writeup/closure_hashes.py
Expected last line: CLOSURE HASHES: ALL PASS
"""
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)                         # teams/team-a/runs/20260923-01
ROOT = os.path.abspath(os.path.join(RUN, '..', '..', '..', '..'))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
COMMIT = 'c6f8e6f'
RUNREL = 'teams/team-a/runs/20260923-01'
SC1DIR = os.path.join(ROOT, 'archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-B')

FAIL = []


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def git_blob_sha(relpath):
    """sha256 of the blob at COMMIT, or None if not tracked there."""
    try:
        out = subprocess.run([GIT, '-C', ROOT, 'show', COMMIT + ':' + relpath],
                             capture_output=True, check=True).stdout
    except subprocess.CalledProcessError:
        return None
    return hashlib.sha256(out).hexdigest()


def check(cond, msg):
    if not cond:
        FAIL.append(msg)
        print('FAIL', msg)
    return cond


def set_digest(files):
    lines = ''.join('%s  %s\n' % (files[n]['sha256'], n) for n in sorted(files))
    return hashlib.sha256(lines.encode()).hexdigest()


def collect(reldir, suffixes):
    d = os.path.join(RUN, reldir)
    files = {}
    for n in sorted(os.listdir(d)):
        p = os.path.join(d, n)
        if os.path.isfile(p) and n.endswith(suffixes):
            files[n] = {'sha256': sha(p), 'bytes': os.path.getsize(p)}
    return files


def main():
    manifest = json.load(open(os.path.join(RUN, 'LARGE_CERT_MANIFEST.json')))['files']
    out = {'commit': COMMIT, 'set_digest_rule':
           'sha256 of the concatenation, over files sorted by name, of "<sha256hex>  <name>\\n"',
           'sets': {}, 'checks': {}}

    # ---- certificate sets of the three routes -------------------------------------
    sets = [
        ('joint-x-decide/certs', ('.jsonl.gz', '.json'), 'tracked'),
        ('joint-x-decide/certs_alt', ('.jsonl.gz', '.json'), 'tracked'),
        ('joint-x-decide/certs_R', ('.jsonl.gz', '.json'), 'local'),
        ('joint-lp-decide/certs', ('.jsonl.gz', '.json'), 'local'),
        ('joint-lp-decide/certs_full', ('.jsonl.gz', '.json'), 'local'),
        ('joint-lp-decide/certs_patch', ('.jsonl.gz', '.json'), 'local'),
        ('core-plus-x/cert2/r1_jb', ('.jsonl', '.json'), 'tracked'),
        ('core-plus-x/cert2/r0_jb', ('.jsonl', '.json'), 'tracked'),
        ('core-plus-x/cert2/ctl_r0_nojb', ('.jsonl', '.json'), 'tracked'),
    ]
    n_manifest_hit = 0
    n_git_hit = 0
    for reldir, suf, kind in sets:
        files = collect(reldir, suf)
        for n, rec in files.items():
            key = reldir + '/' + n
            if key in manifest:
                m = manifest[key]
                check(m['sha256'] == rec['sha256'] and m['bytes'] == rec['bytes'],
                      'manifest mismatch ' + key)
                rec['source'] = 'local (LARGE_CERT_MANIFEST.json)'
                n_manifest_hit += 1
            else:
                g = git_blob_sha(RUNREL + '/' + key)
                if g is None:
                    rec['source'] = 'local, not in manifest'
                    check(kind == 'local' and n.endswith('.json'),
                          'untracked file outside manifest ' + key)
                else:
                    check(g == rec['sha256'], 'git blob mismatch at %s: %s' % (COMMIT, key))
                    rec['source'] = 'tracked at ' + COMMIT
                    n_git_hit += 1
        out['sets'][reldir] = {'n_files': len(files), 'set_digest': set_digest(files),
                               'bytes': sum(r['bytes'] for r in files.values()),
                               'files': files}
    # every manifest entry must have been seen
    seen = {rd + '/' + n for rd, _, _ in sets for n in out['sets'][rd]['files']}
    missing = sorted(set(manifest) - seen)
    check(not missing, 'manifest entries not found locally: %s' % missing[:5])
    out['checks']['H1_manifest_files_matched'] = n_manifest_hit
    out['checks']['H1_manifest_entries'] = len(manifest)
    out['checks']['H2_tracked_files_matched_at_commit'] = n_git_hit

    # ---- verifier summaries and key producer text files (tracked at c6f8e6f) --------
    key_files = [
        'joint-x-decide/JX.md', 'joint-x-decide/jx_verify.py', 'joint-x-decide/jx_lp.py',
        'joint-x-decide/claim.json', 'joint-x-decide/claim_R.json', 'joint-x-decide/REPORT.md',
        'joint-x-decide/certs/verify_X.json', 'joint-x-decide/certs_alt/verify_X.json',
        'joint-lp-decide/JOINT_BUDGET.md', 'joint-lp-decide/verify_certs.py', 'joint-lp-decide/jlp.py',
        'joint-lp-decide/claim.json',
        'core-plus-x/CORE_PLUS.md', 'core-plus-x/bb2.py', 'core-plus-x/bb2_verify.py',
        'core-plus-x/bb2_search.py', 'core-plus-x/out/verify_r1_jb.json',
        'core-plus-x/out/verify_r0_jb.json',
        'xaudit-joint-x-decide/ax_verify.py', 'xaudit-joint-x-decide/ax_verify_X.json',
        'xaudit-joint-x-decide/ax_verify_R.json', 'xaudit-joint-x-decide/ax_verify_alt.json',
        'xaudit-joint-lp-decide/xv_verify.py', 'xaudit-core-plus-x/xverify.py',
        'xaudit-core-plus-x/out/xreplay_r1_summary.json',
        'xaudit-core-plus-x/out/xreplay_r0_summary.json',
    ]
    kf = {}
    for k in key_files:
        p = os.path.join(RUN, k)
        if not check(os.path.isfile(p), 'missing key file ' + k):
            continue
        h = sha(p)
        g = git_blob_sha(RUNREL + '/' + k)
        kf[k] = {'sha256': h, 'tracked_at_commit': g is not None}
        if g is not None:
            check(g == h, 'key file differs from %s: %s' % (COMMIT, k))
    out['key_files'] = kf

    # ---- (H3) adversary pins ---------------------------------------------------------
    ax = json.load(open(os.path.join(RUN, 'xaudit-joint-x-decide/ax_cert_hashes.json')))
    nax = 0
    for setname in ('certs', 'certs_alt', 'certs_R'):
        cur = out['sets']['joint-x-decide/' + setname]['files']
        for n, h in ax[setname]['files'].items():
            check(n in cur and cur[n]['sha256'] == h, 'JX adversary pin mismatch %s/%s' % (setname, n))
            nax += 1
    for n, h in ax['producer_text_files'].items():
        p = os.path.join(RUN, 'joint-x-decide', n)
        check(os.path.isfile(p) and sha(p) == h, 'JX adversary text pin mismatch ' + n)
        nax += 1
    out['checks']['H3_jx_adversary_pins_matched'] = nax
    lp_pins = {'joint-lp-decide/JOINT_BUDGET.md': '63ba0e4c',
               'joint-lp-decide/verify_certs.py': 'b6c4510f',
               'joint-lp-decide/certs/const11.jsonl.gz': '18174',
               'joint-lp-decide/certs_patch/const11.jsonl.gz': '9ff2a357'}
    for k, pre in lp_pins.items():
        check(sha(os.path.join(RUN, k)).startswith(pre), 'joint-lp adversary prefix pin mismatch ' + k)
    out['checks']['H3_jointlp_adversary_prefix_pins_matched'] = len(lp_pins)
    ncp = 0
    for fn, base in (('xaudit-core-plus-x/out/checker_hashes.txt', 'xaudit-core-plus-x'),
                     ('core-plus-x/out/engine_hashes.txt', 'core-plus-x')):
        for line in open(os.path.join(RUN, fn)):
            parts = line.split()
            if len(parts) != 2:
                continue
            h, name = parts
            p = os.path.normpath(os.path.join(RUN, base, name))
            if name.startswith('cert_k'):
                p = os.path.join(SC1DIR, name)
            if os.path.isfile(p):
                check(sha(p) == h, 'core pin mismatch %s in %s' % (name, fn))
                ncp += 1
    out['checks']['H3_core_pins_matched'] = ncp

    # ---- (H4) SC1 certificate files ----------------------------------------------------
    sums = {}
    for line in open(os.path.join(SC1DIR, 'SHA256SUMS.txt')):
        parts = line.split()
        if len(parts) == 2:
            sums[parts[1]] = parts[0]
    sc1 = {}
    for n in sorted(os.listdir(SC1DIR)):
        if n.startswith('cert_k') and n.endswith('.jsonl'):
            h = sha(os.path.join(SC1DIR, n))
            check(sums.get(n) == h, 'SC1 cert mismatch ' + n)
            sc1[n] = {'sha256': h, 'bytes': os.path.getsize(os.path.join(SC1DIR, n))}
    check(len(sc1) == 16, 'expected 16 SC1 cert files, got %d' % len(sc1))
    out['sets']['archive/.../family-B (SC1)'] = {'n_files': len(sc1), 'set_digest': set_digest(sc1),
                                                  'files': sc1}
    out['checks']['H4_sc1_files_matched'] = len(sc1)

    out['result'] = 'PASS' if not FAIL else 'FAIL'
    out['failures'] = FAIL
    with open(os.path.join(HERE, 'CERT_HASHES.json'), 'w') as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
    for k, v in sorted(out['sets'].items()):
        print('%-34s files=%3d digest=%s' % (k, v['n_files'], v['set_digest']))
    for k, v in sorted(out['checks'].items()):
        print(k, v)
    print('CLOSURE HASHES: ALL PASS' if not FAIL else 'CLOSURE HASHES: FAIL (%d)' % len(FAIL))
    return 0 if not FAIL else 1


if __name__ == '__main__':
    sys.exit(main())
