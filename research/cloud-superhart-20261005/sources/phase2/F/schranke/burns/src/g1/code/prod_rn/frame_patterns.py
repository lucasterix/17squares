"""Enumerate explicit frame patterns (occupied corners, side counts per wall) up to D4."""
import itertools
WALLS = ['B', 'R', 'T', 'L']                    # cyclic order
CORNERS = ['BR', 'TR', 'TL', 'BL']              # corner between consecutive walls: BR=(B,R), TR=(R,T), TL=(T,L), BL=(L,B)
CW = {'BR': ('B', 'R'), 'TR': ('R', 'T'), 'TL': ('T', 'L'), 'BL': ('L', 'B')}

def d4_images(corners, sides):
    """corners: frozenset of corner names; sides: dict wall->count. Yields images as tuples."""
    out = []
    wi = {w: i for i, w in enumerate(WALLS)}
    def cname(w1, w2):
        for c, ws in CW.items():
            if set(ws) == {w1, w2}:
                return c
    for rot in range(4):
        for refl in (False, True):
            def mw(w):
                i = wi[w]
                if refl:
                    i = (-i) % 4
                return WALLS[(i + rot) % 4]
            cs = frozenset(cname(*[mw(w) for w in CW[c]]) for c in corners)
            sd = tuple(sides[w] for w in WALLS)
            sd2 = {mw(w): sides[w] for w in WALLS}
            out.append((tuple(sorted(cs)), tuple(sd2[w] for w in WALLS)))
    return out

def canonical(corners, sides):
    return min(d4_images(corners, sides))

def patterns(f):
    seen = set(); res = []
    for c in range(5):
        for cs in itertools.combinations(CORNERS, c):
            cs = frozenset(cs)
            cap = {w: 4 - sum(1 for k in cs if w in CW[k]) for w in WALLS}
            for sd in itertools.product(*[range(cap[w] + 1) for w in WALLS]):
                if sum(sd) + c != f:
                    continue
                sides = dict(zip(WALLS, sd))
                key = canonical(cs, sides)
                if key in seen:
                    continue
                seen.add(key); res.append(key)
    return res

if __name__ == '__main__':
    import sys
    for f in map(int, sys.argv[1:]):
        P = patterns(f)
        from collections import Counter
        print('f', f, 'patterns', len(P), 'by corners', sorted(Counter(len(p[0]) for p in P).items()))
