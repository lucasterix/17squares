"""List all overlapping square pairs (exact) for every sign variant; report tilt classes. Exact."""
import sys, itertools
from fractions import Fraction as F
import adv_check as A
L, sq = A.load(sys.argv[1])
tilted = [i for i, q in enumerate(sq) if q[3] != 0]
summary = {}
for mask in itertools.product([1, -1], repeat=len(tilted)):
    v = list(sq)
    for sg, i in zip(mask, tilted):
        x, y, c, s = sq[i]; v[i] = (x, y, c, sg * s)
    pairs = []
    for i in range(17):
        for j in range(i + 1, 17):
            if A.overlap_point(v, i, j) is not None:
                same = (v[i][2], v[i][3]) == (v[j][2], v[j][3])
                pairs.append((i, j, 'same-signed-tilt' if same else 'different'))
    summary[mask] = pairs
m0 = tuple([1] * len(tilted))
print("file sign pattern (all + as stored = E1's signs):", summary[m0])
kinds = set(k for p in summary.values() for (_, _, k) in p)
print("kinds over all 128 masks:", kinds)
print("masks whose ONLY overlaps are between squares of different signed tilt:",
      sum(1 for p in summary.values() if all(k == 'different' for (_, _, k) in p)))
