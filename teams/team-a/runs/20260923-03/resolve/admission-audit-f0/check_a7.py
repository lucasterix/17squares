"""Exact checks for the resolution of admission-audit finding A7 (input guards).

Own code; standard library only; Fraction/integer arithmetic for every geometric
decision; no assert statements (decisions survive python -O, never used).
Imports: strict_guard (own). The producer program is NOT imported; part G runs a
copy of it and a patched copy as subprocesses FOR INFORMATION ONLY.

Parts
  A  exhaustive over all code points: the prototype's \\d = Unicode Nd, and each
     such character has one decimal value, used by int() and Fraction().
  B  exhaustive over all strings of length <= 7 on a 7-letter alphabet: the
     canonical ASCII grammar is contained in the prototype grammar, and on the
     prototype grammar Fraction(s) equals an own digit-by-digit evaluator.
  C  duplicate names (I30, I31, D1, D2, D3): Python's default parse equals the
     last-wins reading; the first-wins reading differs; the last-wins reading is
     admissible (full exact certificate) and the first-wins reading is
     inadmissible (exact witness).
  D  I33: the undocumented 'theta' member, if it were honoured, gives an
     inadmissible square (exact bound via Taylor inequalities).
  E  I34/I35: the parsed values equal the canonical grid values.
     B also checks that the minimal patch's grammar (the prototype pattern with
     re.ASCII) is exactly the prototype grammar restricted to ASCII strings.
  F  strict_guard (OPTIONAL strict variant) on every control: membership in its
     language C_strict and, on C_strict, equality with the prototype-model parse.
  G  (information only) the producer copy P versus the minimal patch P'
     (repair.patch) on 80 files x 2 modes: checks the conservativity theorem.

Replay: /opt/homebrew/bin/python3 check_a7.py   (from this directory)
"""
import hashlib
import json
import re
import subprocess
import sys
import unicodedata
from fractions import Fraction
from itertools import product
from pathlib import Path

from strict_guard import InputError, load_candidate

HERE = Path(__file__).resolve().parent
CONTROLS = HERE.parent.parent / 'admission-audit' / 'controls'
OWN = HERE / 'files'
PY = '/opt/homebrew/bin/python3'
PROTO_RE = r'-?\d+(?:/[1-9]\d*)?'          # the prototype's pattern, line 21 (read, not imported)
CANON_RE = r'-?(?:0|[1-9][0-9]*)(?:/[1-9][0-9]*)?'
FAILS = []


def fail(msg):
    FAILS.append(msg)
    print('FAIL:', msg)


# ---------------------------------------------------------------- geometry
def vertices(q):
    x, y, c, s = q
    return [(x + (e * c - d * s) / 2, y + (e * s + d * c) / 2)
            for e, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def weak_separation(qi, qj):
    """The edge normal n with the largest projection gap, if that gap is >= 0 (a weak
    separating line n.z = t exists); None if all four gaps are negative."""
    Pi, Pj = vertices(qi), vertices(qj)
    best = None
    for q in (qi, qj):
        c, s = q[2], q[3]
        for n in ((c, s), (-s, c)):
            a = [n[0] * x + n[1] * y for x, y in Pi]
            b = [n[0] * x + n[1] * y for x, y in Pj]
            gap = max(min(b) - max(a), min(a) - max(b))
            if best is None or gap > best[1]:
                best = (n, gap)
    return best if best[1] >= 0 else None


def admissibility_certificate(L, qs):
    """True only with a complete exact certificate (sufficient direction only)."""
    if len(qs) != 17 or L <= 0:
        return False, 'shape'
    for q in qs:
        if q[2] * q[2] + q[3] * q[3] != 1:
            return False, 'non-unit'
        for x, y in vertices(q):
            if not (0 <= x <= L and 0 <= y <= L):
                return False, 'wall'
    min_gap = None
    for i in range(17):
        for j in range(i + 1, 17):
            w = weak_separation(qs[i], qs[j])
            if w is None:
                return False, 'pair %d,%d not weakly separated on the four axes' % (i, j)
            min_gap = w[1] if min_gap is None else min(min_gap, w[1])
    return True, 'min over pairs of best-axis gap %s' % min_gap


def strictly_inside(z, q):
    x, y, c, s = q
    dx, dy = z[0] - x, z[1] - y
    return abs(dx * c + dy * s) < Fraction(1, 2) and abs(-dx * s + dy * c) < Fraction(1, 2)


def inadmissibility_witness(L, qs):
    """An exact witness that the tuple is NOT an admissible packing, or None."""
    for i, q in enumerate(qs):
        for k, (x, y) in enumerate(vertices(q)):
            if not (0 <= x <= L and 0 <= y <= L):
                return {'kind': 'vertex outside [0,L]^2', 'square': i, 'vertex': k,
                        'point': [str(x), str(y)], 'L': str(L)}
    for i in range(17):
        for j in range(i + 1, 17):
            a, b = qs[i], qs[j]
            for z in ((a[0], a[1]), (b[0], b[1]), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)):
                if strictly_inside(z, a) and strictly_inside(z, b):
                    return {'kind': 'common interior point', 'pair': [i, j],
                            'point': [str(z[0]), str(z[1])]}
    return None


# ---------------------------------------------------------------- readings
def proto_value(v):
    """Model of the prototype's rational() (lines 18-23), rewritten from reading."""
    if type(v) is int:
        return Fraction(v)
    if not isinstance(v, str) or not re.fullmatch(PROTO_RE, v):
        raise ValueError('rejected')
    return Fraction(v)


def tuple_from(data, value=proto_value):
    L = value(data['L'])
    qs = [tuple(value(r[k]) for k in ('x', 'y', 'cos', 'sin')) for r in data['squares']]
    return L, qs


def first_wins(pairs):
    out = {}
    for k, v in pairs:
        if k not in out:
            out[k] = v
    return out


def last_wins(pairs):
    out = {}
    for k, v in pairs:
        out[k] = v
    return out


def own_digit_value(s):
    """Own evaluator: sign, then digits read with unicodedata.decimal, base 10."""
    neg = s.startswith('-')
    body = s[1:] if neg else s
    num, _, den = body.partition('/')
    n = 0
    for ch in num:
        n = 10 * n + unicodedata.decimal(ch)
    d = 1
    if den:
        d = 0
        for ch in den:
            d = 10 * d + unicodedata.decimal(ch)
    return Fraction(-n if neg else n, d)


# ---------------------------------------------------------------- parts
def part_a():
    nd = matched = 0
    for cp in range(0x110000):
        ch = chr(cp)
        m = re.fullmatch(r'\d', ch) is not None
        is_nd = unicodedata.category(ch) == 'Nd'
        dec = unicodedata.decimal(ch, None)
        if m != is_nd or is_nd != (dec is not None):
            fail('A: code point %X: re \\d=%s Nd=%s decimal=%s' % (cp, m, is_nd, dec))
            continue
        if not m:
            if re.fullmatch(r'[0-9]', ch) or re.fullmatch(r'\d', ch, re.ASCII):
                fail('A: ASCII class matched non-Nd %X' % cp)
            continue
        matched += 1
        nd += 1
        ascii_class = re.fullmatch(r'[0-9]', ch) is not None
        if ascii_class != (0x30 <= cp <= 0x39) or (re.fullmatch(r'\d', ch, re.ASCII) is not None) != ascii_class:
            fail('A: ASCII classes disagree at %X' % cp)
        if not (0 <= dec <= 9) or int(ch) != dec or Fraction(ch) != dec \
                or Fraction('-' + ch + '/7') != Fraction(-dec, 7) or Fraction('1' + ch) != 10 + dec:
            fail('A: value disagreement at %X' % cp)
    print('A: %d code points in Unicode Nd = exactly those matched by the prototype \\d; '
          'each has one decimal value 0..9 used by int() and Fraction(); only 10 are ASCII' % nd)
    return {'nd_count': nd}


def part_b():
    alphabet = ['-', '/', '0', '1', '7', '٣', '１']
    total = proto = canon = patched_n = 0
    for n in range(1, 8):
        for t in product(alphabet, repeat=n):
            s = ''.join(t)
            total += 1
            pm = re.fullmatch(PROTO_RE, s) is not None
            cm = re.fullmatch(CANON_RE, s, re.ASCII) is not None
            if cm and not pm:
                fail('B: canonical but not prototype: %r' % s)
            am = re.fullmatch(PROTO_RE, s, re.ASCII) is not None      # the minimal patch's grammar
            if am != (pm and s.isascii()):
                fail('B: patched grammar is not (prototype grammar and ASCII) at %r' % s)
            if am:
                patched_n += 1
            if pm:
                proto += 1
                try:
                    v = Fraction(s)
                except Exception as exc:          # noqa: BLE001 (record, never hide)
                    fail('B: Fraction raised on %r: %r' % (s, exc))
                    continue
                if v != own_digit_value(s):
                    fail('B: value mismatch on %r' % s)
            if cm:
                canon += 1
    print('B: %d strings enumerated, %d in prototype grammar (all values = own digit reading), '
          '%d in canonical ASCII grammar (all inside the prototype grammar); patched grammar = prototype '
          'grammar restricted to ASCII strings (%d strings)' % (total, proto, canon, patched_n))
    return {'strings': total, 'proto': proto, 'canon': canon, 'patched': patched_n}


def part_c():
    files = [CONTROLS / 'I30_duplicate_L_key.json', CONTROLS / 'I31_duplicate_square_key.json',
             OWN / 'D1_dup_L_on_Vcontrol.json', OWN / 'D2_dup_square_members_on_Vcontrol.json',
             OWN / 'D3_escaped_duplicate_name_grid.json']
    out = {}
    for p in files:
        raw = p.read_bytes()
        default = json.loads(raw)
        lw = json.loads(raw, object_pairs_hook=last_wins)
        fw = json.loads(raw, object_pairs_hook=first_wins)
        if default != lw:
            fail('C: %s default parse differs from last-wins' % p.name)
        if fw == lw:
            fail('C: %s readings coincide' % p.name)
        L1, q1 = tuple_from(lw)
        L2, q2 = tuple_from(fw)
        ok1, info1 = admissibility_certificate(L1, q1)
        wit2 = inadmissibility_witness(L2, q2)
        ok2, _ = admissibility_certificate(L2, q2)
        if not ok1:
            fail('C: %s last-wins reading not certified admissible: %s' % (p.name, info1))
        if wit2 is None or ok2:
            fail('C: %s first-wins reading lacks an inadmissibility witness' % p.name)
        try:
            load_candidate(raw)
            fail('C: strict guard accepted %s' % p.name)
            strict = 'accepted'
        except InputError as exc:
            strict = 'rejected: ' + str(exc)
        out[p.name] = {'sha256': hashlib.sha256(raw).hexdigest(),
                       'last_wins_L': str(L1), 'last_wins': 'ADMISSIBLE (' + info1 + ')',
                       'first_wins_L': str(L2), 'first_wins_witness': wit2, 'strict_guard': strict}
        print('C: %s: last-wins L=%s admissible; first-wins L=%s NOT admissible (%s); strict: %s'
              % (p.name, L1, L2, wit2['kind'] if wit2 else None, strict[:40]))
    return out


def part_d():
    raw = (CONTROLS / 'I33_extra_theta_key.json').read_bytes()
    data = json.loads(raw)
    row = data['squares'][0]
    if row.get('theta') != '0.5':
        fail('D: unexpected I33 content')
    L, qs = tuple_from(data)
    ok, info = admissibility_certificate(L, qs)
    # Honouring theta = 1/2 rad: centre (1/2,1/2); lowest vertex y = 1/2 - (sin t + cos t)/2.
    # cos t >= 1 - t^2/2 (all real t) and sin t >= t - t^3/6 (t >= 0): exact lower bounds.
    t = Fraction(1, 2)
    cos_lb, sin_lb = 1 - t * t / 2, t - t ** 3 / 6
    y_ub = qs[0][1] - (cos_lb + sin_lb) / 2
    if not ok or not (y_ub < 0) or qs[0][:2] != (Fraction(1, 2), Fraction(1, 2)):
        fail('D: I33 check failed')
    print('D: I33 as documented (theta ignored) is admissible (%s); honouring theta=1/2 rad puts a vertex at '
          'y <= %s < 0 (cos>=%s, sin>=%s)' % (info, y_ub, cos_lb, sin_lb))
    try:
        load_candidate(raw)
        strict = 'accepted'
        fail('D: strict guard (reject policy) accepted I33')
    except InputError as exc:
        strict = 'rejected: ' + str(exc)
    L3, q3, rep = load_candidate(raw, unknown_square_keys='report')
    if rep['unknown_square_members'] != {'0': ['theta']}:
        fail('D: report policy did not list theta')
    return {'documented_reading': info, 'theta_reading_vertex_y_upper_bound': str(y_ub),
            'strict_reject_policy': strict, 'strict_report_policy': rep['unknown_square_members']}


def part_e():
    grid = [(Fraction(2 * (k % 5) + 1, 2), Fraction(2 * (k // 5) + 1, 2), Fraction(1), Fraction(0))
            for k in range(17)]
    out = {}
    for name in ('I34_unicode_digit.json', 'I35_leading_zero.json'):
        raw = (CONTROLS / name).read_bytes()
        L, qs = tuple_from(json.loads(raw))
        s = json.loads(raw)['squares'][0]['x']
        if L != 5 or qs != grid or own_digit_value(s) != Fraction(1, 2):
            fail('E: %s does not parse to the canonical grid' % name)
        try:
            load_candidate(raw)
            fail('E: strict guard accepted %s' % name)
            strict = 'accepted'
        except InputError as exc:
            strict = 'rejected: ' + str(exc)
        lz = 'n/a'
        if name.startswith('I35'):
            L4, q4, _ = load_candidate(raw, leading_zeros=True)
            lz = 'accepted with leading_zeros=True, same tuple' if (L4, q4) == (L, qs) else 'MISMATCH'
            if lz == 'MISMATCH':
                fail('E: leading-zero option changes the tuple')
        out[name] = {'x0_string': s, 'x0_value': str(own_digit_value(s)), 'tuple_equals_grid': True,
                     'strict': strict, 'leading_zero_option': lz}
        print('E: %s: x0=%r reads as %s; tuple = canonical 5x5-grid tuple; strict: %s'
              % (name, s, own_digit_value(s), strict[:45]))
    return out


def all_files():
    return sorted(p for p in CONTROLS.glob('*.json') if p.name != 'EXPECTED.json') + sorted(OWN.glob('D*.json'))


def part_f():
    members, nonmembers = [], {}
    for p in all_files():
        raw = p.read_bytes()
        try:
            L, qs, rep = load_candidate(raw)
        except InputError as exc:
            nonmembers[p.name] = str(exc)[:80]
            continue
        members.append(p.name)
        # On C the prototype-model parse must coincide with the strict parse.
        try:
            d0 = json.loads(raw)
            if d0 != json.loads(raw.decode('utf-8')):
                fail('F: %s encoding detection differs from UTF-8' % p.name)
            L0, q0 = tuple_from(d0)
        except Exception as exc:                  # noqa: BLE001
            fail('F: prototype model rejects C-member %s: %r' % (p.name, exc))
            continue
        if (L0, q0) != (L, qs):
            fail('F: parse mismatch on C-member %s' % p.name)
    print('F: %d files in C (prototype-model parse = strict parse on every one); %d outside C'
          % (len(members), len(nonmembers)))
    return {'members': members, 'nonmembers': nonmembers}


def run(prog, path, flag):
    cmd = [PY, str(prog), str(path)] + (['--require-improvement'] if flag else [])
    r = subprocess.run(cmd, capture_output=True, text=True)
    try:
        out = json.loads(r.stdout)
    except ValueError:
        out = None
    return r.returncode, out


def has_repeated_name(raw):
    def hook(pairs):
        names = [k for k, _ in pairs]
        if len(set(names)) != len(names):
            raise KeyError('repeated')
        return dict(pairs)
    try:
        json.loads(raw, object_pairs_hook=hook)
    except KeyError:
        return True
    except (ValueError, RecursionError):
        return False
    return False


def has_nonascii_numeral(raw):
    """True if a numeral position holds a prototype-grammar string with a non-ASCII digit."""
    try:
        d = json.loads(raw)
        vals = [d['L']] + [r[k] for r in d['squares'] for k in ('x', 'y', 'cos', 'sin')]
    except Exception:                               # noqa: BLE001 (structure invalid: no numeral reached)
        return False
    return any(isinstance(v, str) and re.fullmatch(PROTO_RE, v) and not v.isascii() for v in vals)


def part_g(fres):
    """Predicted behaviour of the minimal patch P' against the original P (information only).

    Theorem (conservativity, proved in REPORT): if no JSON object of F repeats a name and no numeral
    reaching rational() has a non-ASCII digit, P' has P's exit code and P's output plus the single
    field 'undocumented_members'; otherwise P' never exits 0 (here: exits 2, or 1 via A8's
    RecursionError path).
    """
    orig = HERE / 'inputs' / 'producer_00050cf' / 'verify_rational_packing.py'
    patched = HERE / 'patched' / 'verify_rational_packing.py'
    rows = {}
    for p in all_files():
        raw = p.read_bytes()
        dup, nonascii = has_repeated_name(raw), has_nonascii_numeral(raw)
        for flag in (False, True):
            e0, o0 = run(orig, p, flag)
            e1, o1 = run(patched, p, flag)
            key = '%s%s' % (p.name, ' --require-improvement' if flag else '')
            rows[key] = [e0, e1, dup, nonascii]
            if dup or (nonascii and e0 in (0, 1)):
                if e1 != 2:
                    fail('G: patched program did not reject %s (exit %d)' % (key, e1))
            else:
                o1c = dict(o1) if isinstance(o1, dict) else o1
                extra = o1c.pop('undocumented_members', None) if isinstance(o1c, dict) else None
                if e0 != e1 or o0 != o1c:
                    fail('G: verdict/output changed on %s' % key)
                if isinstance(o0, dict) and o0.get('geometry') in ('PASS', 'FAIL') and extra is None:
                    fail('G: missing undocumented_members on %s' % key)
                if p.name.startswith('I33') and extra != {'top_level': [], 'squares': {'0': ['theta']}}:
                    fail('G: theta not reported on %s' % key)
    # D2 versus the V-control: same printed certificate apart from the input hash.
    _, od2 = run(orig, OWN / 'D2_dup_square_members_on_Vcontrol.json', False)
    _, ov = run(orig, HERE / 'inputs' / 'producer_00050cf' / 'control_packing_at_V.json', False)
    same = (isinstance(od2, dict) and isinstance(ov, dict) and
            {k: v for k, v in od2.items() if k != 'input_sha256'} ==
            {k: v for k, v in ov.items() if k != 'input_sha256'})
    if not same:
        fail('G: D2 output differs from V-control output beyond the input hash')
    print('G (information only): original program output on D2 equals its output on the V-control '
          'except input_sha256: %s' % same)
    lenient = sorted(k for k, (e0, e1, dp, na) in rows.items() if e0 == 0 and e1 != 0)
    changed = sorted(k for k, (e0, e1, dp, na) in rows.items() if e0 != e1)
    print('G (information only): %d runs x 2 programs match the conservativity theorem; original exits 0 '
          'where the patch exits 2 on: %s; exit codes differ only on: %d runs'
          % (len(rows), ', '.join(k.split('.json')[0] for k in lenient), len(changed)))
    return {'runs': rows, 'original_exit0_patched_not0': lenient, 'exit_code_changes': changed,
            'D2_output_equals_Vcontrol_output': same}


def main():
    res = {'python': sys.version.split()[0]}
    res['A'] = part_a()
    res['B'] = part_b()
    res['C'] = part_c()
    res['D'] = part_d()
    res['E'] = part_e()
    res['F'] = part_f()
    if '--no-subprocess' not in sys.argv:
        res['G'] = part_g(res['F'])
    res['failures'] = FAILS
    (HERE / 'results_a7.json').write_text(json.dumps(res, indent=1, sort_keys=True) + '\n')
    print('RESULT:', 'ALL CHECKS PASS' if not FAILS else '%d FAILURES' % len(FAILS))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
