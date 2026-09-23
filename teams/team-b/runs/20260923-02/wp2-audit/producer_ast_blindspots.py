#!/usr/bin/env python3
"""producer_ast_blindspots.py -- does the PRODUCER's tests_v2/ast_identity_v2.py detect kernel
changes made by rebinding (not redefining) kernel globals?  Evidence-tool audit only; it says
nothing about the actual v2 bytes (those are covered by kernel_identity.py, which passes).

A scratch tree <tmp>/wp147-adv/{wp_adv_check.py (pinned v1 copy), wp_adv_check_v2.py (mutant),
tests_v2/ast_identity_v2.py (unchanged copy of the producer script)} is built; the producer
script resolves V1/V2 relative to its own location, so it checks the mutant.  Each mutant is
also checked with kernel_identity.py.  The pinned files are never modified.
  P1  `EXX, _z = 31, 0` inserted before CHECKER_NAME (tuple-target rebinding of a kernel constant)
  P2  `EXX += 1` inserted before CHECKER_NAME (augmented assignment)
  P3  `global EXX` + `EXX = 31` at the start of main() (rebinding from changed code; affects
      make_tasks in the parent, and under the fork start method also the workers)
  P4  `r_floor.__code__ = (lambda tau, S, T: 0).__code__` inserted before CHECKER_NAME
  P0  unmutated v2 (control: both tools must accept)
Usage: python -B producer_ast_blindspots.py [--json OUT]
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
ADV = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260923-01', 'wp147-adv')
KI = os.path.join(HERE, 'kernel_identity.py')
ANCHOR = "CHECKER_NAME = 'wp_adv_check_v2.py'\n"
MAIN_ANCHOR = "    mode = 'resume' if a.resume else 'fresh'\n"


def main(argv):
    out = argv[argv.index('--json') + 1] if '--json' in argv else None
    with open(os.path.join(ADV, 'wp_adv_check_v2.py'), 'rb') as f:
        src = f.read().decode('ascii')
    muts = {'P0': src,
            'P1': src.replace(ANCHOR, 'EXX, _z = 31, 0\n' + ANCHOR, 1),
            'P2': src.replace(ANCHOR, 'EXX += 1\n' + ANCHOR, 1),
            'P3': src.replace(MAIN_ANCHOR, MAIN_ANCHOR + '    global EXX\n    EXX = 31\n', 1),
            'P4': src.replace(ANCHOR, 'r_floor.__code__ = (lambda tau, S, T: 0).__code__\n' + ANCHOR, 1)}
    res = {}
    with tempfile.TemporaryDirectory(prefix='ast_blind_') as tmp:
        top = os.path.join(tmp, 'wp147-adv')
        os.makedirs(os.path.join(top, 'tests_v2'))
        shutil.copyfile(os.path.join(ADV, 'wp_adv_check.py'), os.path.join(top, 'wp_adv_check.py'))
        shutil.copyfile(os.path.join(ADV, 'tests_v2', 'ast_identity_v2.py'),
                        os.path.join(top, 'tests_v2', 'ast_identity_v2.py'))
        for name, msrc in muts.items():
            with open(os.path.join(top, 'wp_adv_check_v2.py'), 'w', encoding='ascii', newline='\n') as f:
                f.write(msrc)
            p = subprocess.run([sys.executable, '-B', os.path.join(top, 'tests_v2', 'ast_identity_v2.py')],
                               capture_output=True, text=True, timeout=120)
            try:
                pv = json.loads(p.stdout)['verdict']
            except (ValueError, KeyError):
                pv = 'unparseable output'
            q = subprocess.run([sys.executable, '-B', KI, os.path.join(top, 'wp_adv_check.py'),
                                os.path.join(top, 'wp_adv_check_v2.py')], capture_output=True, text=True, timeout=120)
            res[name] = {'mutation_applied': name == 'P0' or msrc != src,
                         'producer_ast_identity_exit': p.returncode, 'producer_verdict': pv,
                         'kernel_identity_exit': q.returncode}
            print(name, res[name], flush=True)
    if out:
        with open(out, 'w', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps(res, indent=1) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
