#!/usr/bin/env python3
"""kernel_identity_mutants.py -- sensitivity/specificity controls for kernel_identity.py.

Builds scratch mutants of wp_adv_check_v2.py in a temporary directory (the pinned files are
never modified) and runs kernel_identity.py (v1 vs mutant) on each.
  K1  run_task: `tot >= W0` -> `tot + 1 >= W0`                     expect exit 1 (A, C)
  K2  module-level `EXX = 31` appended after make_tasks            expect exit 1 (B, C)
  K3  module-level `abs = lambda v: v` before main (builtin shadow) expect exit 1 (B, C)
  K4  new helper with `global W` rebinding W                        expect exit 1 (B)
  K5  main() writes W['FAR'] = 0                                    expect exit 1 (B)
  K6  `from math import *` before main                              expect exit 1 (B)
  K7  `r_floor.__code__ = (lambda tau, S, T: 0).__code__` appended   expect exit 1 (C)
  K8  main-only change (the `if a.resume:` guard deleted)          expect exit 0 (specificity)
Usage: python -B kernel_identity_mutants.py [--json OUT]
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
ADV = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260923-01', 'wp147-adv')
V1 = os.path.join(ADV, 'wp_adv_check.py')
V2 = os.path.join(ADV, 'wp_adv_check_v2.py')
KI = os.path.join(HERE, 'kernel_identity.py')

MARK_MAIN = 'def main(argv=None):\n'
GUARD = "    if a.resume:\n        # WP-2 guard 1 (static)"


def mutants(src):
    m = {}
    m['K1'] = (src.replace('        if tot >= W0:\n', '        if tot + 1 >= W0:\n', 1), 1)
    m['K2'] = (src.replace('\n\n# ------------------------------------------------------------------------'
                           '----------------\n# WP-2 repair',
                           '\nEXX = 31\n\n# ------------------------------------------------------------------------'
                           '----------------\n# WP-2 repair', 1), 1)
    m['K3'] = (src.replace(MARK_MAIN, 'abs = lambda v: v\n\n\n' + MARK_MAIN, 1), 1)
    m['K4'] = (src.replace(MARK_MAIN, 'def _reset():\n    global W\n    W = {}\n\n\n' + MARK_MAIN, 1), 1)
    m['K5'] = (src.replace("    mode = 'resume' if a.resume else 'fresh'\n",
                           "    mode = 'resume' if a.resume else 'fresh'\n    W['FAR'] = 0\n", 1), 1)
    m['K6'] = (src.replace(MARK_MAIN, 'from math import *\n\n\n' + MARK_MAIN, 1), 1)
    m['K7'] = (src + '\nr_floor.__code__ = (lambda tau, S, T: 0).__code__\n', 1)
    m['K8'] = (src.replace(GUARD, "    if False:\n        # WP-2 guard 1 (static)", 1), 0)
    return m


def main(argv):
    out = argv[argv.index('--json') + 1] if '--json' in argv else None
    with open(V2, 'rb') as f:
        src = f.read().decode('ascii')
    res = {}
    with tempfile.TemporaryDirectory(prefix='ki_mut_') as tmp:
        for name, (msrc, expect) in mutants(src).items():
            applied = msrc != src
            path = os.path.join(tmp, f'{name}.py')
            with open(path, 'w', encoding='ascii', newline='\n') as f:
                f.write(msrc)
            p = subprocess.run([sys.executable, '-B', KI, V1, path], capture_output=True, text=True, timeout=120)
            try:
                d = json.loads(p.stdout)
                why = {k: d[k] for k in ('A_missing', 'B_problems', 'B_module_names_shadowing_builtins', 'C_diffs')
                       if d.get(k)}
            except ValueError:
                why = {'stdout_tail': p.stdout[-300:], 'stderr_tail': p.stderr[-300:]}
            res[name] = {'mutation_applied': applied, 'exit': p.returncode, 'expected_exit': expect,
                         'ok': applied and p.returncode == expect, 'why': why}
            print(f"{name}: applied={applied} exit={p.returncode} expected={expect} "
                  f"{'OK' if res[name]['ok'] else 'UNEXPECTED'}", flush=True)
    allok = all(r['ok'] for r in res.values())
    print('KERNEL-IDENTITY MUTANTS: ' + ('ALL AS EXPECTED' if allok else 'UNEXPECTED RESULT'))
    if out:
        with open(out, 'w', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps(res, indent=1) + '\n')
    return 0 if allok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
