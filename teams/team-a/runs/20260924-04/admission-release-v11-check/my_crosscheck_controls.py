"""Non-author crosscheck check, release v1 vs v1.1, on the E1 negative controls (run 20260924-04, admission-release-v11-check).

Standard library only; no assert statements.  crosscheck_v1.py of both releases (work copies) is run as a
program under test on: the release V-control (E1 at L = V), the release E1 rational control at
L = 46755301/10^7, and Team B's E1 rational packing at L = V (git show 49d4f23, copied to tmp/ by replay.sh);
plain and --require-improvement.  Expected (E1 is an actual packing at U < V and is never excluded):
v1.1 gives exit 0 AGREE FEASIBLE L_vs_U 'greater' improvement false (plain) and exit 1 (flagged), and its
JSON equals v1's after replacing the v1 R2 sha256 by the v1.1 R2 sha256.  Pin enforcement: v1.1 crosscheck
beside v1's R2, and beside a one-byte-appended R2, must exit 2 CHECKER_PIN_MISMATCH.
Note: crosscheck makes its private temporary copy in the system temp directory, by design.
Usage: /opt/homebrew/bin/python3 -B my_crosscheck_controls.py      last line: XCCTRL OK|FAIL
"""
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PY = '/opt/homebrew/bin/python3'
V1, V11 = HERE/'work'/'v1', HERE/'work'/'v11'
CTRL = [V11/'control_packing_at_V.json', V11/'control_E1_rational_L_4.6755301.json', HERE/'tmp'/'e1_rational_at_V_teamB.json']
BAD = []


def ok(label, cond, detail=''):
    print('%-4s %s%s' % ('OK' if cond else 'BAD', label, (' -- %s' % (detail,)) if detail and not cond else ''))
    if not cond:
        BAD.append(label)


def xc(rel, flags, path):
    r = subprocess.run([PY, '-I', '-B', str(rel/'crosscheck_v1.py')] + flags + ['--', str(path)], capture_output=True, timeout=7200)
    try:
        return r.returncode, json.loads(r.stdout)
    except Exception:
        return r.returncode, None


def main():
    so = hashlib.sha256((V1/'admit_indep_R2.py').read_bytes()).hexdigest()
    sn = hashlib.sha256((V11/'admit_indep_R2.py').read_bytes()).hexdigest()
    for path in CTRL:
        for flags, want in (([], 0), (['--require-improvement'], 1)):
            c11, o11 = xc(V11, flags, path)
            c1, o1 = xc(V1, flags, path)
            same = o1 is not None and json.loads(json.dumps(o1).replace(so, sn)) == o11
            good = (c11 == want and c1 == want and o11 is not None and o11.get('crosscheck') == 'AGREE'
                    and o11.get('feasibility') == 'FEASIBLE' and o11.get('L_vs_U') == 'greater'
                    and o11.get('improvement') is False and same)
            ok('%s %s: v1.1 exit %s %s %s %s improvement %s; equal to v1 up to the R2 sha' % (
                path.name, ' '.join(flags) or 'plain', c11, (o11 or {}).get('crosscheck'), (o11 or {}).get('feasibility'),
                (o11 or {}).get('L_vs_U'), (o11 or {}).get('improvement')), good, (c1, same))
    # pin enforcement
    for label, data in (('v1 R2 beside the v1.1 crosscheck', (V1/'admit_indep_R2.py').read_bytes()),
                        ('one-byte-appended R2', (V11/'admit_indep_R2.py').read_bytes() + b'\n')):
        rel = HERE/'tmp'/'xcpin'
        shutil.rmtree(rel, ignore_errors=True)
        shutil.copytree(V11, rel)
        (rel/'admit_indep_R2.py').write_bytes(data)
        c, o = xc(rel, [], CTRL[0])
        ok('pin enforced (%s): exit 2 CHECKER_PIN_MISMATCH' % label, c == 2 and (o or {}).get('crosscheck') == 'CHECKER_PIN_MISMATCH', c)
        shutil.rmtree(rel, ignore_errors=True)
    print('XCCTRL %s (%d bad)' % ('OK' if not BAD else 'FAIL', len(BAD)))
    return 0 if not BAD else 1


if __name__ == '__main__':
    sys.exit(main())
