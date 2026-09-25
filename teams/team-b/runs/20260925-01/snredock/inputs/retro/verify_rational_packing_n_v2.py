"""Exact admission check for n rational unit squares; no numerical tolerance.

VERSIONED n-generic copy (retro, verify_rational_packing_n_v2.py = v1 plus the rat:P/Q reference) of the master verifier
research/master/open-search-20260923/verify_rational_packing.py (sha256 f81c4eab...904a @ origin/main 5b7ff746).
Changes: --n N (default 17); --reference U (default; inputs/reference_U.json, same bytes as the original) or
q2:A,B for the threshold A + B*sqrt(2) (A, B rational, B > 0), compared exactly in Q(sqrt 2); --all-conflicts
lists every wall violation and every overlapping pair (diagnostic mode; geometry FAIL iff any exists). With
--n 17 and the default reference the printed JSON and the exit code are identical to the original
(equivalence log: controls/control_b_result_v2.json). v2 adds --reference rat:P/Q (rational threshold P/Q, exact).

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

HERE = Path(__file__).resolve().parent / 'inputs'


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


@lru_cache(maxsize=1)
def reference():
    data = json.loads((HERE/'reference_U.json').read_text())
    p = list(reversed([rational(x) for x in data['coefficients_descending']]))
    lo, hi = map(rational, data['isolating_interval'])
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


def compare_q2(L, A, B):
    """Compare rational L with A + B*sqrt(2), B > 0 rational (irrational, so never equal)."""
    if B <= 0:
        raise ValueError('q2 reference needs B > 0.')
    d = L - A
    if d < 0:
        return 'less'
    return 'less' if d*d < 2*B*B else 'greater'


def verify(data, n=17, ref=None, all_conflicts=False):
    if not isinstance(data, dict):
        raise ValueError('Candidate must be an object.')
    L = rational(data['L'])
    squares = data['squares']
    if L <= 0 or not isinstance(squares, list) or len(squares) != n:
        raise ValueError(f'Require positive L and exactly {n} squares.')
    qs = []
    for row in squares:
        q = tuple(rational(row[key]) for key in ('x', 'y', 'cos', 'sin'))
        if q[2]*q[2] + q[3]*q[3] != 1:
            raise ValueError('Each cos/sin pair must have squared norm exactly one.')
        qs.append(q)
    polygons = [vertices(q) for q in qs]
    if all_conflicts:
        return conflicts(L, qs, polygons, n)
    wall_min = None
    for i, P in enumerate(polygons):
        for k, (x, y) in enumerate(P):
            margins = (x, y, L-x, L-y)
            if min(margins) < 0:
                return {'geometry':'FAIL', 'reason':'wall violation', 'square':i,
                        'vertex':k, 'margins':list(map(str, margins))}
            wall_min = min(margins) if wall_min is None else min(wall_min, *margins)
    witnesses = []
    for i in range(n):
        for j in range(i+1, n):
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
    if ref is None:
        comparison = compare_reference(L)
        return {'geometry':'PASS', 'L':str(L), 'squares_checked':n,
                'vertices_checked':4*n, 'pairs_checked':len(witnesses),
                'minimum_wall_margin':str(wall_min),
                'comparison_to_reference_U':comparison,
                'strict_improvement_over_reference':comparison == 'less',
                'pair_witnesses':witnesses,
                'scope':'Exact rational geometry only; independent audit and master acceptance remain required. No lower bound or optimality claim.'}
    if ref[0] == 'rat':
        R = ref[1]
        comparison = 'less' if L < R else ('equal' if L == R else 'greater')
        refdesc = str(R)
    else:
        comparison = compare_q2(L, ref[0], ref[1])
        refdesc = f'{ref[0]} + ({ref[1]})*sqrt(2)'
    return {'geometry':'PASS', 'L':str(L), 'squares_checked':n,
            'vertices_checked':4*n, 'pairs_checked':len(witnesses),
            'minimum_wall_margin':str(wall_min),
            'reference':refdesc,
            'comparison_to_reference':comparison,
            'strict_improvement_over_reference':comparison == 'less',
            'pair_witnesses':witnesses,
            'scope':'Exact rational geometry only; independent audit and master acceptance remain required. No lower bound or optimality claim.'}


def conflicts(L, qs, polygons, n):
    """Diagnostic: every wall violation and every overlapping pair (exact); geometry FAIL iff any exists."""
    walls, pairs = [], []
    for i, P in enumerate(polygons):
        for k, (x, y) in enumerate(P):
            margins = (x, y, L-x, L-y)
            if min(margins) < 0:
                walls.append({'square':i, 'vertex':k, 'margins':list(map(str, margins))})
    for i in range(n):
        for j in range(i+1, n):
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
                pairs.append({'pair':[i, j], 'best_separating_gap':str(best[0])})
    return {'geometry':'FAIL' if (walls or pairs) else 'PASS', 'mode':'all-conflicts diagnostic', 'L':str(L),
            'squares_checked':n, 'wall_violations':walls, 'overlapping_pairs':pairs,
            'n_wall_violations':len(walls), 'n_overlapping_pairs':len(pairs)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('--require-improvement', action='store_true',
                        help='Also require exact L<U; feasible controls above U exit 1.')
    parser.add_argument('--n', type=int, default=17)
    parser.add_argument('--reference', default='U', help='U (default), q2:A,B meaning A + B*sqrt(2), or rat:P/Q')
    parser.add_argument('--all-conflicts', action='store_true')
    args = parser.parse_args()
    try:
        if args.reference == 'U':
            ref = None
        elif args.reference.startswith('q2:'):
            ref = tuple(rational(v) for v in args.reference[3:].split(','))
            if len(ref) != 2 or ref[1] <= 0:
                raise ValueError('q2:A,B with B > 0 required.')
        elif args.reference.startswith('rat:'):
            ref = ('rat', rational(args.reference[4:]))
        else:
            raise ValueError('Unknown reference.')
        raw = args.candidate.read_bytes()
        out = verify(json.loads(raw), n=args.n, ref=ref, all_conflicts=args.all_conflicts)
        out['input_sha256'] = hashlib.sha256(raw).hexdigest()
    except (ValueError, KeyError, TypeError, OSError, ZeroDivisionError) as exc:
        print(json.dumps({'geometry':'INPUT_REJECTED', 'error':str(exc)}, indent=2))
        return 2
    print(json.dumps(out, indent=2))
    return 0 if (out['geometry'] == 'PASS' and
                 (not args.require_improvement or out.get('strict_improvement_over_reference', False))) else 1


if __name__ == '__main__':
    sys.exit(main())
