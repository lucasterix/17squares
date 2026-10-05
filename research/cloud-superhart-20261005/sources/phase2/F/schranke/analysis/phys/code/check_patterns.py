"""Independent enumeration of frame patterns up to D4 (boundary points with coordinates)."""
import itertools
from fractions import Fraction as F
from collections import Counter
h = F(1, 2)
pos = [(0, 0), (h, 0), (1, 0), (1, h), (1, 1), (h, 1), (0, 1), (0, h)]   # BL,B,BR,R,TR,T,TL,L
walls = {'B': [(0, 0), (h, 0), (1, 0)], 'R': [(1, 0), (1, h), (1, 1)], 'T': [(0, 1), (h, 1), (1, 1)], 'L': [(0, 0), (0, h), (0, 1)]}
syms = []
for sw in (False, True):
    for sx in (False, True):
        for sy in (False, True):
            def g(p, sw=sw, sx=sx, sy=sy):
                x, y = p
                if sw: x, y = y, x
                if sx: x = 1 - x
                if sy: y = 1 - y
                return (x, y)
            syms.append(g)
def canon(cnt):
    return min(tuple(cnt[g2] for g2 in [pos[i] for i in range(8)]) for g in syms for _ in [0]
               for cnt2 in [None]) if False else min(tuple({g(p): cnt[p] for p in pos}[q] for q in pos) for g in syms)
res = Counter(); seen = set()
corner_idx = [0, 2, 4, 6]
for cs in itertools.product((0, 1), repeat=4):
    for sd in itertools.product(range(5), repeat=4):
        cnt = {}
        for i, v in zip(corner_idx, cs): cnt[pos[i]] = v
        for i, v in zip([1, 3, 5, 7], sd): cnt[pos[i]] = v
        if any(sum(cnt[p] for p in walls[w]) > 4 for w in walls):
            continue
        k = canon(cnt)
        if k in seen: continue
        seen.add(k); res[sum(k)] += 1
print([res[f] for f in range(17)])
from frame_patterns import patterns
print([len(patterns(f)) for f in range(17)])
