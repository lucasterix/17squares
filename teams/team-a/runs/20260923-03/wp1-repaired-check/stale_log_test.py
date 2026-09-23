#!/usr/bin/env python3
"""Own check: an option error leaves a pre-existing --log file untouched (derived: GuardedParser.error
exits inside parse_args, before the first write_log at v2 line 532). Information only: acceptance is
stdout VERIFIED + exit 0, never a log.  Object under attack: sha-checked copy.
Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/wp1-repaired-check/stale_log_test.py"""
import json, os, shutil, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(H, 'positive_run', 'v2_default_procs2.json')
dst = os.path.join(H, 'out_logs', 'stale.json')
os.makedirs(os.path.dirname(dst), exist_ok=True)
shutil.copyfile(src, dst)
r = subprocess.run([sys.executable, os.path.join(H, 'object_under_attack', 'wp_verify_v2.py'),
                    os.path.join(H, 'controls', 'empty5.txt'), '--grid', '0', '--log', dst],
                   capture_output=True, text=True)
st = json.load(open(dst)).get('status')
print('rc', r.returncode, '|', r.stdout.strip()[:70], '| log status after run:', st)
print('STALE LOG:', 'stale VERIFIED survives an option error (information)' if st == 'VERIFIED' else 'log overwritten')
