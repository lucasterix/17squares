#!/usr/bin/env python3
"""COMPARISON ONLY (not evidence): producer Sturm routines versus admit_indep.

Team A 20260923-03 admission-audit.  Imports the producer module from
producer_copy/ (verbatim `git show 00050cf:` extraction) purely to compare its
outputs with this worker's independent comparator on a battery of rationals.
Run from this directory:  /opt/homebrew/bin/python3 compare_producer_sturm.py
"""
import random
import sys
import os
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "producer_copy"))
import verify_rational_packing as P      # noqa: E402  (producer copy, comparison only)
import admit_indep as A                  # noqa: E402

mine = A.reference_U()
p, seq, lo, hi = P.reference()
# 1. elementwise positive proportionality of the two Sturm sequences
prop = len(seq) == len(mine.chain)
for a, b in zip(seq, mine.chain):
    if len(a) != len(b):
        prop = False
        break
    ratio = F(a[-1]) / b[-1]
    prop = prop and ratio > 0 and all(F(x) == ratio * y for x, y in zip(a, b))
print("sequences elementwise positive multiples:", prop, "(lengths %d/%d)" % (len(seq), len(mine.chain)))
# 2. comparisons on a battery of rationals
pts = [lo, hi, lo - 1, hi + 1, F(73, 16), F(46755301, 10 ** 7), F(467553, 10 ** 5)]
a, b = mine.lo, mine.hi
for _ in range(150):
    m = (a + b) / 2
    pts.append(m)
    if mine.compare(m) == "less":
        a = m
    else:
        b = m
rng = random.Random(7)
for _ in range(300):
    den = rng.choice([10 ** k for k in range(1, 40)] + [rng.randint(1, 10 ** 12)])
    pts.append(lo + (hi - lo) * F(rng.randint(0, den), den))
mism = [x for x in pts if P.compare_reference(x) != mine.compare(x)]
print("battery: %d rationals, %d disagreements" % (len(pts), len(mism)))
# 3. zero-sign situation in the producer's routine (toy polynomial x^3-3x, p'(1)=0)
s = P.sturm([0, -3, 0, 1])
print("producer toy x^3-3x: roots in (1/2,2) =", P.variations(s, F(1, 2)) - P.variations(s, F(2)),
      "; in (1/2,1) =", P.variations(s, F(1, 2)) - P.variations(s, F(1)),
      "; in (-1/2,1/2) =", P.variations(s, F(-1, 2)) - P.variations(s, F(1, 2)))
sys.exit(0 if prop and not mism else 1)
