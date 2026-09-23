#!/usr/bin/env python3
"""audit_ie_selftest.py -- self-consistency of the auditor's two transcriptions of its own
exact method (indep_exact.surely_inside [Fractions] vs surely_inside_int [integers]) on the
adversarial generators of audit_membership.py (random, tight, interior-maximum modes).
Replay: /opt/homebrew/bin/python3 audit_ie_selftest.py"""
import json, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import audit_membership as AM  # generators only (it hash-checks and loads the kernel; unused here)
import indep_exact as IE
rng = random.Random(123)
n = bad = sure = 0
for i in range(1500):
    mode = rng.choice(["random", "tight", "interior"])
    box = AM.rand_box(rng) if mode == "random" else AM.tight_box(rng)
    if mode == "interior" and box[5] - box[4] < 2:
        box = box[:5] + (min(AM.TT, box[4] + 2 ** 30),)
    for _ in range(10):
        X, Y = AM.interior_point(rng, box) if mode == "interior" else AM.near_boundary_point(rng, box)
        a = IE.surely_inside(X, Y, box, AM.S, AM.T)
        b = IE.surely_inside_int(X, Y, box, AM.S, AM.T)
        n += 1; sure += a; bad += (a != b)
res = {"cases": n, "sure": sure, "disagreements": bad, "verdict": "PASS" if bad == 0 else "FAIL"}
json.dump(res, open(os.path.join(HERE, "audit_ie_selftest_out.json"), "w"), indent=1)
print("IE-INT SELFTEST", res)
sys.exit(0 if bad == 0 else 1)
