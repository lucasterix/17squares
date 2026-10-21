"""Resolver fw5f1: independent enumeration of the two-hole patterns allowed by the REPAIRED HP-CLASS.
(Own code; no producer or auditor code imported.)

Repaired HP-CLASS (see REPORT.txt, Corollary H):
  C : two distinct constant cells.
  X : Lambda constant, K varies.  l1 != l2: hole j stays in row l_j with column support an interval
      [a_j,b_j]; at least one a_j < b_j.  l1 = l2: two sorted holes in one row, supports [a1,b1],
      [a2,b2] with a1 < a2 and b1 < b2, at least one moving.   Y : transpose of X.
  XY: supports {(c,l*): c in [a1,b1]} and {(k*,r): r in [a2,b2]}, a1<b1, a2<b2, and NOT
      (k* in [a1,b1] and l* in [a2,b2]).
Orbits are taken under the eight symmetries of the 4x4 cell grid acting on the unordered pair of
supports.  Locality classes (for information; they are the producer's definitions in PLACEMENT.txt,
re-implemented): cliques = nonempty sets of pairwise king-adjacent cells of S1 u S2; a clique that is
one cell or a diagonal pair is skipped; if some other clique is not inside one row or one column the
class is GLOBAL, else LINE if some clique was not skipped, else HOME.  near = some cell of S1 is
king-adjacent to (or equal to) some cell of S2.
Also: the support pair of the core-level gap witness (row-0 hole visiting columns {0,2}, row-1 hole
constant at column 3) is NOT in the repaired list, so the completeness of the list depends on the repair.
usage: /opt/homebrew/bin/python3 hp_enum.py     (expected last line: HP_ENUM PASS C 21 X/Y 154 XY 42)
"""
from itertools import combinations

MAPS = [lambda k, l: (k, l), lambda k, l: (3 - k, l), lambda k, l: (k, 3 - l), lambda k, l: (3 - k, 3 - l),
        lambda k, l: (l, k), lambda k, l: (3 - l, k), lambda k, l: (l, 3 - k), lambda k, l: (3 - l, 3 - k)]


def canon(S1, S2):
    return min(tuple(sorted((tuple(sorted(g(*c) for c in S1)), tuple(sorted(g(*c) for c in S2)))))
               for g in MAPS)


def iv(a, b):
    return range(a, b + 1)


def patterns():
    out = {'C': set(), 'X/Y': set(), 'XY': set()}
    cells = [(k, l) for k in range(4) for l in range(4)]
    for c1, c2 in combinations(cells, 2):
        out['C'].add(canon([c1], [c2]))
    ivs = [(a, b) for a in range(4) for b in range(a, 4)]
    for l1 in range(4):
        for l2 in range(4):
            for (a1, b1) in ivs:
                for (a2, b2) in ivs:
                    if a1 == b1 and a2 == b2:
                        continue                                 # K must vary
                    if l1 == l2 and not (a1 < a2 and b1 < b2):
                        continue                                 # sorted holes of one row
                    S1 = [(c, l1) for c in iv(a1, b1)]
                    S2 = [(c, l2) for c in iv(a2, b2)]
                    for T1, T2 in ((S1, S2), ([(l, k) for k, l in S1], [(l, k) for k, l in S2])):  # X and Y
                        out['X/Y'].add(canon(T1, T2))
    for ls in range(4):
        for ks in range(4):
            for (a1, b1) in ivs:
                for (a2, b2) in ivs:
                    if a1 == b1 or a2 == b2:
                        continue
                    if a1 <= ks <= b1 and a2 <= ls <= b2:
                        continue                                 # kappa reaches k* while lambda reaches l*
                    out['XY'].add(canon([(c, ls) for c in iv(a1, b1)], [(ks, r) for r in iv(a2, b2)]))
    return out


def king(u, v):
    return abs(u[0] - v[0]) <= 1 and abs(u[1] - v[1]) <= 1


def cls(S1, S2):
    U = sorted(set(S1) | set(S2))
    res = 'HOME'
    for r in range(1, 5):
        for C in combinations(U, r):
            if not all(king(u, v) for u, v in combinations(C, 2)):
                continue
            if r == 1 or (r == 2 and abs(C[0][0] - C[1][0]) == 1 and abs(C[0][1] - C[1][1]) == 1):
                continue
            if len({k for k, _ in C}) == 1 or len({l for _, l in C}) == 1:
                res = 'LINE' if res == 'HOME' else res
            else:
                return 'GLOBAL'
    return res


def main():
    out = patterns()
    for a in out:
        for b in out:
            if a < b:
                assert not (out[a] & out[b]), (a, b)                   # the three types are disjoint
    counts = {t: len(v) for t, v in out.items()}
    table = {}
    for t, v in out.items():
        for S1, S2 in v:
            key = (t, cls(S1, S2), 'near' if any(king(u, w) for u in S1 for w in S2) else 'far')
            table[key] = table.get(key, 0) + 1
    for k in sorted(table):
        print('  %-4s %-6s %-4s %3d' % (k[0], k[1], k[2], table[k]))
    gap = canon([(0, 0), (2, 0)], [(3, 1)])
    assert all(gap not in v for v in out.values())
    print('gap-witness support pair', gap, 'is absent from the repaired list')
    assert counts == {'C': 21, 'X/Y': 154, 'XY': 42}, counts
    print('HP_ENUM PASS C %d X/Y %d XY %d' % (counts['C'], counts['X/Y'], counts['XY']))


if __name__ == '__main__':
    main()
