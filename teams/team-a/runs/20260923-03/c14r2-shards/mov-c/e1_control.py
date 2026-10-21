"""e1_control.py -- negative control (exact rationals): E1 lies outside C14.
C14 requires EXACTLY three unsigned tilts in (1/64, pi/4].  For each square of E1
(archive/legacy_workspace/candidate_data.json, 60-digit decimals read as exact rationals)
the unsigned tilt t in [0, pi/4] satisfies sin t = min(|sin th|, |cos th|).  Since
sin(1/64) <= 1/64 and sin(1/64) >= 1/64 - (1/64)^3/6, we classify
  t > 1/64  if min(|s|,|c|) > 1/64 + 1e-40 (decimal error allowance),
  t <= 1/64 if min(|s|,|c|) < 1/64 - (1/64)^3/6 - 1e-40,
and fail on anything in between.  The same list of rotations is used at L = V (Team B's
rational packing at V is not re-read here; the tilt count of E1 does not depend on L)."""
import json, os
from fractions import Fraction as F
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 6)
d = json.load(open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")))
eps = F(1, 10 ** 40); t = F(1, 64); lo = t - t ** 3 / 6
big = small = 0
for sq in d["squares"]:
    m = min(abs(F(sq["sin"])), abs(F(sq["cos"])))
    if m > t + eps: big += 1
    elif m < lo - eps: small += 1
    else: raise SystemExit("undecided square %s" % sq["i"])
print("E1 squares:", len(d["squares"]), "tilts > 1/64:", big, "tilts <= 1/64:", small)
assert big != 3
print("E1 CONTROL PASS: E1 is not in C14 (needs exactly three tilts > 1/64)")
