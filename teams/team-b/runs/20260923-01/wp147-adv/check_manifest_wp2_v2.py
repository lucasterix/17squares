#!/usr/bin/env python3
"""check_manifest_wp2_v2.py -- manifest of the WP-2 repair (queue task B-20260923-005 rev 1).

  python check_manifest_wp2_v2.py --check   verify MANIFEST_WP2_v2.json: every pinned file,
                                            new file and external input has the recorded
                                            sha256 (of its LF bytes: CRLF is normalised to LF
                                            before hashing, so a CRLF checkout also verifies);
                                            the pinned v1 checker is 0759458b...; and the AST
                                            identity check of the kernel passes.  Exit 0 iff OK.
  python check_manifest_wp2_v2.py --write   (author only) regenerate the manifest from disk.
Paths in the manifest are relative to this directory (pinned/new) or to the repository
root (external inputs).  Stdlib only; runs in about one second; nothing is downloaded.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
MANIFEST = os.path.join(HERE, 'MANIFEST_WP2_v2.json')
V1_SHA256 = '0759458b734b37614c759b45a91be683b3d9ce6c3c425d324e182c6ee5c5f3d2'

# the 44 git-tracked files of this directory at baseline 106a8fa (queue task B-20260923-003); PINNED.
# (runs/*.log also exist locally but are gitignored (*.log) and therefore not listed; untouched.)
PINNED = ['AUDIT.md', 'WP147_AUDIT.tex', 'audit_result.json', 'checkpoint.json', 'negative_controls.py',
          'probe_producer_cli.py', 'selftest_primitives.py', 'wp_adv_check.py',
          'probes/producer_probes.json',
          'runs/replay_147_32.json', 'runs/replay_147_32_grid7x7x5.json', 'runs/replay_legacy_4.5625.json',
          'controls/C1_max_tasks_100.json', 'controls/C3_fault_task_7.json',
          'controls/D1_single_weight_lowered.json', 'controls/D1_single_weight_lowered.txt',
          'controls/D2_single_point_moved.json', 'controls/D2_single_point_moved.txt',
          'controls/D3a_n_too_large.json', 'controls/D3a_n_too_large.txt',
          'controls/D3b_trailing_token.json', 'controls/D3b_trailing_token.txt',
          'controls/D3c_negative_token.json', 'controls/D3c_negative_token.txt',
          'controls/D3d_noninteger.json', 'controls/D3d_noninteger.txt',
          'controls/D3e_total_too_big.json', 'controls/D3e_total_too_big.txt',
          'controls/I1_L_increased_min_informational.txt',
          'controls/M1_child_gap.json', 'controls/M2_drop_second_child.json',
          'controls/M3_stop_after_1000_nodes.json', 'controls/M4_double_count.json',
          'controls/M5_drop_first_task.json', 'controls/M6_silent_child_drop.json',
          'controls/N1_W0_raised.json', 'controls/N1_W0_raised.txt',
          'controls/N2_orbit_lowered.json', 'controls/N2_orbit_lowered.txt',
          'controls/N3_orbit_moved.json', 'controls/N3_orbit_moved.txt',
          'controls/N4_L_increased_4.625.json', 'controls/N4_L_increased_4.625.txt',
          'controls/controls_result.json']
NEW = ['wp_adv_check_v2.py', 'check_manifest_wp2_v2.py',
       'tests_v2/wp2_common.py', 'tests_v2/ast_identity_v2.py', 'tests_v2/repro_wp2_v1.py',
       'tests_v2/test_wp2_resume.py', 'tests_v2/mutation_wp2.py', 'tests_v2/test_fresh_controls_v2.py',
       'tests_v2/results/ast_identity_v2.json', 'tests_v2/results/repro_wp2_v1.json',
       'tests_v2/results/test_wp2_resume.json', 'tests_v2/results/test_wp2_resume.stdout.txt',
       'tests_v2/results/mutation_wp2.json', 'tests_v2/results/mutation_wp2.stdout.txt',
       'tests_v2/results/test_fresh_controls_v2.json', 'tests_v2/results/test_fresh_controls_v2.stdout.txt',
       'runs_v2/positive_147_32_v2.json', 'runs_v2/positive_147_32_v2.stdout.txt',
       'runs_v2/master_controls_rerun.json', 'runs_v2/master_controls_rerun.stdout.txt']
EXTERNAL = ['research/master/wp-review-20260923/inputs/WP_L1176_256.txt',
            'teams/team-b/runs/20260922-01/wpoint/certs/WP_L1176_256.txt',
            'archive/legacy_workspace/certificates/lower_bound_4.5625.txt',
            'research/master/wp-master-audit-20260923/check_master_controls.py',
            'research/master/wp-master-audit-20260923/master_controls.json',
            'research/master/wp-master-audit-20260923/master_independent_replay.json',
            'research/master/wp-master-audit-20260923/inputs/adversary/wp_adv_check.py']


def lf_sha(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read().replace(b'\r\n', b'\n')).hexdigest()


def build():
    man = {'task': 'B-20260923-005 revision 1: bounded WP-2 repair of wp_adv_check.py',
           'worker': 'wp147-adv', 'baseline_head': '106a8fa',
           'hash_convention': 'sha256 of the LF bytes (CRLF normalised to LF before hashing)',
           'semantics': 'option (b): --resume runs end at best CONDITIONAL-ON-CACHE (exit 4), never VERIFIED; '
                        'fresh runs never read the progress file and print VERIFIED (exit 0) only if all task '
                        'records were computed in the same invocation',
           'pinned_v1_sha256': V1_SHA256,
           'not_listed': ['MANIFEST_WP2_v2.json (this file)', 'checkpoint_wp2.json (mutable checkpoint)'],
           'pinned': {p: lf_sha(os.path.join(HERE, p)) for p in PINNED},
           'new_files': {p: lf_sha(os.path.join(HERE, p)) for p in NEW},
           'external_inputs': {p: lf_sha(os.path.join(ROOT, p)) for p in EXTERNAL}}
    return man


def check():
    with open(MANIFEST, encoding='utf-8') as f:
        man = json.load(f)
    bad = []
    n = 0
    for sect, base in (('pinned', HERE), ('new_files', HERE), ('external_inputs', ROOT)):
        for p, h in man[sect].items():
            n += 1
            fp = os.path.join(base, p)
            if not os.path.isfile(fp):
                bad.append(f'{sect}: missing {p}')
            elif lf_sha(fp) != h:
                bad.append(f'{sect}: hash mismatch {p}')
    if man['pinned'].get('wp_adv_check.py') != V1_SHA256 or man.get('pinned_v1_sha256') != V1_SHA256:
        bad.append('pinned v1 sha256 is not 0759458b...')
    p = subprocess.run([sys.executable, '-B', os.path.join(HERE, 'tests_v2', 'ast_identity_v2.py')],
                       capture_output=True, text=True, timeout=120)
    if p.returncode != 0 or 'KERNEL IDENTICAL (only main changed)' not in p.stdout:
        bad.append('AST identity check failed')
    for b in bad:
        print('FAIL:', b)
    print(f'{n} files checked; AST identity {"ok" if "AST identity check failed" not in bad else "FAILED"}')
    print('MANIFEST CHECK:', 'OK' if not bad else f'{len(bad)} PROBLEM(S)')
    return 0 if not bad else 1


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--check', action='store_true')
    g.add_argument('--write', action='store_true')
    a = ap.parse_args()
    if a.write:
        man = build()
        with open(MANIFEST, 'w', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps(man, indent=2) + '\n')
        print('written', MANIFEST, len(man['pinned']), 'pinned,', len(man['new_files']), 'new,',
              len(man['external_inputs']), 'external')
        return 0
    return check()


if __name__ == '__main__':
    sys.exit(main())
