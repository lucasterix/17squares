"""Repaired admission tests for verify_rational_packing.py (repair of finding A10).

Usage: /opt/homebrew/bin/python3 test_verifier_repaired.py [TARGET_DIR] [--tmpdir DIR]
TARGET_DIR must contain verify_rational_packing.py, reference_U.json and
control_packing_at_V.json (default: this file's directory). rotated_contacts.py must
sit next to this file.

Exit 0: every check passed. Exit 1: at least one check failed (all failures listed).
Exit 2: the harness itself could not run (missing files, or an independent
certificate of an expected outcome failed).

Design (see REPORT.txt):
- No `assert` statement anywhere; every check goes through check(), so the checks are
  the same compiled code with or without -O (proved statically by static_O_analysis.py;
  S5 re-checks it at run time). Never run anything here with -O.
- Every expected geometric outcome of the new rotated-contact cases is certified
  independently in exact arithmetic by rotated_contacts.py (separating axis with gap
  >= 0, exact common boundary point, exact common interior point, exact outside vertex)
  before the target is consulted. The target's own output is never the reference.
Sections: S0 original checks made explicit; S1 input guards (A7: I30, I31, I33, I34,
I35); S2 exit code on deep nesting (A8: I32 at several depths); S3 reference pinning
(A9); S4 rotated exact contacts (160 certified fixtures); S5 no-assert self-check;
S6 (extra, not required by the objection) Sturm comparator branches and invalid
reference files.
"""
import ast
import copy
from fractions import Fraction as F
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rotated_contacts as rc  # noqa: E402  (independent certificates; no producer code)

PINNED_REFERENCE_SHA256 = '5442c89227944035f707f2ef763840ab898d64401289fade4b9397d4d817fa47'
RESULTS = []          # (section, label, ok, detail)


def check(section, label, ok, detail=''):
    RESULTS.append((section, label, bool(ok), detail))
    return bool(ok)


def load_target(target):
    spec = importlib.util.spec_from_file_location('target_verifier_under_test',
                                                  str(target/'verify_rational_packing.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def safe_verify(v, data):
    try:
        return v.verify(data), None
    except Exception as exc:          # recorded as a failed check, never swallowed silently
        return None, repr(exc)[:200]


def grid():
    return {'L': '5', 'squares': [{'x': str(F(2*(i % 5)+1, 2)), 'y': str(F(2*(i//5)+1, 2)),
                                   'cos': '1', 'sin': '0'} for i in range(17)]}


def cli(target, path, *flags, timeout=120):
    cmd = [sys.executable, str(target/'verify_rational_packing.py'), str(path)] + list(flags)
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None, b''
    return r.returncode, r.stdout


def parsed_geometry(stdout):
    try:
        return json.loads(stdout).get('geometry')
    except Exception:
        return None


# ---------------------------------------------------------------- S0 original checks
def section0(v, target, tmp):
    S = 'S0'
    control = json.loads((target/'control_packing_at_V.json').read_text())
    # Independent certificate that the control (Team B's exact E1 at V) is admissible:
    # every vertex in [0,V]^2 and every pair separated by a gap >= 0 on some axis.
    csq = [tuple(F(q[k]) for k in ('x', 'y', 'cos', 'sin')) for q in control['squares']]
    cert = rc.certify(csq, F(control['L']))
    check(S, 'control at V admissible by independent certificate (E1 never excluded)',
          len(csq) == 17 and not cert['wall_bad'] and not cert['sep_fail'])
    for name, cand in (('grid', grid()), ('control', control)):
        r, err = safe_verify(v, cand)
        check(S, name + ' PASS with 136 pairs', r is not None and r.get('geometry') == 'PASS'
              and r.get('pairs_checked') == 136, err or '')
        check(S, name + " compares 'greater' and is not an improvement", r is not None
              and r.get('comparison_to_reference_U') == 'greater'
              and r.get('strict_improvement_over_reference') is False, err or '')
    r, err = safe_verify(v, grid())
    check(S, "grid minimum wall margin '0'", r is not None and r.get('minimum_wall_margin') == '0')
    transformed = copy.deepcopy(control)
    for q in transformed['squares']:
        q['cos'], q['sin'] = str(-F(q['sin'])), q['cos']
    r, err = safe_verify(v, transformed)
    check(S, 'control with quarter-turn relabelling PASS', r is not None and r.get('geometry') == 'PASS', err or '')
    reflected = copy.deepcopy(control)
    for q in reflected['squares']:
        q['x'] = str(F(control['L'])-F(q['x']))
        q['cos'] = str(-F(q['cos']))
    r, err = safe_verify(v, reflected)
    check(S, 'control reflected in x=L/2 PASS', r is not None and r.get('geometry') == 'PASS', err or '')
    bad = grid(); bad['squares'][1]['x'] = str(F(3, 2)-F(1, 10**30))
    r, err = safe_verify(v, bad)
    check(S, 'grid 1e-30 overlap detected as pair (0,1)', r is not None and r.get('reason') == 'interior overlap'
          and r.get('pair') == [0, 1], err or '')
    bad = grid(); bad['squares'][0]['x'] = str(F(1, 2)-F(1, 10**30))
    r, err = safe_verify(v, bad)
    check(S, 'grid 1e-30 wall push detected', r is not None and r.get('reason') == 'wall violation', err or '')
    bad = grid(); bad['squares'][1] = bad['squares'][0]
    r, err = safe_verify(v, bad)
    check(S, 'duplicated square FAIL', r is not None and r.get('geometry') == 'FAIL', err or '')
    mutations = [('L=0', lambda d: d.update(L='0')),
                 ('16 squares', lambda d: d.update(squares=d['squares'][:16])),
                 ('cos 999/1000', lambda d: d['squares'][0].update(cos='999/1000')),
                 ('float L', lambda d: d.update(L=5.0)),
                 ('bool L', lambda d: d.update(L=True)),
                 ('zero denominator', lambda d: d.update(L='5/0'))]
    for name, mutate in mutations:
        bad = grid(); mutate(bad)
        try:
            v.verify(bad)
            rejected = False
        except (ValueError, TypeError):
            rejected = True
        except Exception:
            rejected = False
        check(S, 'malformed rejected: ' + name, rejected)
    try:
        seq = v.sturm([6, -7, 0, 1])          # roots -3, 1, 2
        ok = (v.variations(seq, F(-4))-v.variations(seq, F(3)) == 3 and
              v.variations(seq, F(-2))-v.variations(seq, F(0)) == 0 and
              v.variations(seq, F(0))-v.variations(seq, F(3, 2)) == 1)
    except Exception:
        ok = False
    check(S, 'Sturm counts on (x+3)(x-1)(x-2)', ok)
    try:
        ok = (v.compare_reference(F('4.67553009360455')) == 'less' and
              v.compare_reference(F('4.67553009360456')) == 'greater')
    except Exception:
        ok = False
    check(S, 'reference comparison of the two decimal brackets', ok)
    p = tmp/'grid.json'; p.write_text(json.dumps(grid()))
    check(S, 'CLI grid exit 0', cli(target, p)[0] == 0)
    check(S, 'CLI grid --require-improvement exit 1', cli(target, p, '--require-improvement')[0] == 1)
    pc = tmp/'control.json'; pc.write_bytes((target/'control_packing_at_V.json').read_bytes())
    check(S, 'CLI control at V exit 0', cli(target, pc)[0] == 0)
    check(S, 'CLI control at V --require-improvement exit 1', cli(target, pc, '--require-improvement')[0] == 1)
    p.write_text('{')
    check(S, 'CLI malformed JSON exit 2', cli(target, p)[0] == 2)


# ---------------------------------------------------------------- S1 input guards (A7)
def section1(target, tmp):
    S = 'S1'
    g = json.dumps(grid())
    cases = {
        # I30: duplicated top-level key; first-wins and last-wins readers see L=4 and L=5.
        'I30 duplicate L key': g.replace('"L": "5"', '"L": "4", "L": "5"', 1),
        # I31: duplicated square key x (two different centres for square 0).
        'I31 duplicate square key': g.replace('"x": "1/2"', '"x": "9/2", "x": "1/2"', 1),
        # I33: unknown per-square key contradicting cos/sin.
        'I33 extra theta key': g.replace('"sin": "0"', '"sin": "0", "theta": "0.5"', 1),
        # I34: Arabic-Indic digit one (U+0661) in a numerator.
        'I34 non-ASCII digit': g.replace('"x": "1/2"', '"x": "\\u0661/2"', 1),
        # I35: leading zero, non-canonical integer.
        'I35 leading zero': g.replace('"x": "1/2"', '"x": "01/2"', 1),
    }
    for name, text in cases.items():
        if text == g:
            check(S, name + ' (harness: substitution failed)', False)
            continue
        p = tmp/(name.split()[0] + '.json'); p.write_text(text)
        rc_, out = cli(target, p)
        check(S, name + ': exit 2 (invalid input)', rc_ == 2, 'exit %s' % rc_)


# ---------------------------------------------------------------- S2 exit codes (A8)
def section2(target, tmp):
    S = 'S2'
    for depth in (1000, 100000, 200000, 1000000):
        p = tmp/('deep_%d.json' % depth); p.write_text('[' * depth)
        rc_, out = cli(target, p)
        check(S, 'I32 nesting depth %d: exit 2 with JSON report' % depth,
              rc_ == 2 and parsed_geometry(out) in ('INPUT_REJECTED', 'INTERNAL_ERROR'),
              'exit %s' % rc_)
    p = tmp/'deep_obj.json'; p.write_text('{"a":' * 200000)
    rc_, out = cli(target, p)
    check(S, 'object nesting depth 200000: exit 2', rc_ == 2, 'exit %s' % rc_)


# ---------------------------------------------------------------- S3 reference pinning (A9)
def section3(target, tmp):
    S = 'S3'
    swap = tmp/'swapped_reference'
    swap.mkdir()
    shutil.copyfile(target/'verify_rational_packing.py', swap/'verify_rational_packing.py')
    # x^2 - 26 on (5, 26/5): unique root sqrt(26) ~ 5.099 > 5, so the 5x5 grid at L=5
    # would be announced as a strict improvement if the swapped file were trusted.
    (swap/'reference_U.json').write_text(json.dumps(
        {'coefficients_descending': [1, 0, -26], 'isolating_interval': ['5', '26/5']}))
    p = tmp/'grid_for_swap.json'; p.write_text(json.dumps(grid()))
    rc_, out = cli(swap, p, '--require-improvement')
    check(S, 'swapped reference_U.json next to a copied program: no exit 0',
          rc_ in (1, 2), 'exit %s' % rc_)
    check(S, 'swapped reference: no strict improvement announced',
          b'"strict_improvement_over_reference": true' not in out)
    rc_, out = cli(target, p)
    try:
        reported = json.loads(out).get('reference_sha256')
    except Exception:
        reported = None
    genuine = hashlib.sha256((target/'reference_U.json').read_bytes()).hexdigest()
    check(S, 'output reports the pinned reference sha256',
          reported == PINNED_REFERENCE_SHA256 == genuine, 'reported %s' % reported)


# ---------------------------------------------------------------- S4 rotated exact contacts
def section4(v, target, tmp):
    S = 'S4'
    fixtures = rc.all_fixtures()
    log = []
    for name, sq, exp in fixtures:            # independent certificates first
        if not rc.check_fixture(name, sq, exp, log):
            print('HARNESS ERROR: certificate failed for', name, log[-1:])
            sys.exit(2)
    if not rc.check_contacts(log):
        print('HARNESS ERROR: contact certificate failed', log[-1:])
        sys.exit(2)
    for name, sq, exp in fixtures:
        data = rc.to_json(sq, rc.L, name)
        r, err = safe_verify(v, data)
        if exp == ('PASS',):
            ok = (r is not None and r.get('geometry') == 'PASS' and r.get('pairs_checked') == 136
                  and r.get('minimum_wall_margin') == '0'
                  and r.get('comparison_to_reference_U') == 'greater'
                  and r.get('strict_improvement_over_reference') is False)
        elif exp[0] == 'wall violation':
            ok = (r is not None and r.get('geometry') == 'FAIL' and r.get('reason') == 'wall violation'
                  and r.get('square') == exp[1])
        else:
            ok = (r is not None and r.get('geometry') == 'FAIL' and r.get('reason') == 'interior overlap'
                  and r.get('pair') == exp[1])
        got = err if r is None else '%s %s %s' % (r.get('geometry'), r.get('reason', ''),
                                                  r.get('pair', r.get('square', '')))
        check(S, '%s expected %s' % (name, exp), ok, 'got ' + got)
    # Two CLI round trips on rotated contacts.
    by_name = {n: (sq, e) for n, sq, e in fixtures}
    for name, want in (('base_id', 0), ('X_14_15_id', 1), ('W_11_left_rot90', 1)):
        p = tmp/(name + '.json'); p.write_text(json.dumps(rc.to_json(by_name[name][0], rc.L, name)))
        check(S, 'CLI %s exit %d' % (name, want), cli(target, p)[0] == want)


# ---------------------------------------------------------------- S6 comparator branches (extra)
def section6(v, target, tmp):
    """Not required by the objection: branches behind the PASS line's 'reference isolation'."""
    S = 'S6'
    saved = getattr(v, 'reference', None)

    def toy(coeffs_ascending, lo, hi):
        p = [F(c) for c in coeffs_ascending]
        seq = v.sturm(p)
        return lambda: (p, seq, F(lo), F(hi))
    try:
        # x^2-2 on (1,2); for x>0, x<sqrt2 iff x^2<2 (exact).
        v.reference = toy([-2, 0, 1], 1, 2)
        ok = (v.compare_reference(F(1)) == 'less' and v.compare_reference(F(2)) == 'greater' and
              v.compare_reference(F(7, 5)) == 'less' and v.compare_reference(F(140, 99)) == 'less' and
              v.compare_reference(F(99, 70)) == 'greater')
        check(S, 'toy sqrt2: below, inside and above the bracket', ok)
        # 2x-3 on (1,2): rational root 3/2 gives 'equal', never an improvement.
        v.reference = toy([-3, 2], 1, 2)
        check(S, "toy rational root: 'equal' at 3/2", v.compare_reference(F(3, 2)) == 'equal')
        # x^3-3x on (1/2,2): root sqrt3; p'(1)=0, so a zero sign is deleted at L=1.
        v.reference = toy([0, -3, 0, 1], F(1, 2), 2)
        ok = (v.compare_reference(F(1)) == 'less' and v.compare_reference(F(17, 10)) == 'less' and
              v.compare_reference(F(7, 4)) == 'greater')
        check(S, 'toy x^3-3x: zero Sturm sign at L=1 handled', ok)
    except Exception as exc:
        check(S, 'toy reference comparisons ran', False, repr(exc)[:200])
    finally:
        v.reference = saved
    bad_refs = {'two roots in bracket': ([1, 0, -2], ['-2', '2']),
                'root at an endpoint': ([1, 0, -4], ['2', '3']),
                'empty bracket': ([1, 0, -2], ['2', '1'])}
    p = tmp/'grid_for_badref.json'; p.write_text(json.dumps(grid()))
    for k, (name, (coeffs, iv)) in enumerate(bad_refs.items()):
        d = tmp/('badref_%d' % k)
        d.mkdir()
        shutil.copyfile(target/'verify_rational_packing.py', d/'verify_rational_packing.py')
        (d/'reference_U.json').write_text(json.dumps({'coefficients_descending': coeffs,
                                                      'isolating_interval': iv}))
        rc_, out = cli(d, p)
        check(S, 'invalid reference (%s): exit 2' % name, rc_ == 2, 'exit %s' % rc_)


# ---------------------------------------------------------------- S5 no-assert self-check
def section5():
    S = 'S5'
    for f in (Path(__file__).resolve(), HERE/'rotated_contacts.py'):
        tree = ast.parse(f.read_text())
        n_assert = sum(isinstance(n, ast.Assert) for n in ast.walk(tree))
        n_debug = sum(isinstance(n, ast.Name) and n.id == '__debug__' for n in ast.walk(tree))
        check(S, '%s has no assert and no __debug__' % f.name, n_assert == 0 and n_debug == 0)


def main(argv):
    args = list(argv[1:])
    tmproot = None
    if '--tmpdir' in args:
        k = args.index('--tmpdir')
        if k + 1 >= len(args):
            print('HARNESS ERROR: --tmpdir needs a directory')
            return 2
        tmproot = Path(args[k+1]).resolve()
        tmproot.mkdir(parents=True, exist_ok=True)
        del args[k:k+2]
    target = Path(args[0]).resolve() if args else HERE
    for f in ('verify_rational_packing.py', 'reference_U.json', 'control_packing_at_V.json'):
        if not (target/f).is_file():
            print('HARNESS ERROR: missing', target/f)
            return 2
    v = load_target(target)
    with tempfile.TemporaryDirectory(prefix='admission-test-',
                                     dir=str(tmproot) if tmproot else None) as t:
        tmp = Path(t)
        section0(v, target, tmp)
        section1(target, tmp)
        section2(target, tmp)
        section3(target, tmp)
        section4(v, target, tmp)
        section6(v, target, tmp)
    section5()
    failed = [r for r in RESULTS if not r[2]]
    by_sec = {}
    for s, _, ok, _ in RESULTS:
        a, b = by_sec.get(s, (0, 0))
        by_sec[s] = (a + ok, b + 1)
    print('target:', target)
    print('target sha256:', hashlib.sha256((target/'verify_rational_packing.py').read_bytes()).hexdigest())
    print('sections:', ', '.join('%s %d/%d' % (s, a, b) for s, (a, b) in sorted(by_sec.items())))
    for s, label, ok, detail in failed[:40]:
        print('  FAILED %s: %s %s' % (s, label, detail))
    if len(failed) > 40:
        print('  ... and %d more failures' % (len(failed) - 40))
    if failed:
        print('FAIL: %d of %d checks failed.' % (len(failed), len(RESULTS)))
        return 1
    print('PASS: %d explicit checks (original controls, A7 guards, A8 exit codes, '
          'A9 pinning, 160 certified rotated exact-contact fixtures, comparator branches).'
          % len(RESULTS))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
