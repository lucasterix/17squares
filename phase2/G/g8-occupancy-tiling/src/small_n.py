# small_n.py -- g8: class-blind occupancy layer for n = 8, 10 (4 x 4 tiles): exact survivor counts
# (brute force over all N-subsets of the 16 tiles against the proven forbidden family), D4 orbits by
# canonical forms, and the surviving pattern list for occ_lp.py.
import sys, os, json, math, itertools
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, 'src'))
import checkcert
from occ_driver import placements, minimal_only

def main():
    setsfile, N, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    k = 4
    d = json.load(open(setsfile)); h = Fr(d['h'])
    shapes = []
    for r in d['minimal']:
        cells = [tuple(c) for c in r['cells']]
        checkcert.check(cells, h, r['cert'])
        shapes.append(cells)
    masks = minimal_only(placements(shapes, k))
    maps = [lambda a, b: (a, b), lambda a, b: (k - 1 - a, b), lambda a, b: (a, k - 1 - b), lambda a, b: (k - 1 - a, k - 1 - b),
            lambda a, b: (b, a), lambda a, b: (k - 1 - b, a), lambda a, b: (b, k - 1 - a), lambda a, b: (k - 1 - b, k - 1 - a)]
    cells = [(a, b) for a in range(k) for b in range(k)]
    surv, orbits = [], set()
    tot = 0
    for S in itertools.combinations(cells, N):
        tot += 1
        m = 0
        for a, b in S:
            m |= 1 << (a * k + b)
        if any((m & f) == f for f in masks):
            continue
        surv.append([list(c) for c in S])
        orbits.add(min(tuple(sorted(f(a, b) for a, b in S)) for f in maps))
    res = dict(N=N, h=str(h), shapes=len(shapes), masks=len(masks), total=tot, survivors=len(surv),
               orbits_total=len({min(tuple(sorted(f(a, b) for a, b in S)) for f in maps) for S in itertools.combinations(cells, N)}),
               survivor_orbits=len(orbits), undecided=len(d['undecided']))
    json.dump(surv, open(out, 'w'))
    print(json.dumps(res))

if __name__ == '__main__':
    main()
