#!/usr/bin/env python3
"""manifest_check_own.py -- Team A's own check of Team B's MANIFEST_WP2_v2.json at 12d1f95.
Written by the non-author wp2-review; does not import or run Team B code.  Uses only
read-only `git show` / `git diff`.  Checks, for every manifest entry, the sha256 of the git
blob at 12d1f95 (raw bytes and LF-normalised bytes); that the PINNED files are unchanged
between the baseline 106a8fa and 12d1f95; that the external inputs at 12d1f95 equal the
master's bytes at 8aa475b (Team B paths: the released producer commit 65d74da); that the directory contains no file shadowing a stdlib module
imported by the checker; and the restored-file incident (b36d461 -> 12d1f95 vs WIP bb824753).
Run from the worktree root:
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-04/wp2-review/manifest_check_own.py
Exit 0 iff every check passes.  Prints a compact summary; writes manifest_check_own.json.
"""
import hashlib
import json
import os
import subprocess
import sys

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
B = '12d1f9586f0992017f9b041754e110b9e385676e'
BASE = '106a8fa'
MASTER = '8aa475b'
DIR = 'teams/team-b/runs/20260923-01/wp147-adv/'
HERE = os.path.dirname(os.path.abspath(__file__))


def show(rev, path):
    p = subprocess.run([GIT, 'show', f'{rev}:{path}'], capture_output=True)
    return p.stdout if p.returncode == 0 else None


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if not __debug__:
        raise RuntimeError('do not run with -O')
    man = json.loads(show(B, DIR + 'MANIFEST_WP2_v2.json'))
    out = {'commit': B, 'manifest_sha256': sha(show(B, DIR + 'MANIFEST_WP2_v2.json')), 'problems': []}
    n = 0
    crlf = []
    for sect, prefix in (('pinned', DIR), ('new_files', DIR), ('external_inputs', '')):
        for p, h in man[sect].items():
            n += 1
            b = show(B, prefix + p)
            if b is None:
                out['problems'].append(f'{sect}: missing at 12d1f95: {p}')
                continue
            if b'\r\n' in b:
                crlf.append(p)
            if sha(b.replace(b'\r\n', b'\n')) != h:
                out['problems'].append(f'{sect}: LF-sha mismatch {p}')
            if sha(b) != h:
                out['problems'].append(f'{sect}: raw-sha mismatch {p}')
    out['entries_checked'] = n
    out['files_with_crlf'] = crlf
    # pinned files unchanged since the baseline 106a8fa
    changed = []
    for p in man['pinned']:
        if show(BASE, DIR + p) != show(B, DIR + p):
            changed.append(p)
    out['pinned_changed_since_106a8fa'] = changed
    if changed:
        out['problems'].append(f'pinned files changed since baseline: {changed}')
    # external inputs equal master's bytes at 8aa475b
    # (Team B-owned external inputs are compared with Team B's released producer commit
    #  65d74da, which the master's RELEASE_COMPARISON.json pins; master paths with 8aa475b.)
    ext_diff = [p for p in man['external_inputs']
                if show('65d74da' if p.startswith('teams/team-b/') else MASTER, p) != show(B, p)]
    out['external_differs_from_8aa475b'] = ext_diff
    if ext_diff:
        out['problems'].append(f'external inputs differ from master 8aa475b: {ext_diff}')
    # files of the directory at 12d1f95 not covered by the manifest
    ls = subprocess.run([GIT, 'ls-tree', '-r', '--name-only', B, DIR], capture_output=True,
                        text=True, check=True).stdout.split()
    listed = set(man['pinned']) | set(man['new_files'])
    out['unlisted_in_dir'] = sorted(p[len(DIR):] for p in ls if p[len(DIR):] not in listed)
    # stdlib shadowing next to the checker (sys.path[0] is the script directory)
    mods = {'argparse', 'hashlib', 'json', 'os', 're', 'sys', 'time', 'multiprocessing'}
    shadow = [p for p in ls if '/' not in p[len(DIR):] and p.endswith('.py')
              and p[len(DIR):-3] in mods]
    shadow += [p for p in ls if p[len(DIR):].split('/')[0] in mods]
    out['stdlib_shadowing_files'] = shadow
    if shadow:
        out['problems'].append(f'stdlib-shadowing files: {shadow}')
    # v1 / v2 pins
    v1 = sha(show(B, DIR + 'wp_adv_check.py'))
    v2 = sha(show(B, DIR + 'wp_adv_check_v2.py'))
    out['v1_sha256'] = v1
    out['v2_sha256'] = v2
    out['v1_equals_master_frozen_adversary'] = (
        show(B, DIR + 'wp_adv_check.py') ==
        show(MASTER, 'research/master/wp-master-audit-20260923/inputs/adversary/wp_adv_check.py'))
    if v1 != '0759458b734b37614c759b45a91be683b3d9ce6c3c425d324e182c6ee5c5f3d2':
        out['problems'].append('v1 pin')
    if v2 != '7d59987e6ff22f92ac6df01e1b0b07a10f3fe9d607f6501e59dc6b96a14c9cac':
        out['problems'].append('v2 pin')
    if not out['v1_equals_master_frozen_adversary']:
        out['problems'].append('v1 differs from the master frozen adversary input')
    # incident: repro_wp2_v1.json overwritten at b36d461, restored at 12d1f95 from WIP bb824753
    rp = DIR + 'tests_v2/results/repro_wp2_v1.json'
    inc = {'b36d461': sha(show('b36d461', rp)), '12d1f95': sha(show(B, rp)),
           'wip_bb824753': sha(show('bb824753', rp)), 'manifest': man['new_files'][
               'tests_v2/results/repro_wp2_v1.json']}
    inc['restored_equals_wip_and_manifest'] = inc['12d1f95'] == inc['wip_bb824753'] == inc['manifest']
    a = json.loads(show('b36d461', rp))
    c = json.loads(show(B, rp))

    def strip(o):
        if isinstance(o, dict):
            return {k: strip(v) for k, v in o.items() if k not in ('elapsed_s',)}
        if isinstance(o, str):
            import re
            return re.sub(r', [0-9.]+ s\)', ', <t> s)', o)
        return o
    inc['overwritten_vs_restored_differ_only_in_timings'] = strip(a) == strip(c)
    ver = {}
    for k in ('v1_fresh', 'v1_resumed_forged', 'v2_resumed_same_v1_record', 'v2_resumed_record_resigned_for_v2'):
        ver[k] = c[k]['exit_code']
    inc['restored_exit_codes'] = ver
    out['incident'] = inc
    if not inc['restored_equals_wip_and_manifest'] or not inc['overwritten_vs_restored_differ_only_in_timings']:
        out['problems'].append('incident bytes')
    # v2 at the WIP snapshot equals the pinned v2 (the restored file was produced by this v2)
    out['v2_at_wip_bb824753_equals_pinned'] = show('bb824753', DIR + 'wp_adv_check_v2.py') == show(B, DIR + 'wp_adv_check_v2.py')
    with open(os.path.join(HERE, 'manifest_check_own.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(out, indent=1) + '\n')
    print(f"entries {n}; crlf {len(crlf)}; pinned changed {len(changed)}; external differ {len(ext_diff)}; "
          f"unlisted {out['unlisted_in_dir']}; shadow {shadow}")
    print(f"incident: restored==WIP==manifest {inc['restored_equals_wip_and_manifest']}; "
          f"timing-only diff {inc['overwritten_vs_restored_differ_only_in_timings']}; exit codes {ver}; "
          f"v2@WIP==pinned {out['v2_at_wip_bb824753_equals_pinned']}")
    print('OWN MANIFEST CHECK:', 'OK' if not out['problems'] else out['problems'])
    return 0 if not out['problems'] else 1


if __name__ == '__main__':
    sys.exit(main())
