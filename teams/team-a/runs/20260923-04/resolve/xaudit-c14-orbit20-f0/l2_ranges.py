"""l2_ranges.py -- exact safe-rounded ranges for the repaired L2 wording (resolver f0).
Uses l2_count.py (own code).  Usage: python3 l2_ranges.py WITNESS_DIR ; expected: L2 RANGES OK"""
import sys
import itertools
from fractions import Fraction as Q
import l2_count as M

wd = sys.argv[1]
v1221, v0001, allneg = [], [], []
for f in M.FILES:
    w, T, C = M.read(wd + "/" + f)
    v1221.append(-M.g(C["12"], C["21"]))
    v0001.append(-M.g(C["00"], C["01"]))
    allneg += [-M.g(C[a], C[b]) for a, b in itertools.combinations(M.OCC, 2) if M.g(C[a], C[b]) < 0]
assert all(Q(127, 10000) < v < Q(133, 10000) for v in v1221)
assert all(Q(106, 10000) < v < Q(114, 10000) for v in v0001)
print("12-21 violated at all 8 by amounts in (0.0127, 0.0133): exact min", float(min(v1221)), "max", float(max(v1221)))
print("00-01 violated at all 8 by amounts in (0.0106, 0.0114): exact min", float(min(v0001)), "max", float(max(v0001)))
print("all S1 violations over the 8 witnesses:", len(allneg), "pair-instances; amounts in",
      f"({float(min(allneg)):.2e}, {float(max(allneg)):.4f})")
print("L2 RANGES OK")
