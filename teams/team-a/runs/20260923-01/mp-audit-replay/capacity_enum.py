"""Task 7: capacity enumeration with two-chord drops (the counting step of thm:main).

Model (exactly the proof's counting step): four probe lines j = 0..3.  Each type-A square
is assigned the NONEMPTY set of lines whose probe lies in its window K_H (lem:cover
guarantees nonempty).  n_j = number of A squares whose set contains j.  Capacities:
n_j <= 3 on every line (one T chord > R plus four A chords >= H would exceed V);
n_1 <= 2 if g1 < L_J and n_2 <= 2 if g2 < L_J (two T chords > J plus three A chords).

Exhaustive enumeration: for each drop pattern (g1<L_J?, g2<L_J?) a dynamic programme over
the A squares enumerates every reachable load vector (n_0..n_3) (at most 4^4 states)
using all 15 nonempty subsets per square; the largest N_A with a reachable state is the
exact maximum.  Also: the maximum restricted to single-hit assignments, and the maximum
when at least one square hits two or more lines (multi-hits only lower it).

Admissible drop patterns: MP6 (M < L_J, g1+g2 <= 2M) forces at least one drop;
MP7 (G < L_J, g1,g2 <= G) forces both drops.  Additionally the length arithmetic of the
capacities is replayed exactly: R + 4H = V, 2J + 3H = V, and 2R + 3H < V (so without the
J-strengthening two T chords do not lower the middle capacity below 3).

Replay: /opt/homebrew/bin/python3 capacity_enum.py -> capacity_enum.json
"""
import itertools
import json
from fractions import Fraction as Fr
from pathlib import Path

HERE = Path(__file__).resolve().parent
V = Fr(11689, 2500)
H = Fr(1)
R, J = V - 4 * H, (V - 3 * H) / 2
SUBSETS = [frozenset(s) for k in range(1, 5) for s in itertools.combinations(range(4), k)]


def max_NA(caps, allowed):
    states = {(0, 0, 0, 0)}
    n = 0
    while True:
        nxt = set()
        for st in states:
            for sub in allowed:
                new = tuple(st[j] + (1 if j in sub else 0) for j in range(4))
                if all(new[j] <= caps[j] for j in range(4)):
                    nxt.add(new)
        if not nxt:
            return n, len(states)
        states = nxt
        n += 1


def max_NA_with_multihit(caps):
    """Max N_A over assignments in which at least one square hits >= 2 lines."""
    best = -1
    for sub in SUBSETS:
        if len(sub) < 2:
            continue
        first = tuple(1 if j in sub else 0 for j in range(4))
        if any(first[j] > caps[j] for j in range(4)):
            continue
        rest = tuple(caps[j] - first[j] for j in range(4))
        n, _ = max_NA(rest, SUBSETS)
        best = max(best, 1 + n)
    return best


def main():
    arith = {'R+4H==V': R + 4 * H == V, '2J+3H==V': 2 * J + 3 * H == V, '2R+3H<V': 2 * R + 3 * H < V,
             'R+3H<V (3 A chords fit beside one T)': R + 3 * H < V, 'J+R+3H<V?': J + R + 3 * H < V}
    out = {'arithmetic': {k: bool(v) for k, v in arith.items()}, 'patterns': []}
    for d1, d2 in itertools.product((False, True), repeat=2):
        caps = (3, 2 if d1 else 3, 2 if d2 else 3, 3)
        m_all, _ = max_NA(caps, SUBSETS)
        m_single, _ = max_NA(caps, [s for s in SUBSETS if len(s) == 1])
        m_multi = max_NA_with_multihit(caps)
        out['patterns'].append({'g1<L_J': d1, 'g2<L_J': d2, 'caps': caps, 'max_NA_all_assignments': m_all,
                                'max_NA_single_hit': m_single, 'max_NA_with_a_multi_hit': m_multi,
                                'admissible_MP6': d1 or d2, 'admissible_MP7': d1 and d2})
    mp6 = max(p['max_NA_all_assignments'] for p in out['patterns'] if p['admissible_MP6'])
    mp7 = max(p['max_NA_all_assignments'] for p in out['patterns'] if p['admissible_MP7'])
    multi_only_lowers = all(p['max_NA_with_a_multi_hit'] < p['max_NA_all_assignments'] for p in out['patterns'])
    out['max_NA_MP6'] = mp6
    out['max_NA_MP7'] = mp7
    out['min_T_MP6'] = 17 - mp6
    out['min_T_MP7'] = 17 - mp7
    out['multi_hits_strictly_lower_the_maximum'] = multi_only_lowers
    ok = mp6 == 11 and mp7 == 10 and multi_only_lowers and arith['R+4H==V'] and arith['2J+3H==V'] and arith['2R+3H<V']
    out['overall'] = 'PASS' if ok else 'FAIL'
    (HERE / 'capacity_enum.json').write_text(json.dumps(out, indent=1) + '\n')
    for p in out['patterns']:
        print(p['caps'], 'max', p['max_NA_all_assignments'], 'single', p['max_NA_single_hit'], 'multi', p['max_NA_with_a_multi_hit'])
    print('arith', out['arithmetic'])
    print('N_A <= ', mp6, '(MP6) ', mp7, '(MP7); OVERALL', out['overall'])


if __name__ == '__main__':
    main()
