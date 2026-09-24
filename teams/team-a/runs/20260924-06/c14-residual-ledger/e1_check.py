"""e1_check.py -- negative control for the C14 ledger (own code, exact Fractions).

E1 (archive/legacy_workspace/candidate_data.json, 60-digit decimals read as exact rationals) is an actual packing at
U < V. C14 is the class with EXACTLY three unsigned tilts > 1/64. For each square, r = min(|cos|,|sin|)/max(|cos|,|sin|)
= tan(t) with t the unsigned tilt in [0, pi/4]. Since 1/64 < tan(1/64) < x + x^3/3 + x^5 (x = 1/64; the Taylor series of
tan has positive coefficients 1, 1/3, 2/15, 17/315, ... and sum_{k>=2} c_k x^(2k+1) < x^5 for x = 1/64), r <= 1/64 implies
t < 1/64 and r >= x + x^3/3 + x^5 implies t > 1/64. Usage: /opt/homebrew/bin/python3 <this file>. Expected: E1 CONTROL PASS.
"""
import json
from fractions import Fraction as F

d = json.load(open("archive/legacy_workspace/candidate_data.json"))
x = F(1, 64)
hi = x + x ** 3 / 3 + x ** 5
big = small = und = 0
for s in d["squares"]:
    c, n = abs(F(s["cos"])), abs(F(s["sin"]))
    r = min(c, n) / max(c, n)
    if r <= x:
        small += 1
    elif r >= hi:
        big += 1
    else:
        und += 1
print(f"E1: squares {len(d['squares'])}, tilts > 1/64: {big}, <= 1/64: {small}, undecided: {und}")
ok = len(d["squares"]) == 17 and und == 0 and big != 3
print("E1 CONTROL PASS (E1 is not in C14, so no C14 exclusion contains it)" if ok else "E1 CONTROL FAIL")
