#!/usr/bin/env python3
"""manifest_check.py -- Team A worker wp147-v2-check (non-author).  Item 3 of BRIEF.md.

Git blobs only (read-only `git show` / `git diff --name-status`); no working-tree files.
  (1) every entry of MANIFEST_WP147_v2.json (5849d32): sha256, byte count and LF-only flag
      equal the blob at 5849d32;
  (2) the v2 manifest's reference to the pinned manifest (path, commit, sha256) is correct,
      and MANIFEST_WP147.json is byte-identical at 65d74da and 5849d32;
  (3) every file pinned in MANIFEST_WP147.json (65d74da) is byte-identical at 65d74da and
      5849d32 and equals its pinned sha256/bytes; external master entries equal their blobs
      at 00050cf;
  (4) the complete list of paths changed 65d74da..5849d32 is disjoint from the pinned set;
      the files of the wpoint directory that changed are listed;
  (5) the v2 manifest's file list covers exactly the NEW wpoint files of 5849d32 other than
      the manifest itself (and reports any added/modified wpoint file it does not cover).
Replay (worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/wp147-v2-check/manifest_check.py
Expected last line: MANIFEST CHECK OK
"""
import hashlib, json, subprocess, sys

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
WP = 'teams/team-b/runs/20260922-01/wpoint/'
FAIL = []


def git(*a):
    return subprocess.run([GIT] + list(a), check=True, capture_output=True).stdout


def blob(c, p):
    try:
        return git('show', f'{c}:{p}')
    except subprocess.CalledProcessError:
        return None


def check(name, cond, detail=''):
    print(('OK   ' if cond else 'FAIL ') + name + (f': {detail}' if detail else ''))
    if not cond:
        FAIL.append(name)


H = lambda b: hashlib.sha256(b).hexdigest()
m2 = json.loads(blob('5849d32', WP + 'MANIFEST_WP147_v2.json'))
m1b = blob('65d74da', WP + 'MANIFEST_WP147.json')
m1 = json.loads(m1b)
# (1)
for e in m2['files']:
    b = blob('5849d32', e['path'])
    check(f"(1) {e['path'].replace(WP, '')}", b is not None and H(b) == e['sha256']
          and len(b) == e['bytes'] and (b'\r' not in b) == e['lf_only'],
          f"{H(b)[:12] if b else None} bytes {len(b) if b else None}")
# (2)
pm = m2['pinned_manifest']
check('(2) pinned manifest reference', pm['path'] == WP + 'MANIFEST_WP147.json' and
      pm['commit'] == '65d74da' and pm['sha256'] == H(m1b), H(m1b)[:16])
check('(2) MANIFEST_WP147.json byte-identical at 5849d32', blob('5849d32', WP + 'MANIFEST_WP147.json') == m1b)
# (3)
pinned = set()
for e in m1['files']:
    p = e['path']
    pinned.add(p)
    a, b = blob('65d74da', p), blob('5849d32', p)
    check(f"(3) pinned {p.replace(WP, '')}", a is not None and a == b and H(a) == e['sha256']
          and len(a) == e.get('bytes', len(a)), H(a)[:12] if a else None)
for e in m1.get('external_read_only', []):
    b = blob('00050cf', e['path'])
    check(f"(3) external {e['path']} at 00050cf", b is not None and H(b) == e['sha256'])
# (4)
ns = git('diff', '--name-status', '65d74da', '5849d32').decode().splitlines()
changed = {l.split('\t')[-1]: l.split('\t')[0] for l in ns}
check('(4) no pinned path changed 65d74da..5849d32', not (pinned & set(changed)),
      str(sorted(pinned & set(changed))))
wp_changed = {p: s for p, s in changed.items() if p.startswith(WP)}
for p, s in sorted(wp_changed.items()):
    print(f'     {s} {p.replace(WP, "")}')
# (5)
listed = {e['path'] for e in m2['files']}
added = {p for p, s in wp_changed.items() if s == 'A'}
KNOWN_UNLISTED = {WP + 'MANIFEST_WP147_v2.json', WP + 'REPORT_WORDING_V2.md'}   # finding M1
check('(5) manifest lists exactly the added wpoint files except itself and REPORT_WORDING_V2.md',
      listed == added - KNOWN_UNLISTED and KNOWN_UNLISTED <= added,
      f'unlisted added: {sorted(p.replace(WP, "") for p in added - listed)}; '
      f'listed-not-added: {sorted(p.replace(WP, "") for p in listed - added)}')
print('     M1 (cosmetic): REPORT_WORDING_V2.md (added) and checkpoint.json (modified) are in neither '
      'manifest, although the v2 note says everything not listed is pinned by MANIFEST_WP147.json; '
      'neither file is evidence.')
mod = sorted(p.replace(WP, '') for p, s in wp_changed.items() if s != 'A')
print(f'     modified (not added) wpoint files: {mod}; pinned? {[m for m in mod if WP + m in pinned]}')
print('MANIFEST CHECK OK' if not FAIL else f'MANIFEST CHECK FAILED: {FAIL}')
sys.exit(1 if FAIL else 0)
