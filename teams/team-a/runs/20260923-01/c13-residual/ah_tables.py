"""ah_tables.py -- exact consequences of Theorem AH-CONST (area-Hall relaxation of constant patterns).

1. For every one of the 77 D4-orbits of constant three-hole patterns: is the orthant
   {t_i <= 12 deg} (lower ends 0.89 deg < 1/64 rad) excluded by AH?  Expected: exactly the
   orbits of types c, d, H are excluded, types a, b are not.
2. For each type: the orthant table  (b2 >= b3 >= b4 on a grid) -> largest b1 on a 1/4-degree grid
   such that {t_1 <= b1, t_2 <= b2, t_3 <= b3, t_4 <= b4} is AH-excluded (monotone in each b_i,
   since every lower bound used is a minimum over [0.89, b_i]).
3. HOME class: every orthant with all b_i <= 28 is excluded (t1 > 28).
Writes ah_tables.json and prints AH_TABLES PASS.
"""
from fractions import Fraction as Fr
import json
from hall_const import enumerate_patterns, adj_type, ah_feasible, row_profile, col_profile

LO = Fr(89, 100)

def excluded(P, bs):
    f, _ = ah_feasible(P, [(LO, Fr(b)) for b in bs])
    return not f

def main():
    orbits = sorted(enumerate_patterns())
    res = {'orbits': []}
    for P in orbits:
        t = adj_type(P)
        ex12 = excluded(P, [12] * 4)
        ex28 = excluded(P, [28] * 4)
        res['orbits'].append({'holes': P, 'type': t, 'row_profile': row_profile(P), 'col_profile': col_profile(P),
                              'excluded_all_le_12': ex12, 'excluded_all_le_28': ex28})
        if t in ('c', 'd', 'H'):
            assert ex12, (P, t)
        else:
            assert not ex12, (P, t)
        assert ex28 == (t == 'H'), (P, t)
    # orthant tables per type (one representative per type; AH depends only on the clique structure,
    # which is identical within a type -- checked below on all orbits for a sample of corners)
    reps = {}
    for o in res['orbits']:
        reps.setdefault(o['type'], o['holes'])
    grid = [Fr(x) for x in range(1, 21)]              # 1 .. 20 step 1
    tables = {}
    for t in ('c', 'd'):
        P = reps[t]; rows = []
        for b4 in (Fr(1), Fr(4), Fr(7), Fr(10)):
            for b3 in grid:
                if b3 < b4: continue
                for b2 in grid:
                    if b2 < b3: continue
                    # largest b1 >= b2 on the 1/4 grid with orthant excluded
                    best = None
                    b1 = b2
                    while b1 <= 28:
                        if excluded(P, [b1, b2, b3, b4]):
                            best = b1; b1 += Fr(1, 4)
                        else:
                            break
                    if best is not None:
                        rows.append({'b2': str(b2), 'b3': str(b3), 'b4': str(b4), 'b1_excluded_up_to': str(best)})
        tables[t] = rows
    # clique-structure invariance within types c and d: sample corners on all orbits
    import itertools
    corners = [[Fr(12)] * 4, [Fr(25, 2), Fr(12), Fr(10), Fr(8)], [Fr(14), Fr(11), Fr(9), Fr(3)], [Fr(20), Fr(8), Fr(8), Fr(8)]]
    for o in res['orbits']:
        if o['type'] in ('c', 'd'):
            for cb in corners:
                assert excluded(o['holes'], cb) == excluded(reps[o['type']], cb)
    res['tables'] = tables
    res['representatives'] = reps
    json.dump(res, open('ah_tables.json', 'w'), indent=0, default=list)
    from collections import Counter
    print('types', dict(Counter(o['type'] for o in res['orbits'])))
    for t in tables:
        print('type', t, 'rows', len(tables[t]))
    print('AH_TABLES PASS')

if __name__ == '__main__':
    main()
