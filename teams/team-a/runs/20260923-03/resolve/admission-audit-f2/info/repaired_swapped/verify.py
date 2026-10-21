"""Exact admission check for 17 rational unit squares; no numerical tolerance.

Standard-library-only prototype, awaiting independent analytic/code audit.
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


def rational(value):
    if type(value) is int:
        return F(value)
    if not isinstance(value, str) or not re.fullmatch(r'-?\d+(?:/[1-9]\d*)?', value):
        raise ValueError('Use integer or numerator/positive-denominator strings; floats are rejected.')
    return F(value)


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


# Repair A9 (Team A resolver, run 20260923-03): the reference is EMBEDDED, never taken
# from whatever file sits beside the program.  U is the unique root, in the open interval
# below, of the archived degree-18 polynomial PL_c of archive/legacy_workspace/root_exact3.py
# (sha256 e09308b6...); these are the exact contents of master reference_U.json at 00050cf.
PINNED_COEFFICIENTS_DESC = (
    4775, -190430, 3501307, -39318012, 300416928, -1640654808, 6502333062,
    -18310153596, 32970034584, -18522084588, -93528282146, 350268230564,
    -662986732745, 808819596154, -660388959899, 358189195800, -126167814419,
    26662976550, -2631254953)
PINNED_INTERVAL = ('9351/2000', '11689/2500')
PINNED_REFERENCE_FILE_SHA256 = '5442c89227944035f707f2ef763840ab898d64401289fade4b9397d4d817fa47'


def reference_identity():
    """Printed with every verdict, so the output itself names the reference used."""
    canonical = json.dumps({'coefficients_descending': list(PINNED_COEFFICIENTS_DESC),
                            'isolating_interval': list(PINNED_INTERVAL)}, separators=(',', ':'))
    return {'name': 'U (E1 side): unique root of the embedded degree-18 polynomial in the open interval',
            'coefficients_descending': list(PINNED_COEFFICIENTS_DESC),
            'isolating_interval': list(PINNED_INTERVAL),
            'canonical_sha256': hashlib.sha256(canonical.encode()).hexdigest(),
            'pinned_reference_file_sha256': PINNED_REFERENCE_FILE_SHA256,
            'sibling_reference_file': ('checked identical' if (HERE/'reference_U.json').exists()
                                       else 'absent (embedded reference used)')}


@lru_cache(maxsize=1)
def reference():
    p = list(reversed([F(c) for c in PINNED_COEFFICIENTS_DESC]))
    lo, hi = map(rational, PINNED_INTERVAL)
    sibling = HERE/'reference_U.json'
    if sibling.exists():
        # Optional sibling file: accepted only if it is byte-identical by hash AND equal to the
        # embedded constants exactly; the verdict never uses its contents.
        raw = sibling.read_bytes()
        if hashlib.sha256(raw).hexdigest() != PINNED_REFERENCE_FILE_SHA256:
            raise ValueError('reference_U.json beside the program is not the pinned reference U.')
        data = json.loads(raw)
        if ([rational(x) for x in data['coefficients_descending']] != p[::-1]
                or [rational(x) for x in data['isolating_interval']] != [lo, hi]):
            raise ValueError('reference_U.json beside the program is not the pinned reference U.')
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('--require-improvement', action='store_true',
                        help='Also require exact L<U; feasible controls above U exit 1.')
    args = parser.parse_args()
    try:
        reference()  # Repair A9: a wrong reference configuration is exit 2 before any verdict.
        raw = args.candidate.read_bytes()
        out = verify(json.loads(raw))
        out['input_sha256'] = hashlib.sha256(raw).hexdigest()
        out['reference_U'] = reference_identity()
        out['program_sha256'] = hashlib.sha256(Path(__file__).resolve().read_bytes()).hexdigest()
    except (ValueError, KeyError, TypeError, OSError, ZeroDivisionError) as exc:
        print(json.dumps({'geometry':'INPUT_REJECTED', 'error':str(exc)}, indent=2))
        return 2
    print(json.dumps(out, indent=2))
    return 0 if (out['geometry'] == 'PASS' and
                 (not args.require_improvement or out['strict_improvement_over_reference'])) else 1


if __name__ == '__main__':
    sys.exit(main())
