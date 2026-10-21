"""HEURISTIC map of single-square survivors (float tests of bb_fast.single) for missing row r at a given depth.
Usage: python3 single_map.py R MAXSIZE_DENOM   (survivor boxes of weighted size <= 1/MAXSIZE_DENOM are reported)"""
import sys, math, collections
from fractions import Fraction as Fr
import bb_fast
from bb_boxes import fl, split, size, vol, ROOT2
r = int(sys.argv[1]); lim = Fr(1, int(sys.argv[2]))
stack = [ROOT2]; surv = []
while stack:
    b = stack.pop()
    s = bb_fast.single(fl(b), r)
    if s["kill"]:
        continue
    if size(b) <= lim:
        surv.append(b); continue
    stack.extend(split(b))
V = bb_fast.V
tot = sum(vol(b) for b in surv)
print("survivors", len(surv), "volume %.4f" % tot)
# histogram by unsigned tilt (deg) and by centre cell
H = collections.Counter(); X = collections.Counter(); Y = collections.Counter()
for b in surv:
    t0, t1, x0, x1, y0, y1 = fl(b)
    a = math.degrees(2 * math.atan((t0 + t1) / 2)); ut = min(a, 90 - a)
    H[int(ut // 5) * 5] += vol(b); X[round((x0 + x1) / 2, 1)] += vol(b); Y[round((y0 + y1) / 2, 1)] += vol(b)
print("vol by unsigned tilt bin:", {k: round(v, 4) for k, v in sorted(H.items())})
print("vol by x:", {k: round(v, 3) for k, v in sorted(X.items())})
print("vol by y:", {k: round(v, 3) for k, v in sorted(Y.items())})
