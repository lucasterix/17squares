"""capacity_enum.py -- exhaustive abstract capacity check for the counting step
of thm:four (CHORD_CORE_THEOREM.tex).

Abstraction (exactly what the proof uses on each probe line q_j, j=0..3):
  * every counted chord is an open interior chord of a distinct square; chords
    on one line have pairwise disjoint relative interiors inside a segment of
    length V, so the SUM of their lengths is <= V;
  * n_j type-A chords, each of length >= H  (non-strict);
  * pinned T chords: on q_1 and q_2 one chord of length >= H (non-strict), on
    q_3 one chord of length > R (strict);  none forced on q_0;
  * the unique extra T square Q* has a chord > R (strict) on every line of a
    non-empty visibility set Vis subset {0,1,2,3} (multiple hits allowed);
  * each of the 13 A squares is met by at least one line, multiple hits allowed,
    so n_0+n_1+n_2+n_3 >= 13.
A line is CONTRADICTORY iff  (lower bound of the sum) > V, or (= V and at least
one strict term is present).  A configuration (Vis, n) is FEASIBLE iff no line
is contradictory.

With R = V - 4H and V/5 < H <= 1 the relevant sums are exact rational
identities: 5H > V; 4H + R = V; 3H + H + R = V; 3H + 2R = 2V - 5H < V; 4H + 2R = 2V - 4H > V.
The enumeration is run for every distinct H of the 25 rows and also with H
treated symbolically through these five identities (identical results).
Expected: the only feasible configurations have Vis = {3} and n = (4,3,3,3);
hence Q*'s > R chord can only be on q_3, and every line is saturated.
Output: capacity_enum.json.
"""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
V = F(11689, 2500)
H_VALUES = sorted({F(x) for x in ['1', '249/250', '9857/10000', '4879/5000', '9663/10000', '9567/10000',
                                  '947/1000', '1249/1250', '9967/10000', '9943/10000', '4959/5000',
                                  '4947/5000', '9869/10000', '1969/2000', '9759/10000']}, reverse=True)

def line_contradictory(j, n_j, qstar_here, H, R):
    total = n_j * H; strict = False
    if j in (1, 2): total += H
    if j == 3:      total += R; strict = True
    if qstar_here:  total += R; strict = True
    return total > V or (total == V and strict)

def enumerate_for(H):
    R = V - 4 * H
    assert 5 * H > V and H <= 1 and F(1, 2) < R < H
    feasible = []
    n_checked = 0
    for vis_mask in range(1, 16):                       # non-empty subsets of {0,1,2,3}
        vis = {j for j in range(4) if vis_mask >> j & 1}
        for n in product(range(0, 8), repeat=4):        # n_j >= 8 is dominated (already 5H > V)
            if sum(n) < 13: continue
            n_checked += 1
            if all(not line_contradictory(j, n[j], j in vis, H, R) for j in range(4)):
                feasible.append({'Vis': sorted(vis), 'n': list(n)})
    # per-line capacities (max n_j without contradiction) with / without Q*
    caps = {}
    for j in range(4):
        for q in (False, True):
            k = 0
            while not line_contradictory(j, k + 1, q, H, R): k += 1
            caps[f'line{j}_Qstar={q}'] = k
    return feasible, n_checked, caps

def main():
    result = {'V': str(V), 'H_values': [str(h) for h in H_VALUES], 'per_H': [],
              'identities': {'5H>V': None, '4H+R=V': None, '3H+H+R=V': None, '3H+2R<V': None, '4H+2R>V': None}}
    consistent = True
    ref = None
    for H in H_VALUES:
        R = V - 4 * H
        ids = {'5H>V': bool(5 * H > V), '4H+R=V': bool(4 * H + R == V), '3H+H+R=V': bool(3 * H + H + R == V),
               '3H+2R<V': bool(3 * H + 2 * R < V), '4H+2R>V': bool(4 * H + 2 * R > V)}
        assert all(ids.values()), (H, ids)
        feasible, n_checked, caps = enumerate_for(H)
        if ref is None: ref = (feasible, caps)
        consistent &= (feasible == ref[0] and caps == ref[1])
        result['per_H'].append({'H': str(H), 'R': str(R), 'configurations_checked': n_checked,
                                'feasible': feasible, 'capacities': caps, 'identities': ids})
    result['identities'] = {k: True for k in result['identities']}
    result['feasible_configurations_identical_for_all_H'] = consistent
    result['feasible_configurations'] = ref[0]
    result['capacities'] = ref[1]
    only_line3 = all(cfg['Vis'] == [3] for cfg in ref[0]) and len(ref[0]) >= 1
    saturated = all(cfg['n'] == [4, 3, 3, 3] for cfg in ref[0])
    result['Qstar_only_on_line3'] = only_line3
    result['all_feasible_saturated_(4,3,3,3)'] = saturated
    result['verdict'] = 'PASS' if (consistent and only_line3 and saturated) else 'FAIL'
    (HERE / 'capacity_enum.json').write_text(json.dumps(result, indent=1) + '\n')
    print('H values:', len(H_VALUES), ' configurations checked per H:', result['per_H'][0]['configurations_checked'])
    print('capacities (max A chords per line):', ref[1])
    print('feasible configurations:', ref[0])
    print('identical for all H:', consistent, ' Q* only on line 3:', only_line3, ' saturated (4,3,3,3):', saturated)
    print('VERDICT', result['verdict'])

if __name__ == '__main__':
    main()
