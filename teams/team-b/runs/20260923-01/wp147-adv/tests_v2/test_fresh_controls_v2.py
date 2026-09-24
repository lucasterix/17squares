#!/usr/bin/env python3
"""test_fresh_controls_v2.py -- the fresh-run negative controls of v1, replayed on v2.

Inputs are the PINNED control certificates in ../controls/ (written by v1's
negative_controls.py; not modified here) and the committed 147/32 certificate.  Every
control is run on wp_adv_check_v2.py in FRESH mode with the same options and the same
expectation as for v1 (runs/negative_controls.log, controls/controls_result.json):
  N1-N4  mathematical controls: exit 1 by traversal failure, plus an exact witness (a closed
         unit square contained in [0,L']^2 with Fraction-exact weight < W0) extracted from
         the failing box with v1's witness_from_fail (imported from the pinned
         negative_controls.py; exact Fraction arithmetic, independent of the box test)
  D1-D3e data/malformed controls: rejected before traversal (exit 1 or 2)
  C1     --max-tasks 100 -> exit 3;  C2a-g invalid options -> exit 2;  C3 --fault-task 7 -> exit 1
  C4     empty task list (import harness, make_tasks patched) -> exit 1
  M1-M6  v1's kernel/driver mutants applied to the v2 source: M1,M2,M3,M6 -> not verified;
         M5 (first task dropped) -> exit 3; M4 (double counting) on N1 -> FALSE ACCEPTANCE by
         design (shows that N1 detects a mathematical bug no accounting check sees)
Usage: python tests_v2/test_fresh_controls_v2.py [--procs 4] [--only NAME,...]
Writes tests_v2/results/test_fresh_controls_v2.json (full runs).  Exit 0 iff all as expected.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wp2_common as C              # noqa: E402
sys.path.insert(0, C.TOP)
import negative_controls as NC      # noqa: E402  (pinned v1 harness; only witness_from_fail is used)

CDIR = os.path.join(C.TOP, 'controls')
MATH = ['N1_W0_raised', 'N2_orbit_lowered', 'N3_orbit_moved', 'N4_L_increased_4.625']
DATA = ['D1_single_weight_lowered', 'D2_single_point_moved', 'D3a_n_too_large', 'D3b_trailing_token',
        'D3c_negative_token', 'D3d_noninteger', 'D3e_total_too_big']


def run_json(checker, cert, extra, tmp, name, timeout=3600):
    js = os.path.join(tmp, name + '.json')
    r = C.run(checker, cert, ['--json', js, *extra], timeout=timeout)
    s = None
    if os.path.exists(js):
        with open(js, encoding='utf-8') as f:
            s = json.load(f)
    return r, s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--procs', type=int, default=4)
    ap.add_argument('--only', default=None)
    a = ap.parse_args()
    if not 1 <= a.procs <= 4:
        raise SystemExit('--procs must be in [1, 4]')
    only = set(a.only.split(',')) if a.only else None
    P = ['--procs', str(a.procs)]
    v2 = C.V2
    if C.sha256_file(C.CERT_147) != C.CERT_147_SHA256:
        raise RuntimeError('147/32 certificate hash mismatch')
    K, Lint, W0, pts = NC.chk.parse_cert(open(C.CERT_147, 'rb').read())
    S, T = K + NC.chk.EXX, NC.chk.TM_LOG + NC.chk.EXT
    results = {}

    def want(n):
        return only is None or n in only

    def rec(name, r, s, expected, ok, **extra):
        d = C.brief(r)
        d.update({'expected': expected, 'pass': ok, 'tasks_done': (s or {}).get('tasks_done'), **extra})
        results[name] = d
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: exit {r['exit_code']}  {d['last_line'] or d.get('stderr_last', '')}",
              flush=True)

    with tempfile.TemporaryDirectory(prefix='wp2-fresh-ctl-') as tmp:
        for name in MATH:
            if not want(name):
                continue
            cert = os.path.join(CDIR, name + '.txt')
            r, s = run_json(v2, cert, P + ['--maxdepth', '80'], tmp, name)
            fail = (s or {}).get('failed_tasks', [{}])[0].get('fail') if (s or {}).get('failed_tasks') else None
            wit = NC.witness_from_fail(cert, fail, S, T) if fail else None
            ok = (r['exit_code'] == 1 and not C.unconditional_verified(r) and not C.conditional(r)
                  and bool(wit) and wit.get('contained') is True and wit['weight'] < wit['W0'])
            rec(name, r, s, 'exit 1 by traversal failure + exact contained witness square of weight < W0', ok,
                cert_sha256=C.sha256_file(cert), witness=wit)
        for name in DATA:
            if not want(name):
                continue
            cert = os.path.join(CDIR, name + '.txt')
            r, s = run_json(v2, cert, ['--procs', '2'], tmp, name)
            ok = (r['exit_code'] in (1, 2) and not C.unconditional_verified(r)
                  and (s is None or s.get('tasks_done') in (None, 0)))
            rec(name, r, s, 'rejected before traversal (exit 1 or 2)', ok, cert_sha256=C.sha256_file(cert))
        opt = {'C1_max_tasks_100': (P + ['--max-tasks', '100'], 3),
               'C2a_grid_0': (['--grid', '0'], 2), 'C2b_grid_-1': (['--grid', '-1'], 2),
               'C2c_tgrid_0': (['--tgrid', '0'], 2), 'C2d_procs_0': (['--procs', '0'], 2),
               'C2e_procs_9': (['--procs', '9'], 2), 'C2f_maxdepth_0': (['--maxdepth', '0'], 2),
               'C2g_grid_float': (['--grid', '1.5'], 2),
               'C3_fault_task_7': (P + ['--fault-task', '7'], 1)}
        for name, (extra, code) in opt.items():
            if not want(name):
                continue
            r, s = run_json(v2, C.CERT_147, extra, tmp, name)
            ok = r['exit_code'] == code and not C.unconditional_verified(r) and not C.conditional(r)
            rec(name, r, s, f'exit {code}', ok)
        if want('C4_empty_task_list'):
            code = ("import sys; sys.dont_write_bytecode = True; sys.path.insert(0, %r)\n"
                    "import wp_adv_check_v2 as c\n"
                    "orig = c.make_tasks\n"
                    "def empty(*a, **k):\n    t, H, TMS, ok = orig(*a, **k)\n    return [], H, TMS, ok\n"
                    "c.make_tasks = empty\n"
                    "sys.exit(c.main([%r, '--procs', '1']))\n") % (C.TOP, C.CERT_147)
            p = subprocess.run([sys.executable, '-B', '-c', code], capture_output=True, text=True, timeout=600)
            r = {'exit_code': p.returncode, 'stdout': p.stdout, 'stderr': p.stderr, 'elapsed_s': None}
            rec('C4_empty_task_list', r, None, 'exit 1 (empty or invalid grid)',
                p.returncode == 1 and not C.unconditional_verified(r))
        # v1 mutants (NC.MUTANTS: kernel and driver strings) applied to the v2 source
        n1 = os.path.join(CDIR, 'N1_W0_raised.txt')
        with open(C.V2, 'rb') as f:
            src = f.read().decode('ascii')
        for name, (old, new) in NC.MUTANTS.items():
            if not want(name):
                continue
            if src.count(old) != 1:
                raise RuntimeError(f'{name}: pattern count {src.count(old)} in v2')
            mpath = os.path.join(tmp, name + '.py')
            with open(mpath, 'w', encoding='ascii', newline='\n') as f:
                f.write(src.replace(old, new))
            if name == 'M4_double_count':
                r, s = run_json(mpath, n1, P, tmp, name)
                ok = r['exit_code'] == 0 and C.unconditional_verified(r)
                rec(name, r, s, 'FALSE ACCEPTANCE of N1 by the double-counting mutant (by design)', ok)
            else:
                r, s = run_json(mpath, C.CERT_147, P, tmp, name)
                ok = r['exit_code'] in (1, 3) and not C.unconditional_verified(r)
                rec(name, r, s, 'NOT VERIFIED (exit 1 or 3)', ok)
    npass = sum(1 for d in results.values() if d['pass'])
    out = {'checker': 'wp_adv_check_v2.py', 'checker_sha256': C.sha256_file(C.V2), 'procs': a.procs,
           'controls': len(results), 'as_expected': npass, 'all_as_expected': npass == len(results),
           'results': results}
    if only is None:
        C.dump_json(os.path.join(C.HERE, 'results', 'test_fresh_controls_v2.json'), out)
    print(f'FRESH NEGATIVE CONTROLS ON v2: {npass}/{len(results)} as expected')
    return 0 if npass == len(results) else 1


if __name__ == '__main__':
    sys.exit(main())
