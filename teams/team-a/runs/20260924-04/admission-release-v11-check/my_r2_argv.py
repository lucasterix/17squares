"""Non-author argv check of admit_indep_R2.py, release v1 vs v1.1 (run 20260924-04, admission-release-v11-check).

Standard library only; no assert statements.  R2 is run only as a program under test, on the copies
work/v1/admit_indep_R2.py and work/v11/admit_indep_R2.py.  Two independent "no file read" detectors:

  (A) FIFO trap.  Every file name R2 could be asked to read in the scratch cwd (grid.json, -h, --help,
      --he, --h, and every abbreviation spelling) is a named pipe with NO writer.  open(fifo, 'rb')
      blocks forever, so if R2 opens one, the process hangs and the perl alarm (20 s) kills it
      (exit 142).  A fast exit therefore proves no candidate file was opened.  R2 is run directly:
      python3 -I -B R2 ARGS (no instrumentation).
  (B) Audit hook.  A wrapper (written to the scratch dir) installs sys.addaudithook, runs R2 with
      runpy.run_path(run_name='__main__'), and reports every 'open' event whose path lies in the scratch
      cwd.  Here the names are regular files holding the admissible 17-square grid at L = 5.
Expected for v1.1: every help spelling and every abbreviation exits 2, prints no verdict on stdout,
opens no scratch file (A and B).  Positive controls: full names with the path (also a file named '-h'
after '--') verify the grid (exit 0 FEASIBLE; exit 1 with --require-improvement, since 5 > U).
For v1 the same table is printed to show the defect that v1.1 repairs (help exits 0, abbreviations
are accepted and read the file).
Usage: /opt/homebrew/bin/python3 -B my_r2_argv.py        last line: R2ARGV OK|FAIL
"""
import json
import os
import shutil
import subprocess
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
PY = '/opt/homebrew/bin/python3'
R2 = {'v1': HERE/'work'/'v1'/'admit_indep_R2.py', 'v1.1': HERE/'work'/'v11'/'admit_indep_R2.py'}
TMP = HERE/'tmp'/'r2argv'
HELP = [['-h'], ['--help'], ['--he'], ['--hel'], ['--h'], ['-h', 'grid.json'], ['grid.json', '-h'],
        ['--help', 'grid.json'], ['grid.json', '--help'], ['--witnesses', '-h', 'grid.json'], ['-?'], ['--help=1']]
ABBR = [['--require', 'grid.json'], ['--require-imp', 'grid.json'], ['--r', 'grid.json'], ['--witn', 'grid.json'],
        ['--w', 'grid.json'], ['--allow', 'grid.json'], ['--allow-extra', 'grid.json'], ['--qu', 'grid.json'],
        ['--q', 'grid.json'], ['grid.json', '--witn'], ['--require=', 'grid.json'], ['--quiet=1', 'grid.json'],
        ['--witnesses', '--require', 'grid.json'], ['--', '--require', 'grid.json']]
POS = [(['grid.json'], 0, 'FEASIBLE'), (['--witnesses', '--', '-h'], 0, 'FEASIBLE'), (['--', '--help'], 0, 'FEASIBLE'),
       (['--require-improvement', 'grid.json'], 1, 'FEASIBLE_NOT_IMPROVEMENT'),
       (['--witnesses', '--allow-extra-keys', '--', 'grid.json'], 0, 'FEASIBLE'),
       (['--quiet', 'grid.json'], 0, None)]
TRAP_NAMES = ['grid.json', '-h', '--help', '--he', '--h', '--require', '--witn', '--allow', '--qu', '-?', '--help=1']
WRAPPER = r'''
import json, os, runpy, sys
prog, cwd = sys.argv[1], os.path.realpath(os.getcwd())
opened = []
def hook(event, args):
    if event == 'open' and args and isinstance(args[0], (str, bytes, os.PathLike)):
        p = os.fsdecode(args[0])
        if not isinstance(args[0], int) and os.path.dirname(os.path.realpath(p)) == cwd:
            opened.append(os.path.basename(p))
sys.addaudithook(hook)
sys.argv = [prog] + sys.argv[2:]
code = 0
try:
    runpy.run_path(prog, run_name='__main__')
except SystemExit as e:
    code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
sys.stdout.flush()
sys.stderr.write('\nAUDIT ' + json.dumps({'exit': code, 'opened': opened}) + '\n')
os._exit(code)
'''


def grid():
    return {'L': '5', 'squares': [{'x': str(F(2*(i % 5)+1, 2)), 'y': str(F(2*(i//5)+1, 2)), 'cos': '1', 'sin': '0'}
                                  for i in range(17)]}


def status(stdout):
    try:
        return json.loads(stdout).get('status')
    except Exception:
        return None


def verdict_printed(stdout):
    return b'"status"' in stdout or b'exit=' in stdout


def main():
    shutil.rmtree(TMP, ignore_errors=True)
    trap, reg = TMP/'fifo', TMP/'files'
    trap.mkdir(parents=True)
    reg.mkdir(parents=True)
    body = json.dumps(grid())
    for n in TRAP_NAMES:
        os.mkfifo(trap/n)
        (reg/n).write_text(body)
    (TMP/'wrap.py').write_text(WRAPPER)
    bad, rows = [], []
    for ver in ('v1', 'v1.1'):
        for kind, cases in (('help', HELP), ('abbrev', ABBR)):
            for args in cases:
                # (A) FIFO trap, direct run
                ra = subprocess.run(['perl', '-e', 'alarm shift; exec @ARGV', '20', PY, '-I', '-B', str(R2[ver])] + args,
                                    cwd=str(trap), capture_output=True)
                # (B) audit hook on regular files
                rb = subprocess.run([PY, '-I', '-B', str(TMP/'wrap.py'), str(R2[ver])] + args, cwd=str(reg), capture_output=True)
                aud = {}
                for line in rb.stderr.decode(errors='replace').splitlines():
                    if line.startswith('AUDIT '):
                        aud = json.loads(line[6:])
                row = dict(ver=ver, kind=kind, args=args, fifo_exit=ra.returncode, fifo_verdict=verdict_printed(ra.stdout),
                           hook_exit=rb.returncode, hook_opened=aud.get('opened'), hook_verdict=verdict_printed(rb.stdout))
                good = (ra.returncode == 2 and not row['fifo_verdict'] and rb.returncode == 2 and aud.get('exit') == 2
                        and aud.get('opened') == [] and not row['hook_verdict'])
                row['repaired_behaviour'] = good
                rows.append(row)
                if ver == 'v1.1' and not good:
                    bad.append((ver, args))
        for args, code, st in POS:
            rb = subprocess.run([PY, '-I', '-B', str(TMP/'wrap.py'), str(R2[ver])] + args, cwd=str(reg), capture_output=True)
            aud = {}
            for line in rb.stderr.decode(errors='replace').splitlines():
                if line.startswith('AUDIT '):
                    aud = json.loads(line[6:])
            direct = subprocess.run([PY, '-I', '-B', str(R2[ver])] + args, cwd=str(reg), capture_output=True)
            s = status(direct.stdout)
            good = (direct.returncode == code and rb.returncode == code and (st is None or s == st)
                    and (st is not None or direct.stdout.startswith(b'FEASIBLE exit=0'))
                    and args[-1] in (aud.get('opened') or []))
            rows.append(dict(ver=ver, kind='positive', args=args, exit=direct.returncode, status=s,
                             opened=aud.get('opened'), ok=good))
            if not good:
                bad.append((ver, args))
    (HERE/'logs'/'my_r2_argv.json').write_text(json.dumps(rows, indent=1))
    for r in rows:
        if r['kind'] == 'positive':
            print('%-5s positive %-48s exit %s status %s opened %s %s' % (r['ver'], ' '.join(r['args']), r['exit'], r['status'],
                  r['opened'], 'OK' if r['ok'] else 'BAD'))
        else:
            print('%-5s %-6s %-40s fifo-exit %3s hook-exit %s opened %-14s verdict %s %s' % (
                r['ver'], r['kind'], ' '.join(r['args']), r['fifo_exit'], r['hook_exit'], r['hook_opened'],
                r['fifo_verdict'] or r['hook_verdict'], 'repaired' if r['repaired_behaviour'] else 'NOT-repaired'))
    v1_defect = [r for r in rows if r['ver'] == 'v1' and r['kind'] != 'positive' and not r['repaired_behaviour']]
    print('v1 rows showing the O-R2-help defect: %d of %d' % (len(v1_defect), len(HELP) + len(ABBR)))
    print('R2ARGV %s (v1.1 failures: %s)' % ('OK' if not bad else 'FAIL', bad or 'none'))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
