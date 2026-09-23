#!/usr/bin/env python3
"""Repeat the worker-death case of v2_decide_fuzz.py (own code) with a 60 s watchdog each.
Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/wp1-repaired-check/die_repeat.py [reps]
Prints one line per repetition: 'reject (worker-failure) ...' or 'HANG (killed)'; never ACCEPT expected."""
import os, signal, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
reps = int(sys.argv[1]) if len(sys.argv) > 1 else 8
hangs = acc = 0
for i in range(reps):
    p = subprocess.Popen([sys.executable, os.path.join(HERE, 'v2_decide_fuzz.py'), '--die-case'],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
    try:
        so, _ = p.communicate(timeout=60); out = so.strip()
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL); p.communicate(); out = 'HANG (killed after 60 s)'; hangs += 1
    acc += out.startswith('ACCEPT')
    print(f"rep {i}: {out}", flush=True)
print(f"DIE REPEAT: {reps} reps, hangs {hangs}, accepts {acc}")
