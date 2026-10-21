"""Exact enumeration of the two-hole patterns allowed by C14-TOK (Theorem HP-CLASS in PLACEMENT.txt).

A pattern is described by the two holes' trajectories on the 4x4 cell grid:
  type C : both holes constant;
  type X : K varies, Lambda constant -> each hole stays in its row and moves right (column range [a,b]);
  type Y : transpose of X;
  type XY: one hole moves along row l* (columns [a1,b1], a1<b1), the other along column k*
           (rows [a2,b2], a2<b2), never coinciding: not (k* in [a1,b1] and l* in [a2,b2]).
The support of a hole = set of cells it visits (its uncovered band region U_j lies in these boxes).
Locality class (decides which area lemma applies to every T square, see PLACEMENT.txt Sec. 5):
  HOME  : every T meets hole boxes inside one box or one diagonal pair  (constant far / diagonal)
  LINE  : every T's hole boxes lie in one row or one column
  GLOBAL: otherwise (only the global BGA bound).
A T square can meet two boxes only if they are king-adjacent (|dk|<=1,|dl|<=1): boxes two columns
apart are s+d = 1.7229 > sqrt2 apart in x.
Output: counts per type and class, D4 orbit representatives.  usage: python3 holes_classify.py"""
import itertools, json

CELLS = [(k, l) for k in range(4) for l in range(4)]
def d4(c, g):
    k, l = c
    for _ in range(g % 4):
        k, l = 3 - l, k            # rotation by 90 degrees
    if g >= 4:
        k = 3 - k                  # reflection
    return (k, l)

def king(a, b):
    return abs(a[0] - b[0]) <= 1 and abs(a[1] - b[1]) <= 1

def components_sets(sup1, sup2):
    """All possible sets of hole boxes a single T can meet (<= its king-adjacency closure):
    a T meets boxes pairwise king-adjacent (its diameter <= sqrt2 < s+d), so the set is a clique
    in the king graph restricted to sup1 u sup2."""
    U = sorted(set(sup1) | set(sup2))
    cl = []
    for r in range(1, 5):
        for S in itertools.combinations(U, r):
            if all(king(a, b) for a, b in itertools.combinations(S, 2)):
                cl.append(set(S))
    return cl

def in_diag_pair(S):
    if len(S) <= 1: return True
    if len(S) > 2: return False
    (a, b), (c, e) = sorted(S)
    return abs(a - c) == 1 and abs(b - e) == 1

def in_line(S):
    return len({k for k, l in S}) <= 1 or len({l for k, l in S}) <= 1

def near(sup1, sup2):
    """some single T square can meet a box of each support (king-adjacent boxes exist)"""
    return any(king(a, b) for a in sup1 for b in sup2)

def classify(sup1, sup2):
    cls = 'HOME'
    for S in components_sets(sup1, sup2):
        if in_diag_pair(S):
            continue
        if in_line(S):
            cls = 'LINE' if cls == 'HOME' else cls
        else:
            return 'GLOBAL'
    return cls

def canon(pattern):
    """pattern = frozenset of two supports, each a tuple of cells in motion order"""
    best = None
    for g in range(8):
        img = tuple(sorted(tuple(sorted(d4(c, g) for c in sup)) for sup in pattern))
        if best is None or img < best:
            best = img
    return best

def main():
    pats = {}
    # type C
    for a, b in itertools.combinations(CELLS, 2):
        pats[('C', canon([(a,), (b,)]))] = ([(a,), (b,)])
    # type X (rows constant): holes in rows l1<=l2, column ranges; at least one moves
    def xtraj(l, a, b): return tuple((c, l) for c in range(a, b + 1))
    ranges = [(a, b) for a in range(4) for b in range(a, 4)]
    for l1 in range(4):
        for l2 in range(l1, 4):
            for (a1, b1) in ranges:
                for (a2, b2) in ranges:
                    if a1 == b1 and a2 == b2: continue
                    if l1 == l2 and not (a1 < a2 and b1 < b2): continue
                    p = [xtraj(l1, a1, b1), xtraj(l2, a2, b2)]
                    pats[('XY-free', canon(p))] = p        # type X and (by D4) type Y
    # type XY
    for ls in range(4):
        for ks in range(4):
            for (a1, b1) in ranges:
                if a1 == b1: continue
                for (a2, b2) in ranges:
                    if a2 == b2: continue
                    if a1 <= ks <= b1 and a2 <= ls <= b2: continue
                    p = [xtraj(ls, a1, b1), tuple((ks, r) for r in range(a2, b2 + 1))]
                    pats[('XY', canon(p))] = p
    table = {}
    reps = []
    for (typ, cn), p in sorted(pats.items(), key=lambda kv: (kv[0][0], str(kv[0][1]))):
        t = {'C': 'C', 'XY-free': 'X/Y', 'XY': 'XY'}[typ]
        cls = classify(p[0], p[1])
        rel = ''
        if t == 'C':
            (a,), (b,) = p
            dk, dl = abs(a[0] - b[0]), abs(a[1] - b[1])
            rel = 'orth-adjacent' if dk + dl == 1 else ('diagonal' if dk == dl == 1 else ('same-line' if dk == 0 or dl == 0 else 'far'))
        nf = 'near' if near(p[0], p[1]) else 'far'
        key = (t, cls, nf)
        table[key] = table.get(key, 0) + 1
        reps.append(dict(type=t, cls=cls, nearfar=nf, rel=rel, supports=[list(map(list, s)) for s in p]))
    print('D4 orbits of two-hole patterns by (type, locality class):')
    for k in sorted(table):
        print('  ', k, table[k])
    nC = sum(v for (t, c, nf), v in table.items() if t == 'C')
    assert nC == 21, nC
    consts = [r for r in reps if r['type'] == 'C']
    print('constant orbits (21):')
    for r in consts:
        print('   holes', r['supports'][0][0], r['supports'][1][0], r['rel'], r['cls'], r['nearfar'])
    json.dump(dict(counts={f'{k[0]}|{k[1]}|{k[2]}': v for k, v in table.items()}, representatives=reps),
              open('holes_classify.json', 'w'), indent=0)
    print('HOLES_CLASSIFY PASS')

if __name__ == '__main__':
    main()
