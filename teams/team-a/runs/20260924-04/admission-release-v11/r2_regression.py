"""R2 v1 -> v1.1 verdict regression (run 20260924-04, admission-release-v11). Standard library; no assert.

Runs the OLD R2 (release v1 copy, sha256 6549fc62...) and the NEW R2 (release v1.1 copy) as
subprocesses (python -I -B, full option names, candidate after '--') on every existing R2 control:
  - the 75 admission-audit corpus files (run 20260923-03 admission-audit/controls, EXPECTED.json),
  - the 18 generated files of resolve/adversary-admit-f0/gen,
  - the release V-control and E1 rational control,
in the modes: plain, --require-improvement, --witnesses, --allow-extra-keys,
--witnesses --require-improvement, and plain with PYTHONINTMAXSTRDIGITS=640 (not isolated).
PASS iff for every (file, mode) the exit codes are equal and the stdout JSON objects are equal after
removing the single self-identity member 'checker_sha256' (which must equal each program's own sha256).
For the corpus files the plain and flagged exit codes must also equal EXPECTED 'mine' / 'mine_require_improvement'.
Usage: /opt/homebrew/bin/python3 -B teams/team-a/runs/20260924-04/admission-release-v11/r2_regression.py [--jobs 2]
Expected last line: R2 REGRESSION OK
"""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUNS = HERE.parents[1]
OLD = RUNS/'20260923-04'/'admission-release'/'v1'/'admit_indep_R2.py'
NEW = HERE/'v11'/'admit_indep_R2.py'
CORPUS = RUNS/'20260923-03'/'admission-audit'/'controls'
GEN = RUNS/'20260923-03'/'resolve'/'adversary-admit-f0'/'gen'
MODES = [('plain', [], None), ('flag', ['--require-improvement'], None), ('witnesses', ['--witnesses'], None),
         ('extra', ['--allow-extra-keys'], None), ('wit+flag', ['--witnesses', '--require-improvement'], None),
         ('env640', [], '640')]


def run(prog, path, flags, env640):
    env = None
    cmd = [sys.executable, '-I', '-B', str(prog)] + flags + ['--', str(path)]
    if env640:
        env = dict(os.environ, PYTHONINTMAXSTRDIGITS=env640)
        cmd = [sys.executable, '-B', str(prog)] + flags + ['--', str(path)]
    r = subprocess.run(cmd, capture_output=True, timeout=3600, env=env)
    try:
        out = json.loads(r.stdout)
    except Exception:
        out = None
    return r.returncode, out


def job(path, mode):
    name, flags, env = mode
    co, oo = run(OLD, path, flags, env)
    cn, on = run(NEW, path, flags, env)
    return path, name, co, oo, cn, on


def main(argv):
    jobs = int(argv[argv.index('--jobs')+1]) if '--jobs' in argv else 2
    sha_old = hashlib.sha256(OLD.read_bytes()).hexdigest()
    sha_new = hashlib.sha256(NEW.read_bytes()).hexdigest()
    expected = json.loads((CORPUS/'EXPECTED.json').read_text())
    files = [CORPUS/n for n in sorted(expected)] + sorted(GEN.glob('*.json')) + \
            [HERE/'v11'/'control_packing_at_V.json', HERE/'v11'/'control_E1_rational_L_4.6755301.json']
    problems, hist = [], {}
    with ThreadPoolExecutor(max_workers=jobs) as ex:
        results = list(ex.map(lambda a: job(*a), [(f, m) for f in files for m in MODES]))
    for path, mode, co, oo, cn, on in results:
        hist[cn] = hist.get(cn, 0) + 1
        if co != cn:
            problems.append('%s %s: exit old %s new %s' % (path.name, mode, co, cn))
        if (oo is None) != (on is None):
            problems.append('%s %s: JSON output present old %s new %s' % (path.name, mode, oo is not None, on is not None))
        if oo is not None and on is not None:
            if oo.get('checker_sha256') != sha_old or on.get('checker_sha256') != sha_new:
                problems.append('%s %s: checker_sha256 not the program hash' % (path.name, mode))
            a = {k: v for k, v in oo.items() if k != 'checker_sha256'}
            b = {k: v for k, v in on.items() if k != 'checker_sha256'}
            if a != b:
                problems.append('%s %s: outputs differ beyond checker_sha256' % (path.name, mode))
        if path.parent == CORPUS and mode in ('plain', 'flag'):
            want = expected[path.name]['mine' if mode == 'plain' else 'mine_require_improvement']
            if cn != want:
                problems.append('%s %s: new exit %s, EXPECTED %s' % (path.name, mode, cn, want))
    print('old R2 sha256 %s' % sha_old)
    print('new R2 sha256 %s' % sha_new)
    print('files %d (corpus %d, gen %d, release controls 2), modes %d, runs per program %d, new exit histogram %s'
          % (len(files), len(expected), len(files)-len(expected)-2, len(MODES), len(results), dict(sorted(hist.items()))))
    for p in problems[:30]:
        print('  PROBLEM:', p)
    print('R2 REGRESSION OK' if not problems else 'R2 REGRESSION FAILED (%d problems)' % len(problems))
    return 0 if not problems else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
