"""Mutation tests for the v2 checkers of TEAM-B-R02-H16-R3 (Team A note N1).

The v1 checkers (producer commit 370fcae) decide PASS/FAIL with `assert`, so under `python -O`
they could print PASS on a failure.  The v2 checkers replace every assert by an explicit check
that raises.  This script verifies, with exact replays:

  0. static: the v2 checkers contain no `assert` statement (AST scan);
  1. every unmutated v2 checker, run under `python -O`, exits 0 and prints its PASS (v2) line;
  2. every v2 checker, run under `python -O` on a copy with a deliberately broken constant,
     exits nonzero, prints its FAIL (v2) line and never prints PASS; the same mutation of the
     v1 checker, run WITHOUT -O, also fails (so the mutation is a genuine failure of the
     unchanged logic; v1 is never run under -O, as the project rules forbid);
  3. method control of the Remark in H16_v2.tex (w0 = 1, tilt 0): r3_certificate_v2.py with
     L = 4707/1000 (< 4 + 1/sqrt2) passes, and with L = 4 + 985/1393 (the cross exists) fails
     (mutation M2 below).

Mutated copies are written to a temporary directory (never into the repository); their data
paths are redirected to this directory so that they read the same control files.

Mutations (text replaced exactly once in the copy):
  M1 r3_certificate_v2.py   w0 = 5479/5000 -> 10959/10000 (beyond the method limit: T_k empty)
  M2 r3_certificate_v2.py   V -> 4 + 985/1393 and w0 -> 1 (cross side: the covering must fail)
  M3 r2_certificate_v2.py   w1 = 1029/1000 -> 103/100 (middle junction not covered)
  M4 controls/random_control_v2.py   loose quadruples drawn with A = l = 103/100 instead of 1
     ("loose sets enlarged by 3/100", the sensitivity test quoted in H16.tex / H16_v2.tex)
  M5 h16_exact_v2.py selftest   cross gap g = 985/1393 -> 7/10 (< 1/sqrt2: no free disk)

usage (repository root):
  python teams/team-b/runs/20260923-01/h16/tests/test_v2_raises.py
Expected last line: V2 MUTATION TESTS PASS
"""
import ast
import os
import subprocess
import sys
import tempfile

TESTS = os.path.dirname(os.path.abspath(__file__))
H = os.path.dirname(TESTS)
CONTROLS = os.path.join(H, 'controls')

# (label, v2 file, v1 file, args, PASS line, FAIL prefix)
CHECKERS = [
    ('r3', 'r3_certificate_v2.py', 'r3_certificate.py', [], 'R3 CERTIFICATE PASS (v2)', 'R3 CERTIFICATE FAIL (v2):'),
    ('r2', 'r2_certificate_v2.py', 'r2_certificate.py', [], 'R2 CERTIFICATE PASS (v2)', 'R2 CERTIFICATE FAIL (v2):'),
    ('rc', 'controls/random_control_v2.py', 'controls/random_control.py', [],
     'RANDOM CONTROL PASS (v2)', 'RANDOM CONTROL FAIL (v2):'),
    ('hx', 'h16_exact_v2.py', 'h16_exact.py', ['selftest'], 'H16 EXACT SELFTEST PASS (v2)', 'H16 EXACT FAIL (v2):'),
]

HERE_R3 = ("    here = os.path.dirname(os.path.abspath(__file__))\n    for name",
           "    here = %r\n    for name" % H)
HERE_HX = ("    here = os.path.dirname(os.path.abspath(__file__))\n    e1v",
           "    here = %r\n    e1v" % H)
HERE_RC = ("HERE = os.path.dirname(os.path.abspath(__file__))\n",
           "HERE = %r\n" % CONTROLS)
W0_R3 = ("    w0 = F(5479, 5000)\n    ok, info = certify(w0)", None)

MUTATIONS = [
    ('M1', 'r3', 'w0 -> 10959/10000 (T_k empty)',
     [(W0_R3[0], "    w0 = F(10959, 10000)\n    ok, info = certify(w0)"), HERE_R3]),
    ('M2', 'r3', 'V -> 4 + 985/1393, w0 -> 1 (cross side; covering must fail)',
     [("\nV = F(11689, 2500)\n", "\nV = 4 + F(985, 1393)\n"),
      (W0_R3[0], "    w0 = F(1)\n    ok, info = certify(w0)"), HERE_R3]),
    ('M3', 'r2', 'w1 -> 103/100 (middle junction)',
     [("    w1 = F(1029, 1000)\n", "    w1 = F(103, 100)\n")]),
    ('M4', 'rc', 'loose sets enlarged by 3/100',
     [("Y = tight_quad(rng, F(1), F(1), V)", "Y = tight_quad(rng, F(103, 100), F(103, 100), V)"), HERE_RC]),
    ('M5', 'hx', 'selftest cross gap g -> 7/10 (< 1/sqrt2)',
     [("    g = F(985, 1393)\n    if not (2 * g * g > 1):", "    g = F(7, 10)\n    if not (2 * g * g > 1):"),
      HERE_HX]),
]
# the v1 files contain the assert form of the M5 anchor line
V1_ANCHOR = {"    g = F(985, 1393)\n    if not (2 * g * g > 1):": "    g = F(985, 1393)\n    assert 2 * g * g > 1"}

POSITIVE = [
    ('P1', 'r3', 'w0 -> 1, V -> 4707/1000 (tilt-0 method control, L < 4 + 1/sqrt2)',
     [("\nV = F(11689, 2500)\n", "\nV = F(4707, 1000)\n"),
      (W0_R3[0], "    w0 = F(1)\n    ok, info = certify(w0)"), HERE_R3]),
]


class TestFailure(Exception):
    pass


def check(cond, msg):
    if not cond:
        raise TestFailure(msg)


def hpath(rel):
    return os.path.join(H, *rel.split('/'))


def run(path, args, optimize):
    cmd = [sys.executable, '-B'] + (['-O'] if optimize else []) + [path] + list(args)
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
    out = r.stdout.strip().splitlines()
    return r.returncode, (out[-1] if out else ''), r.stdout, r.stderr


def mutate(src_rel, reps, tmpdir, name, v1=False):
    with open(hpath(src_rel), encoding='utf-8') as fh:
        text = fh.read()
    for old, new in reps:
        if v1 and old in V1_ANCHOR:
            old = V1_ANCHOR[old]
            new = new.replace('    if not (2 * g * g > 1):', '    assert 2 * g * g > 1')
        check(text.count(old) == 1, 'mutation anchor not found exactly once in %s: %r' % (src_rel, old))
        text = text.replace(old, new)
    path = os.path.join(tmpdir, name)
    with open(path, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(text)
    return path


def main():
    info = {c[0]: c for c in CHECKERS}
    # 0. static scan
    for label, v2, v1, _, _, _ in CHECKERS:
        with open(hpath(v2), encoding='utf-8') as fh:
            n2 = sum(isinstance(n, ast.Assert) for n in ast.walk(ast.parse(fh.read())))
        with open(hpath(v1), encoding='utf-8') as fh:
            n1 = sum(isinstance(n, ast.Assert) for n in ast.walk(ast.parse(fh.read())))
        check(n2 == 0, '%s still contains %d assert statements' % (v2, n2))
        print('[ok] static  %-32s assert statements: v1 %2d -> v2 0' % (v2, n1))
    # 1. unmutated v2 under -O
    for label, v2, _, args, pass_line, _ in CHECKERS:
        rc, last, out, err = run(hpath(v2), args, True)
        check(rc == 0 and last == pass_line, 'unmutated %s under -O: rc %d, last line %r\n%s' % (v2, rc, last, err))
        print('[ok] -O      %-32s exit 0, %s' % (v2, last))
    with tempfile.TemporaryDirectory() as tmp:
        # 2. mutations
        for mid, label, desc, reps in MUTATIONS:
            _, v2, v1, args, pass_line, fail_prefix = info[label]
            p2 = mutate(v2, reps, tmp, '%s_%s' % (mid, os.path.basename(v2)))
            rc, last, out, err = run(p2, args, True)
            check(rc != 0, '%s: mutated %s under -O exited 0' % (mid, v2))
            check('PASS' not in out, '%s: mutated %s under -O printed PASS' % (mid, v2))
            check(last.startswith(fail_prefix),
                  '%s: expected %r as last line, got %r\n%s' % (mid, fail_prefix, last, err[-500:]))
            p1 = mutate(v1, reps, tmp, '%s_%s' % (mid, os.path.basename(v1)), v1=True)
            rc1, last1, out1, err1 = run(p1, args, False)
            check(rc1 != 0 and 'AssertionError' in err1, '%s: mutated v1 %s (no -O) did not fail by assert' % (mid, v1))
            print('[ok] %s %-40s v2 -O exit %d: %s | v1 (no -O) exit %d, AssertionError'
                  % (mid, desc, rc, last if len(last) <= 72 else last[:69] + '...', rc1))
        # 3. positive method control
        for pid, label, desc, reps in POSITIVE:
            _, v2, _, args, pass_line, _ = info[label]
            p2 = mutate(v2, reps, tmp, '%s_%s' % (pid, os.path.basename(v2)))
            rc, last, out, err = run(p2, args, True)
            check(rc == 0 and last == pass_line, '%s: expected PASS, rc %d last %r\n%s' % (pid, rc, last, err[-500:]))
            print('[ok] %s %-40s v2 -O exit 0: %s' % (pid, desc, last))
    print('V2 MUTATION TESTS PASS')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except TestFailure as exc:
        print('V2 MUTATION TESTS FAIL: %s' % (exc,))
        sys.exit(1)
