"""Run every checker of this directory in sequence (single process).
Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/cm9-audit-replay/run_all.py
Expected: five lines 'PASS <checker>' and final 'ALL PASS' (about 2-3 minutes)."""
import subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ok = True
for name in ('check_constants.py', 'check_profile_scope.py', 'check_mutations_geometry.py',
             'check_controls_e1.py', 'check_geometry.py'):
    r = subprocess.run([sys.executable, str(HERE / name)], capture_output=True, text=True)
    good = r.returncode == 0
    ok &= good
    print('PASS' if good else 'FAIL', name)
    if not good:
        print(r.stdout[-2000:], r.stderr[-2000:])
print('ALL PASS' if ok else 'SOME FAIL')
sys.exit(0 if ok else 1)
