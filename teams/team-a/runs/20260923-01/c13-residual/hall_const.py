"""hall_const.py -- constant three-hole patterns of R-C: exact enumeration, adjacency types, and the
area-Hall relaxation AH(P; B) of C13_RESIDUAL.md (Theorem AH-CONST).

AH(P; B), for a constant pattern P (three hole cells H, every token fixed, so the uncovered part
of the band grid G is exactly the union of the three hole boxes) and tilt intervals B_i = [a_i,b_i]:
each T_i picks its box set Q_i = S(T_i), a king-clique of H (nonempty if b_i <= 28), and a demand:
   Q_i one box or a diagonal pair, b_i <= 28 : 603/10000 from ONE box of Q_i        (Lemma HOME)
   Q_i an orthogonal pair                   : ML-bound over [a_i,b_i] from Q_i     (Lemma LINE)
   Q_i three boxes (L-tromino)              : M-bound  over [a_i,b_i] from Q_i     (BGA-CURVE)
   b_i > 28                                 : no demand (Q_i arbitrary, possibly empty)
Every hole box supplies h^2.  AH(P;B) is FEASIBLE iff some choice satisfies Hall's condition
      sum_{i in S} demand_i <= h^2 |union_{i in S} allowed boxes_i|   for every set S of T's
(the supply-demand (transportation) criterion).  Exact Fractions throughout.

usage: python3 hall_const.py            -> enumeration summary and self-checks
"""
from fractions import Fraction as Fr
from itertools import combinations, product
from c13r_kernel import H2, HOME_THETA, curve_lb

CELLS = [(k, l) for k in range(4) for l in range(4)]

def d4_images(P):
    out = []
    for f in range(8):
        img = []
        for (k, l) in P:
            x, y = k, l
            if f & 1: x = 3 - x
            if f & 2: y = 3 - y
            if f & 4: x, y = y, x
            img.append((x, y))
        out.append(tuple(sorted(img)))
    return out

def canon(P):
    return min(d4_images(P))

def king(a, b):
    return a != b and abs(a[0] - b[0]) <= 1 and abs(a[1] - b[1]) <= 1

def orth(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1

def adj_type(P):
    """a: L-tromino; b: straight tromino; c: domino + cell diagonal to one end;
    d: domino + non-adjacent cell; H: no orthogonal adjacency (HOME class)."""
    P = list(P)
    orths = [(x, y) for x, y in combinations(P, 2) if orth(x, y)]
    if not orths:
        return 'H'
    if len(orths) == 2:
        # two orthogonal pairs sharing a cell: straight or L
        cells = set(P)
        allk = all(king(x, y) for x, y in combinations(P, 2))
        return 'a' if allk else 'b'
    x, y = orths[0]
    z = [c for c in P if c not in (x, y)][0]
    if king(z, x) or king(z, y):
        return 'c'
    return 'd'

def row_profile(P):
    return tuple(sum(1 for (k, l) in P if l == r) for r in range(4))

def col_profile(P):
    return tuple(sum(1 for (k, l) in P if k == c) for c in range(4))

def cliques(P):
    P = list(P)
    out = []
    for r in (1, 2, 3):
        for Q in combinations(P, r):
            if all(king(x, y) for x, y in combinations(Q, 2)):
                out.append(Q)
    return out

def clique_kind(Q):
    if len(Q) == 1:
        return 'single'
    if len(Q) == 2:
        return 'orth' if orth(*Q) else 'diag'
    return 'triple'

def options(P, a, b):
    """list of (demand, allowed boxes) options for one T with tilt in [a,b]."""
    a = Fr(a); b = Fr(b)
    if b > 28:
        return [(Fr(0), tuple(P))]
    ML = curve_lb('ML', a, b)
    M = curve_lb('M', a, b)
    opts = []
    for Q in cliques(P):
        kd = clique_kind(Q)
        if kd in ('single', 'diag'):
            for B in Q:
                opts.append((HOME_THETA, (B,)))
        elif kd == 'orth':
            opts.append((ML, Q))
        else:
            opts.append((M, Q))
    return opts

def hall_ok(choice):
    n = len(choice)
    for r in range(1, n + 1):
        for S in combinations(range(n), r):
            dem = sum((choice[i][0] for i in S), Fr(0))
            boxes = set()
            for i in S:
                boxes.update(choice[i][1])
            if dem > H2 * len(boxes):
                return False
    return True

def ah_feasible(P, boxes):
    """True iff AH(P; boxes) is feasible (then no exclusion); returns (feasible, witness choice)."""
    opts = [options(P, a, b) for (a, b) in boxes]
    for choice in product(*opts):
        if hall_ok(choice):
            return True, choice
    return False, None

def enumerate_patterns():
    seen = {}
    for P in combinations(CELLS, 3):
        c = canon(P)
        seen.setdefault(c, 0)
        seen[c] += 1
    return seen

if __name__ == '__main__':
    orbits = enumerate_patterns()
    assert sum(orbits.values()) == 560
    from collections import Counter
    cnt = Counter(adj_type(P) for P in orbits)
    print('orbits', len(orbits), dict(cnt))
    # consistency: adjacency type, profiles are D4-covariant (types invariant)
    for P in orbits:
        for Q in d4_images(P):
            assert adj_type(Q) == adj_type(P)
    # orthants {t_i <= 12} and {t_i <= 25/2}: exactly types c, d, H excluded; {t_i <= 28}: exactly H
    for bnd in (Fr(12), Fr(25, 2), Fr(28)):
        for P in orbits:
            f, _ = ah_feasible(P, [(Fr(89, 100), bnd)] * 4)
            want = adj_type(P) in (('c', 'd', 'H') if bnd < 28 else ('H',))
            assert (not f) == want, (P, bnd)
        print('orthant all tilts <=', bnd, ': excluded exactly for types', 'c,d,H' if bnd < 28 else 'H')
    print('HALL_CONST_ENUM PASS')
