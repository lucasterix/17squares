#!/opt/homebrew/bin/python3
"""Negative control (labelled COMPUTED; decimals of E1 read as exact rationals, trig folded exactly from the
given cos/sin decimals): E1 must lie in the complement stated by the repaired sec:complement text (class (c)).
Reads archive/legacy_workspace/candidate_data.json (input only). Replay: /opt/homebrew/bin/python3 e1_control.py"""
import json, math, itertools
from fractions import Fraction as F
dat = json.load(open("../../../../../../archive/legacy_workspace/candidate_data.json"))
L = F(dat["L"]); L0 = F(11689, 2500)
sq = [(F(q["x"]), F(q["y"]), F(q["cos"]), F(q["sin"])) for q in dat["squares"]]
w = [abs(c) + abs(s) for _, _, c, s in sq]
tilt = []
for _, _, c, s in sq:
    a = math.atan2(float(abs(s)), float(abs(c)))          # in [0, pi/2]
    tilt.append(math.degrees(min(a, math.pi / 2 - a)))
print("L < L0:", L < L0, " tilts (deg):", sorted(round(t, 3) for t in tilt))
n64 = sum(1 for t in tilt if math.radians(t) > 1 / 64)
print("tilts > 1/64 rad:", n64, "-> class (c) needs >= 4:", n64 >= 4, "; largest tilt > 7.45 deg:", max(tilt) > 7.45)
# five-chain inequality: some 5 squares with pairwise disjoint open box intervals (x or y), cost <= L
b = [1 / wi for wi in w]
mu = [(wi - 1 / wi) / 2 for wi in w]
best = None
for axis in (0, 1):
    for comb in itertools.combinations(range(17), 5):
        iv = sorted((sq[i][axis], i) for i in comb)
        ok = all(iv[j + 1][0] - iv[j][0] >= (b[iv[j][1]] + b[iv[j + 1][1]]) / 2 for j in range(4))
        if ok:
            cost = sum(b[i] for i in comb) + mu[iv[0][1]] + mu[iv[-1][1]]
            if best is None or cost < best[0]:
                best = (cost, axis, [i for _, i in iv])
print("cheapest five-chain: cost %.6f (axis %s, squares %s); cost <= L: %s" % (float(best[0]), "xy"[best[1]], best[2], best[0] <= L))
