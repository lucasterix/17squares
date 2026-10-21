#!/usr/bin/env python3
"""E1 negative control for verify-x5-repair (exact Fractions from the 60-digit decimals).
Counts E1 squares whose unsigned tilt t satisfies tan t <= tan(1/64) (near-axis in STRUCT's sense).
Uses the certified enclosure 1/64 < tan(1/64) < 1/63 (tan x < x/(1-x^2/2)... here: tan x <= x + x^3/2 for x <= 1/64)
and decides each square by comparing |min(|sin|,|cos|)/max(|sin|,|cos|)| with 1/64 and 1/63.
Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/verify-x5-repair/e1_control.py"""
import json
from fractions import Fraction as Fr
d = json.load(open("archive/legacy_workspace/candidate_data.json"))
L = Fr(d["L"])
V = Fr(11689, 2500)
near, far, undecided = [], [], []
for q in d["squares"]:
    c, s = abs(Fr(q["cos"])), abs(Fr(q["sin"]))
    r = min(c, s) / max(c, s)          # tan of the unsigned tilt
    if r <= Fr(1, 64):                  # tan t <= 1/64 < tan(1/64)  -> t < 1/64
        near.append(q["i"])
    elif r > Fr(1, 63):                 # tan t > 1/63 > tan(1/64)   -> t > 1/64
        far.append(q["i"])
    else:
        undecided.append(q["i"])
# tan(1/64) < 1/63: tan x <= x + x^3/2 for 0<=x<=1/64 (Taylor with tan''' bounded), check 1/64 + 1/(2*64^3) < 1/63
assert Fr(1, 64) + Fr(1, 2 * 64 ** 3) < Fr(1, 63)
print("L_E1 < V:", L < V, " near-axis:", near, " tilt>1/64:", far, " undecided:", undecided)
print("E1 is in the fifteen-core class:", len(near) >= 15)
