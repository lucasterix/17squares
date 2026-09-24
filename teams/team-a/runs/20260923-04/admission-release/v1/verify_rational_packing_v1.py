"""Exact admission check for 17 rational unit squares; no numerical tolerance.

Team A admission release v1: the master prototype (00050cf) with repairs A7-A10.
Success is geometric verification, not master acceptance or an optimality proof.
"""
import argparse
from fractions import Fraction as F
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
RELEASE = 'team-a-admission-v1'
SQUARE_KEYS = ('x', 'y', 'cos', 'sin')
# A7c (admission-audit A7 I34/I35; resolve/admission-audit-f0): exact ASCII numeral grammar,
# at most MAX_DIGITS digits per part; the same numeral language as admit_indep_R2.py.
MAX_DIGITS = 4000
INT_BOUND = 10**MAX_DIGITS
NUMERAL = re.compile(r'(-?)(0|[1-9][0-9]*)(?:/([1-9][0-9]*))?', re.ASCII)


def rational(value):
    if type(value) is int:
        if abs(value) >= INT_BOUND:
            raise ValueError('JSON integers are limited to %d digits.' % MAX_DIGITS)
        return F(value)
    m = NUMERAL.fullmatch(value) if isinstance(value, str) else None
    if m is None:
        raise ValueError('Use JSON integers or ASCII strings -?(0|[1-9][0-9]*)(/[1-9][0-9]*)?; '
                         'floats, decimals, exponents and leading zeros are rejected.')
    sign, num, den = m.groups()
    if len(num) > MAX_DIGITS or (den is not None and len(den) > MAX_DIGITS):
        raise ValueError('Numerators and denominators are limited to %d digits.' % MAX_DIGITS)
    n, d = int(num), (int(den) if den is not None else 1)
    return F(-n if sign else n, d)


def unique_members(pairs):
    # A7a (admission-audit A7 I30/I31; resolve/admission-audit-f0 R1): a repeated decoded
    # member name in any object at any depth is rejected, so the file denotes one tuple.
    names = [name for name, _ in pairs]
    if len(set(names)) != len(names):
        raise ValueError('Repeated member names in one JSON object are rejected.')
    return dict(pairs)


def reject_token(token):
    # A7a strict JSON (resolve/admission-audit-f0 strict_guard C3; same as admit_indep_R2.py):
    # JSON floats, exponents, NaN and Infinity are rejected anywhere in the file.
    raise ValueError('JSON non-integer number or constant %r is rejected.' % token[:40])


def load_candidate(raw):
    """Strict JSON: UTF-8 without BOM, unique member names, no JSON floats or constants."""
    text = raw.decode('utf-8')
    return json.loads(text, object_pairs_hook=unique_members,
                      parse_float=reject_token, parse_constant=reject_token)


def trim(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def evaluate(p, x):
    out = F(0)
    for c in reversed(p):
        out = out*x + c
    return out


def remainder(p, q):
    p = trim(p)
    if not q:
        raise ValueError('Zero polynomial divisor.')
    while len(p) >= len(q):
        shift = len(p)-len(q)
        scale = p[-1]/q[-1]
        for j, c in enumerate(q):
            p[j+shift] -= scale*c
        p = trim(p)
    return p


def sturm(p):
    p = trim(list(map(F, p)))
    if len(p) < 2:
        raise ValueError('Reference polynomial must be nonconstant.')
    sequence = [p, [i*p[i] for i in range(1, len(p))]]
    while True:
        r = [-x for x in remainder(sequence[-2], sequence[-1])]
        if not r:
            break
        # Positive normalization preserves every sign in the Sturm sequence.
        r = [x/abs(r[-1]) for x in r]
        sequence.append(r)
    return sequence


def variations(sequence, x):
    signs = []
    for p in sequence:
        y = evaluate(p, x)
        if y:
            signs.append(1 if y > 0 else -1)
    return sum(a != b for a, b in zip(signs, signs[1:]))


# A9 (admission-audit A9; resolve/admission-audit-f2 repair R*): U is EMBEDDED, never taken from
# a file beside the program. U is the unique root, in the open interval below, of the archived
# degree-18 polynomial PL_c of archive/legacy_workspace/root_exact3.py (sha256 e09308b6...); these
# are exactly the contents of master reference_U.json at 00050cf. The digest of the canonical text
# {"coefficients_descending":[...],"isolating_interval":[...]} (compact JSON) is pinned and printed.
PINNED_COEFFICIENTS_DESC = (
    4775, -190430, 3501307, -39318012, 300416928, -1640654808, 6502333062,
    -18310153596, 32970034584, -18522084588, -93528282146, 350268230564,
    -662986732745, 808819596154, -660388959899, 358189195800, -126167814419,
    26662976550, -2631254953)
PINNED_INTERVAL = ('9351/2000', '11689/2500')
PINNED_U_DEFINITION_SHA256 = 'f719157810f2b09aaa462dc6b5cebe623538eaaa27a96e00d59f95dc2c7a5eae'
PINNED_REFERENCE_FILE_SHA256 = '5442c89227944035f707f2ef763840ab898d64401289fade4b9397d4d817fa47'


def u_definition_sha256():
    canonical = json.dumps({'coefficients_descending': list(PINNED_COEFFICIENTS_DESC),
                            'isolating_interval': list(PINNED_INTERVAL)}, separators=(',', ':'))
    return hashlib.sha256(canonical.encode('ascii')).hexdigest()


def sibling_reference_status():
    """An optional reference_U.json beside the program must be the pinned file; never used."""
    sibling = HERE/'reference_U.json'
    if not sibling.exists():
        return 'absent (embedded reference used)'
    raw = sibling.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PINNED_REFERENCE_FILE_SHA256:
        raise ValueError('reference_U.json beside the program is not the pinned reference U.')
    data = json.loads(raw)
    if ([rational(x) for x in data['coefficients_descending']] != list(PINNED_COEFFICIENTS_DESC)
            or [rational(x) for x in data['isolating_interval']] != [rational(x) for x in PINNED_INTERVAL]):
        raise ValueError('reference_U.json beside the program is not the pinned reference U.')
    return 'present and identical to the pinned file (not used for the verdict)'


def reference_identity():
    """Printed with every verdict, so the output itself names the reference used."""
    reference()
    return {'name': 'U (E1 side): unique root of the embedded degree-18 polynomial in the open interval',
            'coefficients_descending': list(PINNED_COEFFICIENTS_DESC),
            'isolating_interval': list(PINNED_INTERVAL),
            'U_definition_sha256': u_definition_sha256(),
            'pinned_reference_file_sha256': PINNED_REFERENCE_FILE_SHA256,
            'sibling_reference_file': sibling_reference_status()}


@lru_cache(maxsize=1)
def reference():
    if u_definition_sha256() != PINNED_U_DEFINITION_SHA256:
        raise ValueError('Embedded U definition does not match its pinned digest.')
    sibling_reference_status()
    p = list(reversed([F(c) for c in PINNED_COEFFICIENTS_DESC]))
    lo, hi = map(rational, PINNED_INTERVAL)
    seq = sturm(p)
    if not lo < hi or not evaluate(p, lo) or not evaluate(p, hi):
        raise ValueError('Invalid isolating interval endpoints.')
    if variations(seq, lo)-variations(seq, hi) != 1:
        raise ValueError('Reference interval does not contain exactly one root.')
    return p, seq, lo, hi


def compare_reference(L):
    """Compare a rational L with the single root U, without decimal rounding."""
    p, seq, lo, hi = reference()
    if L <= lo:
        return 'less'
    if L >= hi:
        return 'greater'
    if evaluate(p, L) == 0:
        return 'equal'
    roots_to_L = variations(seq, lo)-variations(seq, L)
    if roots_to_L not in (0, 1):
        raise ValueError('Unexpected root count inside the reference interval.')
    return 'greater' if roots_to_L else 'less'


def vertices(q):
    x, y, c, s = q
    return [(x+(a*c-b*s)/2, y+(a*s+b*c)/2)
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def verify(data):
    if not isinstance(data, dict):
        raise ValueError('Candidate must be an object.')
    L = rational(data['L'])
    squares = data['squares']
    if L <= 0 or not isinstance(squares, list) or len(squares) != 17:
        raise ValueError('Require positive L and exactly 17 squares.')
    qs = []
    for row in squares:
        # A7b (admission-audit A7 I33; resolve/admission-audit-f0 strict_guard C5, -f3 variant R):
        # each square is an object with exactly the members x, y, cos, sin; others are rejected.
        if not isinstance(row, dict) or set(row) != set(SQUARE_KEYS):
            raise ValueError('Each square must be an object with exactly the members x, y, cos, sin.')
        q = tuple(rational(row[key]) for key in ('x', 'y', 'cos', 'sin'))
        if q[2]*q[2] + q[3]*q[3] != 1:
            raise ValueError('Each cos/sin pair must have squared norm exactly one.')
        qs.append(q)
    polygons = [vertices(q) for q in qs]
    wall_min = None
    for i, P in enumerate(polygons):
        for k, (x, y) in enumerate(P):
            margins = (x, y, L-x, L-y)
            if min(margins) < 0:
                return {'geometry':'FAIL', 'reason':'wall violation', 'square':i,
                        'vertex':k, 'margins':list(map(str, margins))}
            wall_min = min(margins) if wall_min is None else min(wall_min, *margins)
    witnesses = []
    for i in range(17):
        for j in range(i+1, 17):
            best = None
            for owner in (i, j):
                c, s = qs[owner][2:]
                for axis, (nx, ny) in enumerate(((c, s), (-s, c))):
                    a = [nx*x+ny*y for x, y in polygons[i]]
                    b = [nx*x+ny*y for x, y in polygons[j]]
                    gap = max(min(b)-max(a), min(a)-max(b))
                    if best is None or gap > best[0]:
                        best = (gap, owner, axis)
            if best[0] < 0:
                return {'geometry':'FAIL', 'reason':'interior overlap',
                        'pair':[i, j], 'best_separating_gap':str(best[0])}
            witnesses.append({'pair':[i, j], 'axis_owner':best[1],
                              'axis_index':best[2], 'gap':str(best[0])})
    comparison = compare_reference(L)
    return {'geometry':'PASS', 'L':str(L), 'squares_checked':17,
            'vertices_checked':68, 'pairs_checked':len(witnesses),
            'minimum_wall_margin':str(wall_min),
            'comparison_to_reference_U':comparison,
            'strict_improvement_over_reference':comparison == 'less',
            'pair_witnesses':witnesses,
            'scope':'Exact rational geometry only; independent audit and master acceptance remain required. No lower bound or optimality claim.'}


def digit_limit(n=None):
    """Get (n None) or set Python's int/str digit limit; a no-op before Python 3.11."""
    if not hasattr(sys, 'set_int_max_str_digits'):
        return 0
    if n is not None:
        sys.set_int_max_str_digits(n)
    return sys.get_int_max_str_digits()


def main():
    # A8/S1 (resolve/admission-audit-f1 R2): no -h/--help action and no option abbreviations,
    # so no argv string can make argparse exit 0 without a verification.
    parser = argparse.ArgumentParser(description=__doc__, add_help=False, allow_abbrev=False)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('--require-improvement', action='store_true',
                        help='Also require exact L<U; feasible controls above U exit 1.')
    args = parser.parse_args()
    # A8 (admission-audit A8; resolve/admission-audit-f1 R1 and O2): any exception before a verdict
    # is exit 2; the verdict is decided and serialized before anything is printed. Parsing runs
    # under the interpreter's default digit limit, geometry and output with the limit lifted, so
    # long exact gaps never turn a verdict into exit 2.
    saved_limit = digit_limit()
    try:
        digit_limit(getattr(sys.int_info, 'default_max_str_digits', 0))
        identity = reference_identity()   # A9: wrong reference configuration -> exit 2 first
        raw = args.candidate.read_bytes()
        data = load_candidate(raw)        # A7a: strict JSON
        digit_limit(0)
        out = verify(data)
        out['input_sha256'] = hashlib.sha256(raw).hexdigest()
        out['undocumented_top_level_members'] = sorted(k for k in data if k not in ('L', 'squares'))
        out['reference_U'] = identity     # A9: the output names the reference and its digest
        out['U_definition_sha256'] = identity['U_definition_sha256']
        out['program_sha256'] = hashlib.sha256(Path(__file__).resolve().read_bytes()).hexdigest()
        out['release'] = RELEASE
        text = json.dumps(out, indent=2)
        code = 0 if (out['geometry'] == 'PASS' and
                     (not args.require_improvement or out['strict_improvement_over_reference'])) else 1
    except Exception as exc:
        kind = ('INPUT_REJECTED' if isinstance(exc, (ValueError, KeyError, TypeError, OSError,
                                                     ZeroDivisionError, RecursionError))
                else 'NO_VERDICT')
        try:
            print(json.dumps({'geometry': kind, 'error_type': type(exc).__name__,
                              'error': str(exc)[:1000], 'release': RELEASE}, indent=2))
        except Exception:
            pass
        return 2
    finally:
        digit_limit(saved_limit)
    try:
        print(text)
    except Exception:
        return 2
    return code


if __name__ == '__main__':
    sys.exit(main())
