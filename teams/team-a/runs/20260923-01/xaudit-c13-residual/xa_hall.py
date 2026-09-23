"""xa_hall.py -- adversary's own replay of Theorem AH-CONST (area-Hall relaxation of constant
three-hole patterns in R-C).  Own code; the certified step functions of the candidate lemmas
BGA-CURVE (M), LINE (ML) and HOME (TEAM-A-R03-C14P-BGA/-PAT, adversary SOUND, not master-accepted)
are read from ../c14-hole-placement/*.json as DATA; their tan enclosures are re-checked here.

Relaxation (re-derived in the report): for a constant pattern every token is fixed, the uncovered
part of the band grid is the union of the three hole boxes, S(T) is a king-clique of hole boxes.
Demand options of one T square with tilt in [lo, b]:
   b > 28          : none;
   b <= 28, clique Q single or diagonal pair : 603/10000 inside ONE box of Q (HOME);
   orthogonal pair Q : minML[lo,b] inside Q (LINE);   triple Q : minM[lo,b] inside Q (BGA-CURVE).
A packing gives areas f(i,B) = area(T_i n B) with row sums >= demand and column sums <= h^2, so
Hall's inequality  sum_{i in S} dem_i <= h^2 |N(S)|  holds for every S for the realised choice.
Exclusion = no choice satisfies all Hall inequalities.
prints XA_HALL PASS
"""
from fractions import Fraction as Fr
from itertools import combinations, product
import json, os, math
from xk import H2, atan_bracket, PI_LO, PI_HI

HERE = os.path.dirname(os.path.abspath(__file__))
C14 = os.path.join(HERE, '..', 'c14-hole-placement')
PROD = os.path.join(HERE, '..', 'c13-residual')
HOME = Fr(603, 10000)
LO = Fr(89, 100)

def load(fn):
    D = json.load(open(os.path.join(C14, fn)))
    bins = []
    for b in D['bins']:
        assert b['status'] == 'PASS'
        a, bb = Fr(b['a_deg']), Fr(b['b_deg'])
        tl, th = Fr(b['tan_lo']), Fr(b['tan_hi'])
        # the certified tan range must contain tan of the degree bin: tan_lo <= tan a, tan_hi >= tan b
        # tl <= tan a  <=  atan_hi(tl) <= a pi_lo/180 ;  th >= tan b  <=  atan_lo(th) >= b pi_hi/180
        if a > 0:
            assert atan_bracket(tl, 60)[1] <= a * PI_LO / 180, (fn, a)
        else:
            assert tl <= 0
        assert atan_bracket(th, 60)[0] >= bb * PI_HI / 180, (fn, bb)
        bins.append((a, bb, Fr(b['theta'])))
    return bins

M_BINS = load('bga_curve.json')
ML_BINS = load('line_cert.json')
HOME_BINS = load('home_cert.json')

def curve_min(bins, lo, hi):
    """min over t in [lo,hi] of max{theta : t in [a,b]}; 0 if some t is in no bin"""
    cuts = sorted({lo, hi} | {x for (a, b, _) in bins for x in (a, b) if lo < x < hi})
    pts = cuts + [(u + v) / 2 for u, v in zip(cuts, cuts[1:])]
    best = None
    for t in pts:
        v = max([th for (a, b, th) in bins if a <= t <= b], default=Fr(0))
        best = v if best is None else min(best, v)
    return best

# HOME coverage of [0,28] with theta >= 603/10000
assert curve_min(HOME_BINS, Fr(0), Fr(28)) >= HOME

CELLS = [(k, l) for k in range(4) for l in range(4)]

def g(f, c):
    k, l = c
    if f & 1: k = 3 - k
    if f & 2: l = 3 - l
    if f & 4: k, l = l, k
    return (k, l)

def orbits():
    seen = set(); reps = []
    for P in combinations(CELLS, 3):
        key = tuple(sorted(P))
        if key in seen: continue
        orb = {tuple(sorted(g(f, c) for c in P)) for f in range(8)}
        seen |= orb
        reps.append((key, sorted(orb)))
    return reps

def king(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1])) == 1

def orth(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1

def ptype(P):
    o = [(a, b) for a, b in combinations(P, 2) if orth(a, b)]
    if len(o) == 0: return 'H'
    if len(o) == 2:
        # path of three cells: straight if collinear
        xs = {c[0] for c in P}; ys = {c[1] for c in P}
        return 'b' if (len(xs) == 1 or len(ys) == 1) else 'a'
    assert len(o) == 1
    a, b = o[0]; z = [c for c in P if c not in (a, b)][0]
    return 'c' if (king(z, a) or king(z, b)) else 'd'

def cliques(P):
    out = []
    for r in (1, 2, 3):
        for Q in combinations(P, r):
            if all(king(a, b) for a, b in combinations(Q, 2)):
                out.append(Q)
    return out

_CM = {}
def cm(name, lo, hi):
    key = (name, lo, hi)
    if key not in _CM:
        _CM[key] = curve_min(M_BINS if name == 'M' else ML_BINS, lo, hi)
    return _CM[key]

def options(P, b):
    if b > 28:
        return [(Fr(0), frozenset())]
    out = set()
    for Q in cliques(P):
        if len(Q) == 1 or (len(Q) == 2 and not orth(*Q)):
            for B in Q:
                out.add((HOME, frozenset([B])))
        elif len(Q) == 2:
            out.add((cm('ML', LO, b), frozenset(Q)))
        else:
            out.add((cm('M', LO, b), frozenset(Q)))
    return sorted(out, key=lambda o: (o[0], sorted(o[1])))

def hall(choice):
    n = len(choice)
    for r in range(1, n + 1):
        for S in combinations(range(n), r):
            dem = sum(choice[i][0] for i in S)
            nb = set()
            for i in S: nb |= choice[i][1]
            if dem > H2 * len(nb):
                return False
    return True

def feasible(P, bs):
    opts = [options(P, Fr(b)) for b in bs]
    for ch in product(*opts):
        if hall(ch):
            return True, ch
    return False, None

if __name__ == '__main__':
    R = orbits()
    assert len(R) == 77 and sum(len(o) for _, o in R) == 560
    from collections import Counter
    cnt = Counter(ptype(P) for P, _ in R)
    print('orbits 77, types', dict(cnt))
    assert cnt == Counter({'H': 40, 'd': 23, 'c': 6, 'a': 6, 'b': 2})
    for P, orb in R:
        assert all(ptype(Q) == ptype(P) for Q in orb)
    # (2) uniform orthants on every orbit (every member of the orbit, not a representative)
    for bnd in (Fr(12), Fr(25, 2), Fr(28)):
        for P, orb in R:
            t = ptype(P)
            for Q in orb:
                f, _ = feasible(Q, [bnd] * 4)
                want_ex = (t in ('c', 'd', 'H')) if bnd < 28 else (t == 'H')
                assert (not f) == want_ex, (Q, bnd)
        print('all tilts <=', bnd, ': excluded exactly for', 'c,d,H' if bnd < 28 else 'H', '(all 560 hole sets)')
    # (3) every row of the producer's tables (types c, d) re-certified on EVERY hole set of the type
    T = json.load(open(os.path.join(PROD, 'ah_tables.json')))
    n = 0
    for t in ('c', 'd'):
        members = [Q for P, orb in R if ptype(P) == t for Q in orb]
        for row in T['tables'][t]:
            bs = [Fr(row['b1_excluded_up_to']), Fr(row['b2']), Fr(row['b3']), Fr(row['b4'])]
            for Q in members:
                f, _ = feasible(Q, bs)
                assert not f, (t, row, Q)
            n += 1
    print('ah_tables rows re-certified (corner excluded on every hole set of the type):', n)
    # quoted examples
    rows = {(r['b2'], r['b3'], r['b4']): r['b1_excluded_up_to'] for r in T['tables']['c']}
    print('quoted: (12,12,7)->', rows.get(('12', '12', '7')), ' (10,7,7)->', rows.get(('10', '7', '7')),
          ' (7,7,1)->', rows.get(('7', '7', '1')), ' (4,1,1)->', rows.get(('4', '1', '1')))
    # (4) types a, b: uniform orthants not excluded (a Hall-feasible choice exists)
    for bnd in (Fr(559, 50), Fr(23, 2), Fr(12), Fr(25, 2), Fr(13)):
        for P, orb in R:
            if ptype(P) in ('a', 'b'):
                f, ch = feasible(P, [bnd] * 4)
                assert f, (P, bnd)
    print('types a, b: uniform orthants 11.18, 11.5, 12, 12.5, 13 NOT excluded (feasible choices exist)')
    ex = {}
    for t in ('a', 'b'):
        P = [P for P, _ in R if ptype(P) == t][0]
        ex[t] = (not feasible(P, [12, 9, 9, 9])[0], not feasible(P, [12, 12, 12, 6])[0])
    print('examples (12,9,9,9) / (12,12,12,6) excluded: a', ex['a'], ' b', ex['b'])
    # minima used
    print('minML[0.89,12] =', float(cm('ML', LO, Fr(12))), ' minM[0.89,12] =', float(cm('M', LO, Fr(12))),
          ' minML[0.89,12.5] =', float(cm('ML', LO, Fr(25, 2))), ' h^2 =', float(H2))
    print('XA_HALL PASS')
