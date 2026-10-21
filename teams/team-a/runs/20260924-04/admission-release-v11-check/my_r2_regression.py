"""Non-author R2 verdict regression, release v1 vs v1.1 (run 20260924-04, admission-release-v11-check).

Standard library only; no assert statements.  Both R2 copies (work/v1, work/v11) are run as programs
under test: python3 -I -B R2 FLAGS -- PATH.  Inputs (read-only):
  - the 75 admission-audit corpus files (teams/team-a/runs/20260923-03/admission-audit/controls),
  - the 18 files of teams/team-a/runs/20260923-03/resolve/adversary-admit-f0/gen,
  - the release V-control and E1 rational control (work/v11),
  - Team B's E1 rational packing at L = V (git show 49d4f23:...lp-branch/e1_rational_at_V.json, copied
    to tmp/ by replay.sh; its format may differ -- only equality of the two versions matters there).
Modes: 8 flag sets (plain, --require-improvement, --witnesses, --allow-extra-keys, --quiet,
--witnesses --require-improvement, --allow-extra-keys --require-improvement, all four flags).
PASS iff for every (file, mode): equal exit codes, and stdout BYTES equal after replacing the v1 R2
sha256 by the v1.1 R2 sha256 (the only member expected to differ, 'checker_sha256'); and the V-control
and both E1 controls are always FEASIBLE or FEASIBLE_NOT_IMPROVEMENT (never VIOLATION or rejected) (E1 is an actual packing at L = V > U).
Usage: /opt/homebrew/bin/python3 -B my_r2_regression.py [--jobs 2]     last line: R2REG OK|FAIL
"""
import hashlib
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = HERE.parents[1]
PY = '/opt/homebrew/bin/python3'
OLD, NEW = HERE/'work'/'v1'/'admit_indep_R2.py', HERE/'work'/'v11'/'admit_indep_R2.py'
MODES = [[], ['--require-improvement'], ['--witnesses'], ['--allow-extra-keys'], ['--quiet'],
         ['--witnesses', '--require-improvement'], ['--allow-extra-keys', '--require-improvement'],
         ['--witnesses', '--allow-extra-keys', '--quiet', '--require-improvement']]


def files():
    c = sorted(p for p in (RUNS/'20260923-03'/'admission-audit'/'controls').glob('*.json') if p.name != 'EXPECTED.json')
    g = sorted((RUNS/'20260923-03'/'resolve'/'adversary-admit-f0'/'gen').iterdir())
    ctrl = [HERE/'work'/'v11'/'control_packing_at_V.json', HERE/'work'/'v11'/'control_E1_rational_L_4.6755301.json',
            HERE/'tmp'/'e1_rational_at_V_teamB.json']
    return c, g, ctrl


def run(prog, flags, path):
    r = subprocess.run([PY, '-I', '-B', str(prog)] + flags + ['--', str(path)], capture_output=True, timeout=3600)
    return r.returncode, r.stdout


def job(a):
    path, flags = a
    return path, flags, run(OLD, flags, path), run(NEW, flags, path)


def main(argv):
    jobs = int(argv[argv.index('--jobs')+1]) if '--jobs' in argv else 2
    so = hashlib.sha256(OLD.read_bytes()).hexdigest().encode()
    sn = hashlib.sha256(NEW.read_bytes()).hexdigest().encode()
    c, g, ctrl = files()
    allf = c + g + ctrl
    print('files: corpus %d, gen %d, controls %d; modes %d; runs per version %d' % (len(c), len(g), len(ctrl), len(MODES),
          len(allf)*len(MODES)))
    with ThreadPoolExecutor(max_workers=jobs) as ex:
        res = list(ex.map(job, [(p, m) for p in allf for m in MODES]))
    bad, hist, sha_seen = [], {}, 0
    ctrl_status = {}
    for path, flags, (co, oo), (cn, on) in res:
        hist[cn] = hist.get(cn, 0) + 1
        sha_seen += (sn in on)
        if co != cn or oo.replace(so, sn) != on or (so in on):
            bad.append((path.name, flags, co, cn))
        if path in ctrl:
            try:
                st = json.loads(on).get('status')
            except Exception:
                st = on.decode(errors='replace').split(' ')[0]
            ctrl_status.setdefault(path.name, set()).add((' '.join(flags) or 'plain', cn, st))
    for name, s in sorted(ctrl_status.items()):
        print('control %s:' % name)
        for m, code, st in sorted(s):
            print('   %-70s exit %s %s' % (m, code, st))
    e1_never_infeasible = all(st in ('FEASIBLE', 'FEASIBLE_NOT_IMPROVEMENT') and code in (0, 1)
                              for s in ctrl_status.values() for m, code, st in s)
    print('new exit histogram %s; stdout containing the v1.1 sha256: %d' % (dict(sorted(hist.items())), sha_seen))
    print('mismatches: %s' % (bad[:10] or 'none'))
    print('V-control and E1 controls always FEASIBLE / FEASIBLE_NOT_IMPROVEMENT (never VIOLATION or rejected): %s' % e1_never_infeasible)
    ok = not bad and e1_never_infeasible
    print('R2REG %s' % ('OK' if ok else 'FAIL'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
