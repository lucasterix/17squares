"""Close-out replay driver (reproducibility only). Run from the worktree root:
/opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/closeout/replay-mp/replay_driver.py
Writes replay_log.json next to itself. Does not modify producer files except by
running their checkers (which rewrite their own JSON outputs)."""
import hashlib, json, subprocess, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[6]
RUN = 'teams/team-a/runs/20260923-01'
PY = '/opt/homebrew/bin/python3'
JOBS = [  # (directory, script, cwd relative to ROOT, output files)
 ('mp-audit-analytic', 'own_kernel_check.py', '.', ['own_kernel_check.json']),
 ('mp-audit-analytic', 'geometry_check.py', '.', ['geometry_check.json']),
 ('mp-audit-analytic', 'e1_control.py', '.', ['e1_control.json']),
 ('mp-audit-analytic', 'tex_structure_check.py', '.', ['tex_structure_check.json']),
 ('mp-audit-replay', 'my_kernel.py', RUN + '/mp-audit-replay', []),
 ('mp-audit-replay', 'replay_mp.py', RUN + '/mp-audit-replay', ['replay_mp.json']),
 ('mp-audit-replay', 'window_geometry_check.py', RUN + '/mp-audit-replay', ['window_geometry_check.json']),
 ('mp-audit-replay', 'coverage_edge_cases.py', RUN + '/mp-audit-replay', ['coverage_edge_cases.json']),
 ('mp-audit-replay', 'probe_dependence.py', RUN + '/mp-audit-replay', ['probe_dependence.json']),
 ('mp-audit-replay', 'threshold_scan.py', RUN + '/mp-audit-replay', ['threshold_scan.json']),
 ('mp-audit-replay', 'capacity_enum.py', RUN + '/mp-audit-replay', ['capacity_enum.json']),
 ('mp-audit-replay', 'e1_control.py', RUN + '/mp-audit-replay', ['e1_control.json']),
]
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
log = []
for d, s, cwd, outs in JOBS:
    ddir = ROOT / RUN / d
    script = s if cwd != '.' else f'{RUN}/{d}/{s}'
    before = {o: sha(ddir / o) for o in outs}
    cmd = ['perl', '-e', 'alarm shift; exec @ARGV', '1500', PY, '-B', script]
    t0 = time.time()
    r = subprocess.run(cmd, cwd=ROOT / cwd, capture_output=True, text=True)
    dt = round(time.time() - t0, 2)
    after = {o: sha(ddir / o) for o in outs}
    tail = (r.stdout.strip().splitlines() or [''])[-3:]
    err = (r.stderr.strip().splitlines() or [''])[-3:]
    rec = dict(directory=d, script=s, cwd=cwd, command=' '.join(cmd[:3]) + " 1500 " + PY + ' -B ' + script,
               exit=r.returncode, seconds=dt, before=before, after=after,
               identical=all(before[o] == after[o] for o in outs), tail=tail, stderr_tail=err)
    log.append(rec)
    print(d, s, 'exit', r.returncode, 's', dt, 'identical', rec['identical'], '|', tail[-1][:120], flush=True)
(Path(__file__).resolve().parent / 'replay_log.json').write_text(json.dumps(log, indent=1) + '\n')
