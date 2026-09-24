"""Admission tests for Team A release v1.1 (repair A10 of the master test_verifier.py at 00050cf).

Release v1.1 (run 20260924-04) keeps this file name (test_verifier_v1.py) so that every command,
the mutation driver and the master integration text stay valid; the verifier under test is the
unchanged verify_rational_packing_v1.py. v1.1 changes in this file only: S1 gains the 4001-digit
numerator over a 1-digit denominator and the 4001-digit string integer (exit 2), with their
4000-digit controls (grammar pass, exit 0) [check item 6, mutant X-num-len-off-by-one]; S7 gains
the argv checks of the repaired admit_indep_R2.py and its new sha256 pin [objection O-R2-help].

Usage: python3 test_verifier_v1.py [--target FILE] [--tmpdir DIR] [--summary-json FILE]
                                   [--repo-root DIR]
  --target      verifier under test (default: verify_rational_packing_v1.py beside this file);
                it is always COPIED into fresh temporary directories, so the release
                directory is never modified and the sibling-reference situation is controlled.
  --repo-root   optional: repository root; adds S9 (archive pin of the U polynomial).
Exit 0: every check passed and every section ran its pinned number of checks.
Exit 1: at least one check failed (all failures are listed).
Exit 2: the harness could not run (a release input file is missing or has a wrong sha256,
        or an independent certificate of an expected outcome failed).

Design:
- No `assert` statement and no `__debug__` anywhere: every check goes through check(),
  so the compiled code is identical with and without -O (S5 proves this for every
  release program by comparing the code objects compiled at optimize=0 and optimize=1).
  A section that stops early is detected, because every section's number of checks is
  pinned (SECTION_COUNTS); a missing check is a failure, not a silent pass.
- Expected geometric outcomes are certified in exact arithmetic by rotated_contacts.py
  (Team A, admission-audit-f3; no producer code) BEFORE the target is consulted.
Sections: S0 original checks made explicit; S1 strict input grammar (A7); S2 exit codes
(A8); S3 pinned U (A9); S4 rotated exact contacts (160 fixtures); S5 -O invariance
(A10); S6 comparator branches; S7 cross-checker; S8 E1 controls near U; S9 archive pin.
"""
import ast
import copy
from fractions import Fraction as F
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rotated_contacts as rc  # noqa: E402  (independent exact certificates)
import crosscheck_v1 as xc     # noqa: E402  (the release cross-checker; S7)

PROGRAM = 'verify_rational_packing_v1.py'
INPUT_SHA256 = {
    'reference_U.json': '5442c89227944035f707f2ef763840ab898d64401289fade4b9397d4d817fa47',
    'control_packing_at_V.json': '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70',
    'control_E1_rational_L_4.6755301.json': '403eec247f7a694b53bb9ad14383b01e7b26bb44edaeb0fe76171bfbf244745a',
    'rotated_contacts.py': 'cfb4f83c16599f34520ffb21b37b6cab99559bdf719461b0ff856268a0ce5a1a',
    # v1.1: re-pinned after the O-R2-help repair (add_help=False, allow_abbrev=False; one line);
    # the v1 file was 6549fc62fe51cdc2ac2f1db82a45b90248b61260867ac4032f398611796687ae.
    'admit_indep_R2.py': '43f9fa9c1c2654c016c9674c3224a3c41efa28296f3488d731f5446b8ebd589e',
}
U_DIGEST = 'f719157810f2b09aaa462dc6b5cebe623538eaaa27a96e00d59f95dc2c7a5eae'
ARCHIVE_SHA256 = 'e09308b67947d2812b99c4ea5e6103510505c605efff56b27fda5aba3d688e6a'
V = F(11689, 2500)
SECTION_COUNTS = {'S0': 27, 'S1': 51, 'S2': 22, 'S3': 15, 'S4': 163, 'S5': 13, 'S6': 5,
                  'S7': 26, 'S8': 9}      # v1: S1 47, S7 17
S9_COUNT = 3
RESULTS = []          # (section, label, ok, detail)


def check(section, label, ok, detail=''):
    RESULTS.append((section, label, bool(ok), str(detail)[:300]))
    return bool(ok)


class HarnessError(Exception):
    pass


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def with_digit_limit(n, fn, *args):
    saved = sys.get_int_max_str_digits()
    sys.set_int_max_str_digits(n)
    try:
        return fn(*args)
    finally:
        sys.set_int_max_str_digits(saved)


def grid():
    return {'L': '5', 'squares': [{'x': str(F(2*(i % 5)+1, 2)), 'y': str(F(2*(i//5)+1, 2)),
                                   'cos': '1', 'sin': '0'} for i in range(17)]}


def to_candidate(L, sq, note=None):
    d = {'L': str(L), 'squares': [{'x': str(x), 'y': str(y), 'cos': str(c), 'sin': str(s)}
                                  for x, y, c, s in sq]}
    if note is not None:
        d = {'note': note, **d}
    return d


def squares_of(cand):
    return [tuple(F(q[k]) for k in ('x', 'y', 'cos', 'sin')) for q in cand['squares']]


class Target:
    """The program under test, staged into temporary directories."""

    def __init__(self, source, tmp):
        self.source = source
        self.tmp = tmp
        self.n = 0
        self.main = self.stage('main', sibling=(HERE/'reference_U.json').read_bytes())
        self.bare = self.stage('bare')
        spec = importlib.util.spec_from_file_location('verifier_under_test', str(self.main))
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)

    def stage(self, name, sibling=None, text=None):
        self.n += 1
        d = self.tmp/('%02d_%s' % (self.n, name))
        d.mkdir()
        (d/PROGRAM).write_bytes(self.source if text is None else text.encode('utf-8'))
        if sibling is not None:
            (d/'reference_U.json').write_bytes(sibling)
        return d/PROGRAM

    def cli(self, args, prog=None, isolated=True, env=None, cwd=None, timeout=600):
        cmd = [sys.executable] + (['-I'] if isolated else []) + ['-B', str(prog or self.main)]
        cmd += [str(a) for a in args]
        try:
            r = subprocess.run(cmd, capture_output=True, timeout=timeout, env=env, cwd=cwd)
        except subprocess.TimeoutExpired:
            return None, None, b''
        try:
            out = json.loads(r.stdout)
        except Exception:
            out = None
        return r.returncode, (out if isinstance(out, dict) else None), r.stdout


def write(tmp, name, content):
    p = tmp/name
    if isinstance(content, (bytes, bytearray)):
        p.write_bytes(content)
    elif isinstance(content, str):
        p.write_bytes(content.encode('utf-8'))
    else:
        p.write_bytes(json.dumps(content).encode('ascii'))
    return p


def safe_verify(v, data):
    try:
        return v.verify(data), None
    except Exception as exc:
        return None, repr(exc)[:200]


# ------------------------------------------------------------------ S0 original checks
def section0(t):
    S, v, tmp = 'S0', t.mod, t.tmp
    control = json.loads((HERE/'control_packing_at_V.json').read_text())
    cert = rc.certify(squares_of(control), F(control['L']))
    check(S, 'V-control (Team B exact E1 at V) admissible by independent certificate',
          len(control['squares']) == 17 and not cert['wall_bad'] and not cert['sep_fail'])
    for name, cand in (('grid', grid()), ('V-control', control)):
        r, err = safe_verify(v, cand)
        check(S, name + ' PASS with 136 pairs', r is not None and r.get('geometry') == 'PASS'
              and r.get('pairs_checked') == 136, err)
        check(S, name + " 'greater', not an improvement", r is not None
              and r.get('comparison_to_reference_U') == 'greater'
              and r.get('strict_improvement_over_reference') is False, err)
    r, err = safe_verify(v, grid())
    check(S, "grid minimum wall margin '0' (exact wall contacts)", r is not None and r.get('minimum_wall_margin') == '0')
    check(S, "grid contains exact pair contacts (a pair gap '0')", r is not None
          and any(w.get('gap') == '0' for w in r.get('pair_witnesses', [])))
    transformed = copy.deepcopy(control)
    for q in transformed['squares']:
        q['cos'], q['sin'] = str(-F(q['sin'])), q['cos']
    r, err = safe_verify(v, transformed)
    check(S, 'V-control with quarter-turn relabelling PASS', r is not None and r.get('geometry') == 'PASS', err)
    reflected = copy.deepcopy(control)
    for q in reflected['squares']:
        q['x'] = str(F(control['L'])-F(q['x']))
        q['cos'] = str(-F(q['cos']))
    r, err = safe_verify(v, reflected)
    check(S, 'V-control reflected in x=L/2 PASS', r is not None and r.get('geometry') == 'PASS', err)
    bad = grid(); bad['squares'][1]['x'] = str(F(3, 2)-F(1, 10**30))
    r, err = safe_verify(v, bad)
    check(S, 'grid 1e-30 overlap reported as pair (0,1)', r is not None and r.get('reason') == 'interior overlap'
          and r.get('pair') == [0, 1], err)
    bad = grid(); bad['squares'][0]['x'] = str(F(1, 2)-F(1, 10**30))
    r, err = safe_verify(v, bad)
    check(S, 'grid 1e-30 wall push reported for square 0', r is not None and r.get('reason') == 'wall violation'
          and r.get('square') == 0, err)
    bad = grid(); bad['squares'][1] = bad['squares'][0]
    r, err = safe_verify(v, bad)
    check(S, 'duplicated square FAIL as overlap (0,1)', r is not None and r.get('geometry') == 'FAIL'
          and r.get('pair') == [0, 1], err)
    mutations = [('L=0', lambda d: d.update(L='0')),
                 ('16 squares', lambda d: d.update(squares=d['squares'][:16])),
                 ('cos 999/1000', lambda d: d['squares'][0].update(cos='999/1000')),
                 ('float L', lambda d: d.update(L=5.0)),
                 ('bool L', lambda d: d.update(L=True)),
                 ('zero denominator', lambda d: d.update(L='5/0')),
                 ('extra square member', lambda d: d['squares'][0].update(theta='1/2'))]
    for name, mutate in mutations:
        bad = grid(); mutate(bad)
        try:
            v.verify(bad)
            rejected = False
        except (ValueError, TypeError):
            rejected = True
        except Exception:
            rejected = False
        check(S, 'in-process malformed rejected: ' + name, rejected)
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
    check(S, 'comparison of the two decimal brackets of U', ok)
    p = write(tmp, 'grid.json', grid())
    check(S, 'CLI grid exit 0', t.cli([p])[0] == 0)
    check(S, 'CLI grid --require-improvement exit 1', t.cli(['--require-improvement', p])[0] == 1)
    pc = write(tmp, 'control.json', (HERE/'control_packing_at_V.json').read_bytes())
    code, out, _ = t.cli([pc])
    check(S, 'CLI V-control exit 0 (E1 never excluded)', code == 0)
    check(S, 'CLI V-control reports the input sha256', out is not None
          and out.get('input_sha256') == INPUT_SHA256['control_packing_at_V.json'])
    check(S, 'CLI V-control --require-improvement exit 1', t.cli(['--require-improvement', pc])[0] == 1)
    code, out, _ = t.cli([write(tmp, 'brace.json', '{')])
    check(S, 'CLI malformed JSON exit 2 with a JSON report', code == 2 and out is not None
          and out.get('geometry') == 'INPUT_REJECTED')


# ------------------------------------------------------------------ S1 strict grammar (A7)
def big_half(k):
    """The string 5*10^k / 10^(k+1) (value 1/2)."""
    return '5' + '0'*k + '/1' + '0'*(k+1)


def section1(t):
    S, tmp = 'S1', t.tmp
    g = json.dumps(grid())
    sub = [
        ('I30 duplicate L', '"L": "5"', '"L": "4", "L": "5"'),
        ('I31 duplicate square x', '"x": "1/2"', '"x": "9/2", "x": "1/2"'),
        ('D3 escaped duplicate name', '"x": "1/2"', '"x": "9/2", "\\u0078": "1/2"'),
        ('duplicate name in a nested note', '{"L": "5"', '{"note": {"a": 1, "a": 2}, "L": "5"'),
        ('I33 unknown square member theta', '"sin": "0"', '"sin": "0", "theta": "1/2"'),
        ('square metadata member note', '"sin": "0"', '"sin": "0", "note": "first"'),
        ('square member missing', ', "sin": "0"', ''),
        ('I34 escaped Arabic-Indic digit', '"x": "1/2"', '"x": "\\u0661/2"'),
        ('raw Arabic-Indic digit, second place', '"x": "3/2"', '"x": "3/\u0662"'),
        ('fullwidth digit, second place', '"x": "9/2"', '"x": "9/\uff12"'),
        ('Unicode digit inside numerator', '"x": "1/2"', '"x": "1\u0661/22"'),
        ('I35 leading zero', '"x": "1/2"', '"x": "01/2"'),
        ('leading zero in denominator', '"x": "1/2"', '"x": "1/02"'),
        ('plus sign', '"x": "1/2"', '"x": "+1/2"'),
        ('leading space', '"x": "1/2"', '"x": " 1/2"'),
        ('trailing newline', '"x": "1/2"', '"x": "1/2\\n"'),
        ('underscore', '"x": "1/2"', '"x": "1_0/20"'),
        ('decimal string', '"x": "1/2"', '"x": "0.5"'),
        ('exponent string', '"x": "1/2"', '"x": "5e-1"'),
        ('zero denominator', '"L": "5"', '"L": "5/0"'),
        ('negative denominator', '"x": "1/2"', '"x": "1/-2"'),
        ('double slash', '"x": "1/2"', '"x": "1//2"'),
        ('hexadecimal', '"sin": "0"', '"sin": "0x0"'),
        ('JSON float coordinate', '"x": "1/2"', '"x": 0.5'),
        ('JSON exponent integer', '"cos": "1"', '"cos": 1e0'),
        ('JSON float in a top-level note', '{"L": "5"', '{"note": 1.5, "L": "5"'),
        ('NaN in a top-level note', '{"L": "5"', '{"note": NaN, "L": "5"'),
        ('Infinity as L', '"L": "5"', '"L": Infinity'),
        ('boolean L', '"L": "5"', '"L": true'),
        ('null sin', '"sin": "0"', '"sin": null'),
        ('list x', '"x": "1/2"', '"x": [1, 2]'),
        ('object L', '"L": "5"', '"L": {"v": "5"}'),
        ('squares as object', '"squares": [', '"squares": {"s": ['),
        ('numerator of 4001 digits', '"x": "1/2"', '"x": "%s"' % ('1' + '0'*4000 + '/2' + '0'*4000)),
        ('denominator of 4001 digits', '"x": "1/2"', '"x": "%s"' % big_half(3999)),
        ('JSON integer L of 4001 digits', '"L": "5"', '"L": %d' % 10**4000),
        # v1.1 (check item 6): the numerator ALONE is over the limit, so the denominator guard cannot
        # reject it (kills the mutant len(num) > MAX_DIGITS + 1).
        ('numerator of 4001 digits over a 1-digit denominator', '"L": "5"', '"L": "%s"' % ('1' + '0'*4000 + '/2')),
        ('string integer of 4001 digits', '"L": "5"', '"L": "%s"' % ('1' + '0'*4000)),
    ]
    for name, old, new in sub:
        text = g.replace(old, new, 1)
        if name == 'squares as object':
            text = text[:-1] + '}}'
        if text == g:
            check(S, name + ' (harness: substitution failed)', False)
            continue
        code, out, _ = t.cli([write(tmp, 's1.json', text)])
        check(S, name + ': exit 2 INPUT_REJECTED', code == 2 and out is not None
              and out.get('geometry') == 'INPUT_REJECTED', 'exit %s' % code)
    raw_cases = [('UTF-8 byte order mark', b'\xef\xbb\xbf' + g.encode('ascii')),
                 ('UTF-16 encoding', g.encode('utf-16')),
                 ('invalid UTF-8 in a note', g.replace('{"L"', '{"note": "@", "L"', 1).encode('ascii').replace(b'@', b'\xff')),
                 ('empty file', b''),
                 ('top level is a list', b'[]')]
    for name, raw in raw_cases:
        code, out, _ = t.cli([write(tmp, 's1b.json', raw)])
        check(S, name + ': exit 2 INPUT_REJECTED', code == 2 and out is not None
              and out.get('geometry') == 'INPUT_REJECTED', 'exit %s' % code)
    accepted = [
        ('numerator of exactly 4000 digits', '"x": "1/2"', '"x": "%s"' % ('1' + '0'*3999 + '/2' + '0'*3999)),
        ('denominator of exactly 4000 digits', '"x": "1/2"', '"x": "%s"' % big_half(3998)),
        ('JSON integer L of 4000 digits', '"L": "5"', '"L": %d' % 10**3999),
        ('JSON integers and "-0"', '"cos": "1", "sin": "0"', '"cos": 1, "sin": "-0"'),
        # v1.1 controls: the same shapes at exactly 4000 digits pass the grammar (L = 10^3999/2 and
        # L = 10^3999; the grid lies in [0, L]^2, so the verdict is PASS, exit 0).
        ('numerator of exactly 4000 digits over a 1-digit denominator', '"L": "5"', '"L": "%s"' % ('1' + '0'*3999 + '/2')),
        ('string integer of exactly 4000 digits', '"L": "5"', '"L": "%s"' % ('1' + '0'*3999)),
    ]
    for name, old, new in accepted:
        text = g.replace(old, new, 1)
        code, out, _ = t.cli([write(tmp, 's1c.json', text)])
        check(S, name + ': accepted, exit 0', code == 0 and out is not None and out.get('geometry') == 'PASS',
              'exit %s' % code)
    code, out, _ = t.cli([write(tmp, 's1d.json', {'note': 'free text', **grid()})])
    check(S, 'top-level note accepted and reported', code == 0 and out is not None
          and out.get('undocumented_top_level_members') == ['note'])
    code, out, _ = t.cli([write(tmp, 's1e.json', grid())])
    check(S, 'no top-level extras reported as []', code == 0 and out is not None
          and out.get('undocumented_top_level_members') == [])


# ------------------------------------------------------------------ S2 exit codes (A8)
def bigden_candidates():
    """Admissible (and infeasible) packings at L=6 whose pair-(0,1) gap has > 4300 digits."""
    d0, d1 = F(1, 3**4600), F(1, 7**2600)
    sq = []
    for k in range(17):
        sq.append((F(3, 5) + F(6, 5)*(k % 5), F(3, 5) + F(6, 5)*(k // 5), F(1), F(0)))
    ok = list(sq)
    ok[0] = (sq[0][0] + d0,) + sq[0][1:]
    ok[1] = (sq[1][0] - d1,) + sq[1][1:]
    bad = list(ok)
    bad[1] = (sq[1][0] - F(1, 5) - d1,) + sq[1][1:]
    return ok, bad, F(1, 5) - d0 - d1, -(d0 + d1)


def section2(t):
    S, tmp = 'S2', t.tmp
    for depth in (1000, 100000, 200000, 1000000):
        code, out, _ = t.cli([write(tmp, 'deep.json', '[' * depth)])
        check(S, "unclosed '[' nesting %d: exit 2 with a JSON report" % depth, code == 2 and out is not None
              and out.get('geometry') in ('INPUT_REJECTED', 'NO_VERDICT'), 'exit %s' % code)
    code, out, _ = t.cli([write(tmp, 'deep.json', '[' * 200000 + ']' * 200000)])
    check(S, 'balanced nesting 200000: exit 2', code == 2 and out is not None, 'exit %s' % code)
    code, out, _ = t.cli([write(tmp, 'deep.json', '{"a":' * 200000)])
    check(S, 'object nesting 200000: exit 2', code == 2 and out is not None, 'exit %s' % code)
    g = json.dumps(grid())
    code, out, _ = t.cli([write(tmp, 'deep.json', g[:-1] + ', "note": ' + '[' * 200000 + ']' * 200000 + '}')])
    check(S, 'admissible grid with a note nested 200000 deep: exit 2, not 1', code == 2 and out is not None,
          'exit %s' % code)
    code, out, _ = t.cli([write(tmp, 'deep.json', g[:-1] + ', "note": ' + '[' * 1000 + ']' * 1000 + '}')])
    check(S, 'admissible grid with a note nested 1000 deep: exit 0', code == 0, 'exit %s' % code)
    for arg in ('-h', '--help', '--h', '--he'):
        write(tmp, arg, grid())
        code, _, _ = t.cli([arg], cwd=str(tmp))
        check(S, 'argv %r never exits 0 without verification' % arg, code not in (0, None), 'exit %s' % code)
    code, out, _ = t.cli(['--', '-h'], cwd=str(tmp))
    check(S, "a file named '-h' is verified after '--' (exit 0)", code == 0 and out is not None
          and out.get('geometry') == 'PASS', 'exit %s' % code)
    code, out, _ = t.cli([tmp/'no_such_file.json'])
    check(S, 'missing file: exit 2', code == 2 and out is not None, 'exit %s' % code)
    code, out, _ = t.cli([tmp])
    check(S, 'directory as candidate: exit 2', code == 2 and out is not None, 'exit %s' % code)
    ok, bad, gap_ok, gap_bad = bigden_candidates()
    p_ok = write(tmp, 'bigden_ok.json', with_digit_limit(0, to_candidate, 6, ok))
    p_bad = write(tmp, 'bigden_bad.json', with_digit_limit(0, to_candidate, 6, bad))
    code, out, raw = t.cli([p_ok])
    gap_text = None
    if out is not None:
        gap_text = next((w.get('gap') for w in out.get('pair_witnesses', []) if w.get('pair') == [0, 1]), None)
    check(S, 'O2: admissible packing with a 4300+-digit exact gap: exit 0, not 2', code == 0, 'exit %s' % code)
    check(S, 'O2: the printed gap of pair (0,1) is exact and has more than 4300 digits',
          isinstance(gap_text, str) and len(gap_text) > 4300
          and with_digit_limit(0, lambda s: F(s) == gap_ok, gap_text))
    code, out, _ = t.cli([p_bad])
    check(S, 'O2: overlap by a 4300+-digit amount: exit 1 with the exact gap', code == 1 and out is not None
          and out.get('pair') == [0, 1]
          and with_digit_limit(0, lambda s: isinstance(s, str) and F(s) == gap_bad, out.get('best_separating_gap')),
          'exit %s' % code)
    env = dict(os.environ, PYTHONINTMAXSTRDIGITS='640')
    text = g.replace('"x": "1/2"', '"x": "%s"' % big_half(3998), 1)
    code, _, _ = t.cli([write(tmp, 'env640.json', text)], isolated=False, env=env)
    check(S, 'PYTHONINTMAXSTRDIGITS=640 does not reject a valid 4000-digit numeral', code == 0, 'exit %s' % code)
    text = g.replace('"L": "5"', '"L": %d' % 10**3999, 1)
    code, _, _ = t.cli([write(tmp, 'env640b.json', text)], isolated=False, env=env)
    check(S, 'PYTHONINTMAXSTRDIGITS=640 does not reject a valid 4000-digit JSON integer (parsed under the default limit)',
          code == 0, 'exit %s' % code)
    bad_sibling = t.stage('deep_sibling', sibling=b'[' * 200000)
    code, out, _ = t.cli([write(tmp, 'grid.json', grid())], prog=bad_sibling)
    check(S, "sibling reference_U.json of 200000 '[': exit 2", code == 2 and out is not None, 'exit %s' % code)
    code, out, _ = t.cli([write(tmp, 'grid.json', grid()), 'extra_positional'])
    check(S, 'unexpected extra argument: exit 2', code == 2, 'exit %s' % code)


# ------------------------------------------------------------------ S3 pinned U (A9)
def canonical_digest(coeffs, interval):
    text = json.dumps({'coefficients_descending': list(coeffs), 'isolating_interval': list(interval)},
                      separators=(',', ':'))
    return hashlib.sha256(text.encode('ascii')).hexdigest()


def sign_int_poly(desc, x):
    """Sign of sum desc[k] x^(n-k) at rational x, exactly (Horner in Fractions)."""
    y = F(0)
    for c in desc:
        y = y*x + c
    return (y > 0) - (y < 0)


def section3(t):
    S, tmp, v = 'S3', t.tmp, t.mod
    ref = json.loads((HERE/'reference_U.json').read_text())
    coeffs, interval = ref['coefficients_descending'], ref['isolating_interval']
    check(S, 'pinned reference file digest recomputed from its contents',
          canonical_digest(coeffs, interval) == U_DIGEST)
    check(S, 'embedded coefficients and interval equal the pinned reference file',
          list(getattr(v, 'PINNED_COEFFICIENTS_DESC', ())) == coeffs
          and list(getattr(v, 'PINNED_INTERVAL', ())) == interval)
    lo, hi = F(interval[0]), F(interval[1])
    check(S, 'independent sign change of PL across the bracket and at the decimal brackets',
          sign_int_poly(coeffs, lo) == sign_int_poly(coeffs, F('4.67553009360455')) != 0
          and sign_int_poly(coeffs, hi) == sign_int_poly(coeffs, F('4.67553009360456')) != 0
          and sign_int_poly(coeffs, lo) != sign_int_poly(coeffs, hi) and lo < hi == V)
    pg = write(tmp, 'grid.json', grid())
    code, out, _ = t.cli([pg])
    check(S, 'output prints the U digest', code == 0 and out is not None
          and out.get('U_definition_sha256') == U_DIGEST
          and (out.get('reference_U') or {}).get('U_definition_sha256') == U_DIGEST)
    check(S, 'output prints the program sha256', out is not None
          and out.get('program_sha256') == hashlib.sha256(t.source).hexdigest())
    g1 = grid(); g1['squares'][1]['x'] = str(F(3, 2)-F(1, 10**30))
    code, out, _ = t.cli([write(tmp, 'grid_overlap.json', g1)])
    check(S, 'a FAIL verdict (exit 1) also prints the U digest', code == 1 and out is not None
          and out.get('geometry') == 'FAIL' and out.get('U_definition_sha256') == U_DIGEST)
    code, out, _ = t.cli([pg], prog=t.bare)
    check(S, 'sibling absent: embedded U used, exit 0', code == 0 and out is not None
          and str((out.get('reference_U') or {}).get('sibling_reference_file', '')).startswith('absent'))
    swapped = json.dumps({'coefficients_descending': [1, 0, -26], 'isolating_interval': ['5', '26/5']}).encode()
    prog = t.stage('swapped', sibling=swapped)
    code, out, stdout = t.cli(['--require-improvement', pg], prog=prog)
    check(S, 'swapped sibling x^2-26 on (5,26/5): exit 2', code == 2, 'exit %s' % code)
    check(S, 'swapped sibling: no improvement announced', b'"strict_improvement_over_reference": true' not in stdout)
    wrong = json.dumps({'coefficients_descending': coeffs, 'isolating_interval': ['5', '6']}).encode()
    code, _, _ = t.cli(['--require-improvement', pg], prog=t.stage('wrong_bracket', sibling=wrong))
    check(S, 'sibling with the right polynomial on (5,6): exit 2', code == 2, 'exit %s' % code)
    reformatted = json.dumps(ref, indent=1).encode()
    code, _, _ = t.cli([pg], prog=t.stage('reformatted', sibling=reformatted))
    check(S, 'byte-different sibling with equal content: exit 2 (hash pin)', code == 2, 'exit %s' % code)
    src = t.source.decode('utf-8')
    for name, old, new in (('coefficient 4775 -> 4776', '    4775, -190430,', '    4776, -190430,'),
                           ('interval 9351/2000 -> 9352/2000', "('9351/2000', '11689/2500')",
                            "('9352/2000', '11689/2500')"),
                           ('digest edited', "PINNED_U_DEFINITION_SHA256 = 'f719", "PINNED_U_DEFINITION_SHA256 = 'e719")):
        if old not in src:
            check(S, 'edited embedded U (%s) (harness: text not found)' % name, False)
            continue
        code, _, _ = t.cli([pg], prog=t.stage('edited', text=src.replace(old, new, 1)))
        check(S, 'edited embedded U (%s): exit 2' % name, code == 2, 'exit %s' % code)
    try:
        ident = v.reference_identity()
        ok = ident.get('U_definition_sha256') == U_DIGEST and ident.get('coefficients_descending') == coeffs
    except Exception as exc:
        ok, ident = False, repr(exc)
    check(S, 'in-process reference_identity() names the pinned U', ok, ident if not ok else '')


# ------------------------------------------------------------------ S4 rotated exact contacts
def section4(t):
    S, tmp, v = 'S4', t.tmp, t.mod
    fixtures = rc.all_fixtures()
    log = []
    if not rc.check_contacts(log) or not all(rc.check_fixture(n, sq, e, log) for n, sq, e in fixtures):
        raise HarnessError('independent certificate failed: %s' % log[-1:])
    check(S, 'independent certificates of all %d fixtures and 6 contacts' % len(fixtures), len(fixtures) == 160)
    for name, sq, exp in fixtures:
        r, err = safe_verify(v, rc.to_json(sq, rc.L, name))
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
        got = err if r is None else '%s %s %s' % (r.get('geometry'), r.get('reason', ''), r.get('pair', r.get('square', '')))
        check(S, '%s expected %s' % (name, exp), ok, 'got %s' % got)
    by_name = {n: sq for n, sq, e in fixtures}
    for name, want in (('base_id', 0), ('X_14_15_id', 1)):
        p = write(tmp, name + '.json', rc.to_json(by_name[name], rc.L, name))
        check(S, 'CLI %s exit %d' % (name, want), t.cli([p])[0] == want)


# ------------------------------------------------------------------ S5 -O invariance (A10)
def section5(t):
    S = 'S5'
    files = [('this test', Path(__file__).resolve().read_bytes()),
             ('target', t.source),
             ('rotated_contacts.py', (HERE/'rotated_contacts.py').read_bytes()),
             ('crosscheck_v1.py', (HERE/'crosscheck_v1.py').read_bytes()),
             ('admit_indep_R2.py', (HERE/'admit_indep_R2.py').read_bytes()),
             ('mutants_v1.py', (HERE/'mutants_v1.py').read_bytes())]
    for name, src in files:
        try:
            tree = ast.parse(src)
            n_assert = sum(isinstance(n, ast.Assert) for n in ast.walk(tree))
            n_debug = sum(isinstance(n, ast.Name) and n.id == '__debug__' for n in ast.walk(tree))
            same = compile(src, name, 'exec', optimize=0) == compile(src, name, 'exec', optimize=1)
        except Exception as exc:
            n_assert, n_debug, same = -1, -1, False
        check(S, '%s: no assert, no __debug__' % name, n_assert == 0 and n_debug == 0,
              '%s asserts, %s __debug__' % (n_assert, n_debug))
        check(S, '%s: identical code objects at optimize=0 and optimize=1' % name, same)
    check(S, 'this run reports its optimization flag (%d)' % sys.flags.optimize, sys.flags.optimize in (0, 1, 2))


# ------------------------------------------------------------------ S6 comparator branches
def section6(t):
    S, v = 'S6', t.mod
    saved = getattr(v, 'reference', None)

    def toy(coeffs_ascending, lo, hi):
        p = [F(c) for c in coeffs_ascending]
        seq = v.sturm(p)
        return lambda: (p, seq, F(lo), F(hi))
    try:
        v.reference = toy([-2, 0, 1], 1, 2)                # sqrt 2
        check(S, 'toy sqrt2: below, inside and above the bracket',
              v.compare_reference(F(1)) == 'less' and v.compare_reference(F(2)) == 'greater'
              and v.compare_reference(F(7, 5)) == 'less' and v.compare_reference(F(140, 99)) == 'less'
              and v.compare_reference(F(99, 70)) == 'greater')
        v.reference = toy([-3, 2], 1, 2)                   # rational root 3/2
        check(S, "toy rational root: 'equal' at 3/2", v.compare_reference(F(3, 2)) == 'equal')
        v.reference = toy([0, -3, 0, 1], F(1, 2), 2)       # sqrt 3; p'(1) = 0
        check(S, 'toy x^3-3x: zero Sturm sign at L=1 handled',
              v.compare_reference(F(1)) == 'less' and v.compare_reference(F(17, 10)) == 'less'
              and v.compare_reference(F(7, 4)) == 'greater')
        v.reference = toy([-5, 1], 4, 6)                   # root 5 = the grid's L
        r, err = safe_verify(v, grid())
        check(S, "'equal' is never a strict improvement", r is not None
              and r.get('comparison_to_reference_U') == 'equal'
              and r.get('strict_improvement_over_reference') is False, err)
        v.reference = toy([-26, 0, 1], 5, F(26, 5))        # sqrt 26 > 5
        r, err = safe_verify(v, grid())
        check(S, 'toy root above L: improvement branch reachable in-process', r is not None
              and r.get('strict_improvement_over_reference') is True, err)
    finally:
        v.reference = saved


# ------------------------------------------------------------------ S7 cross-checker
def section7(t):
    S, tmp = 'S7', t.tmp
    check(S, 'cross-checker pins the release v1 program',
          xc.PINNED_SHA256.get(xc.V1) == sha256(HERE/PROGRAM))
    check(S, 'cross-checker pins admit_indep_R2.py',
          xc.PINNED_SHA256.get(xc.INDEP) == INPUT_SHA256['admit_indep_R2.py'] == sha256(HERE/'admit_indep_R2.py'))

    def run(path, *flags):
        cmd = [sys.executable, '-I', '-B', str(HERE/'crosscheck_v1.py')] + list(flags) + [str(path)]
        r = subprocess.run(cmd, capture_output=True, timeout=3600)
        try:
            out = json.loads(r.stdout)
        except Exception:
            out = None
        return r.returncode, out or {}
    g1 = grid(); g1['squares'][1]['x'] = str(F(3, 2)-F(1, 10**30))
    g2 = grid(); g2['squares'][0]['x'] = str(F(1, 2)-F(1, 10**30))
    ok, bad, _, _ = bigden_candidates()
    cases = [('grid', write(tmp, 'x_grid.json', grid()), (), 0, 'AGREE'),
             ('V-control', HERE/'control_packing_at_V.json', (), 0, 'AGREE'),
             ('V-control flagged', HERE/'control_packing_at_V.json', ('--require-improvement',), 1, 'AGREE'),
             ('1e-30 overlap', write(tmp, 'x_ov.json', g1), (), 1, 'AGREE'),
             ('1e-30 wall push', write(tmp, 'x_wall.json', g2), (), 1, 'AGREE'),
             ('I30 duplicate L', write(tmp, 'x_i30.json', json.dumps(grid()).replace('"L": "5"', '"L": "4", "L": "5"')), (), 2, 'BOTH_REJECTED'),
             ('O2 long exact gaps', write(tmp, 'x_big.json', with_digit_limit(0, to_candidate, 6, ok)), (), 0, 'AGREE'),
             ('square metadata member (documented policy difference)',
              write(tmp, 'x_meta.json', json.dumps(grid()).replace('"sin": "0"', '"sin": "0", "note": "a"', 1)), (), 3, 'DISAGREE')]
    for name, path, flags, want, status in cases:
        code, out = run(path, *flags)
        check(S, 'crosscheck %s: exit %d %s' % (name, want, status), code == want and out.get('crosscheck') == status,
              'exit %s %s %s' % (code, out.get('crosscheck'), out.get('disagreements')))
    code, out = run(HERE/'control_packing_at_V.json')
    check(S, 'crosscheck reports two separate verdicts on the V-control',
          out.get('feasibility') == 'FEASIBLE' and out.get('L_vs_U') == 'greater' and out.get('improvement') is False)
    # In-process: synthetic disagreements must be detected by compare().
    base = {}
    for key, prog, flags in (('v1', xc.V1, []), ('v1_flag', xc.V1, ['--require-improvement']),
                             ('indep', xc.INDEP, ['--witnesses']), ('indep_flag', xc.INDEP, ['--require-improvement'])):
        base[key] = xc.run_checker(prog, flags, HERE/'control_packing_at_V.json')
    raw = (HERE/'control_packing_at_V.json').read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    parse = xc.v1_side_and_comparison(raw)
    _, D0 = xc.compare(base, sha, parse)
    check(S, 'compare(): genuine V-control outputs agree', D0 == [], D0)

    def mutated(key, fn):
        res = copy.deepcopy(base)
        fn(res[key][1])
        return res
    edits = [('one pair gap changed', 'indep', lambda o: o['pair_witnesses'][7].update(gap='0')),
             ('feasibility flipped', 'indep', lambda o: o.update(feasible=False)),
             ('comparison with U changed', 'indep', lambda o: o.update(L_vs_reference='less')),
             ('input hash changed', 'v1', lambda o: o.update(input_sha256='0'*64))]
    for name, key, fn in edits:
        _, D = xc.compare(mutated(key, fn), sha, parse)
        check(S, 'compare() detects: %s' % name, len(D) > 0)
    _, D = xc.compare(base, sha, (V + 1, 'greater'))
    check(S, 'compare() detects: L differs from the in-process parse', len(D) > 0)
    # v1.1 (objection O-R2-help): the repaired admit_indep_R2.py has no help action and no option
    # abbreviations. Each help argv names a file (in the cwd) holding the admissible grid, so exit 0
    # would mean help or verification of that file; the repaired program must exit 2 with no verdict.
    rdir = tmp/'r2argv'
    rdir.mkdir()
    for name in ('grid.json', '-h', '--help', '--he', '--h'):
        write(rdir, name, grid())

    def r2(args):
        r = subprocess.run([sys.executable, '-I', '-B', str(HERE/'admit_indep_R2.py')] + list(args),
                           capture_output=True, timeout=600, cwd=str(rdir))
        return r.returncode, r.stdout
    for arg in ('-h', '--help', '--he', '--h'):
        code, stdout = r2([arg])
        check(S, 'admit_indep_R2 argv %r: exit 2, no verdict' % arg, code == 2 and b'"status"' not in stdout,
              'exit %s' % code)
    for abbrev in ('--require', '--witn', '--allow', '--qu'):
        code, stdout = r2([abbrev, 'grid.json'])
        check(S, 'admit_indep_R2 abbreviation %r: exit 2, no verdict' % abbrev,
              code == 2 and b'"status"' not in stdout and b'exit=' not in stdout, 'exit %s' % code)
    code, stdout = r2(['--witnesses', '--', '-h'])
    check(S, "admit_indep_R2: a file named '-h' after '--' is verified (exit 0, FEASIBLE)",
          code == 0 and b'"status": "FEASIBLE"' in stdout, 'exit %s' % code)


# ------------------------------------------------------------------ S8 E1 controls near U
def section8(t):
    S, tmp, v = 'S8', t.tmp, t.mod
    e1 = json.loads((HERE/'control_E1_rational_L_4.6755301.json').read_text())
    L = F(e1['L'])
    cert = rc.certify(squares_of(e1), L)
    check(S, 'Team A rational E1 at L=46755301/10^7 admissible by independent certificate',
          not cert['wall_bad'] and not cert['sep_fail'])
    check(S, 'this L lies strictly inside the isolating bracket (Sturm branch exercised)',
          F(9351, 2000) < L < V)
    r, err = safe_verify(v, e1)
    check(S, "E1 at 46755301/10^7: PASS, 'greater' (U < L), not an improvement", r is not None
          and r.get('geometry') == 'PASS' and r.get('comparison_to_reference_U') == 'greater'
          and r.get('strict_improvement_over_reference') is False, err)
    p = write(tmp, 'e1.json', (HERE/'control_E1_rational_L_4.6755301.json').read_bytes())
    check(S, 'CLI E1 control exit 0', t.cli([p])[0] == 0)
    check(S, 'CLI E1 control --require-improvement exit 1', t.cli(['--require-improvement', p])[0] == 1)
    below = dict(e1, L='467553/100000')
    cert = rc.certify(squares_of(below), F(below['L']))
    check(S, 'the same squares at L=4.67553 < U violate a wall (independent certificate)', len(cert['wall_bad']) > 0)
    pb = write(tmp, 'e1_below.json', below)
    code, out, _ = t.cli([pb])
    check(S, 'CLI E1 squares at L=4.67553: exit 1 wall violation', code == 1 and out is not None
          and out.get('reason') == 'wall violation')
    check(S, 'CLI E1 squares at L=4.67553 --require-improvement: exit 1', t.cli(['--require-improvement', pb])[0] == 1)
    check(S, 'comparator: 4.67553 < U < 4.6755301',
          v.compare_reference(F('4.67553')) == 'less' and v.compare_reference(L) == 'greater')


# ------------------------------------------------------------------ S9 archive pin (optional)
def section9(root):
    S = 'S9'
    arch = Path(root)/'archive/legacy_workspace/root_exact3.py'
    check(S, 'archive root_exact3.py found and sha256 pinned', arch.is_file() and sha256(arch) == ARCHIVE_SHA256)
    coeffs = None
    try:
        for node in ast.walk(ast.parse(arch.read_text())):
            if isinstance(node, ast.Assign) and any(getattr(tg, 'id', None) == 'PL_c' for tg in node.targets):
                coeffs = ast.literal_eval(node.value)
    except Exception:
        coeffs = None
    ref = json.loads((HERE/'reference_U.json').read_text())
    check(S, 'archive PL_c equals the embedded coefficients', coeffs == ref['coefficients_descending'])
    check(S, 'reference file names the archive and its sha256',
          ref.get('source_path') == 'archive/legacy_workspace/root_exact3.py' and ref.get('source_sha256') == ARCHIVE_SHA256)


def main(argv):
    args = list(argv[1:])
    opts = {}
    for flag in ('--target', '--tmpdir', '--summary-json', '--repo-root'):
        if flag in args:
            k = args.index(flag)
            if k + 1 >= len(args):
                print('HARNESS ERROR: %s needs a value' % flag)
                return 2
            opts[flag] = args[k+1]
            del args[k:k+2]
    if args:
        print('HARNESS ERROR: unexpected arguments %s' % args)
        return 2
    for name, digest in INPUT_SHA256.items():
        if not (HERE/name).is_file() or sha256(HERE/name) != digest:
            print('HARNESS ERROR: release input %s missing or not sha256 %s' % (name, digest[:12]))
            return 2
    target = Path(opts.get('--target', HERE/PROGRAM)).resolve()
    if not target.is_file():
        print('HARNESS ERROR: missing target', target)
        return 2
    source = target.read_bytes()
    tmproot = None
    if '--tmpdir' in opts:
        tmproot = Path(opts['--tmpdir']).resolve()
        tmproot.mkdir(parents=True, exist_ok=True)
    harness_error = None
    counts = dict(SECTION_COUNTS)
    with tempfile.TemporaryDirectory(prefix='admission-v1-test-', dir=str(tmproot) if tmproot else None) as tmpdir:
        tmp = Path(tmpdir)
        try:
            t = Target(source, tmp)
        except Exception as exc:
            t = None
            check('LOAD', 'target module imports', False, repr(exc))
        sections = [('S0', section0), ('S1', section1), ('S2', section2), ('S3', section3),
                    ('S4', section4), ('S5', section5), ('S6', section6), ('S7', section7), ('S8', section8)]
        for sec, fn in sections:
            if t is None:
                continue
            try:
                fn(t)
            except HarnessError as exc:
                harness_error = str(exc)
                break
            except Exception as exc:
                check(sec, 'section ran to completion', False, repr(exc))
        if '--repo-root' in opts:
            counts['S9'] = S9_COUNT
            section9(opts['--repo-root'])
    by_sec = {}
    for s, _, ok, _ in RESULTS:
        a, b = by_sec.get(s, (0, 0))
        by_sec[s] = (a + ok, b + 1)
    for sec, want in sorted(counts.items()):
        got = by_sec.get(sec, (0, 0))[1]
        check('COUNT', '%s ran %d checks (pinned %d)' % (sec, got, want), got == want)
    failed = [r for r in RESULTS if not r[2]]
    code = 2 if harness_error else (1 if failed else 0)
    by_sec = {}
    for s, _, ok, _ in RESULTS:
        a, b = by_sec.get(s, (0, 0))
        by_sec[s] = (a + ok, b + 1)
    print('target:', target)
    print('target sha256:', hashlib.sha256(source).hexdigest())
    print('python:', sys.version.split()[0], 'optimize flag:', sys.flags.optimize)
    print('sections:', ', '.join('%s %d/%d' % (s, a, b) for s, (a, b) in sorted(by_sec.items())))
    for s, label, ok, detail in failed[:40]:
        print('  FAILED %s: %s %s' % (s, label, detail))
    if len(failed) > 40:
        print('  ... and %d more failures' % (len(failed) - 40))
    if '--summary-json' in opts:
        Path(opts['--summary-json']).write_text(json.dumps(
            {'exit': code, 'harness_error': harness_error, 'target_sha256': hashlib.sha256(source).hexdigest(),
             'sections': {s: list(ab) for s, ab in by_sec.items()},
             'failed': [[s, label] for s, label, ok, _ in failed]}, indent=1))
    if harness_error:
        print('HARNESS ERROR:', harness_error)
    elif failed:
        print('FAIL: %d of %d checks failed.' % (len(failed), len(RESULTS)))
    else:
        print('PASS: %d explicit checks (original controls, A7 grammar, A8 exits, A9 pinned U, '
              '160 rotated exact-contact fixtures, -O invariance, comparator, cross-checker, E1 controls).'
              % len(RESULTS))
    return code


if __name__ == '__main__':
    sys.exit(main(sys.argv))
