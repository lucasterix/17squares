"""xa_e1.py -- auditor's own E1 negative control.  E1 (archive/legacy_workspace/candidate_data.json, 60-digit decimals
read as exact rationals, L = U < V) and Team B's exact rational packing at L = V (git show
49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json, passed on stdin) are actual packings.
Exact count of squares with unsigned tilt > 1/64 (min(|cos|,|sin|) = sin t > 1/64 implies t > 1/64) and of squares
with tilt <= 1/64 (min(|cos|,|sin|) <= sin(1/64) is implied by min <= 1/64 - 1/64^3/6 + margin; we use the
sufficient test min(|c|,|s|) <= 1/65 < sin(1/64)).  K needs 14 squares of tilt <= 1/64 and at least two above;
the corollary concerns packings with EXACTLY three above.  Prints 'XA E1 PASS'."""
import json, sys, os
from fractions import Fraction as Fr
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.normpath(os.path.join(here, "..", "..", "..", "..", ".."))
V = Fr(11689, 2500)


def census(sqs, exact_unit):
    big = small = amb = 0
    for q in sqs:
        c, s = Fr(q["cos"]), Fr(q["sin"])
        if exact_unit:
            assert c * c + s * s == 1
        else:
            assert abs(c * c + s * s - 1) < Fr(1, 10 ** 50)
        m = min(abs(c), abs(s))
        if m > Fr(1, 64) + Fr(1, 10 ** 40):
            big += 1
        elif m <= Fr(1, 65):
            small += 1
        else:
            amb += 1
    return big, small, amb


d = json.load(open(os.path.join(root, "archive", "legacy_workspace", "candidate_data.json")))
L = Fr(d["L"]); assert L < V and len(d["squares"]) == 17
b, sm, a = census(d["squares"], False)
print("E1 (L = %.14f < V): tilt > 1/64: %d, tilt <= 1/64: %d, undecided: %d" % (float(L), b, sm, a))
assert b > 3 and sm < 14
e = json.load(sys.stdin)
assert Fr(e["L"]) == V and len(e["squares"]) == 17
b2, sm2, a2 = census(e["squares"], True)
print("Team B rational E1 at L = V: tilt > 1/64: %d, tilt <= 1/64: %d, undecided: %d" % (b2, sm2, a2))
assert b2 > 3 and sm2 < 14
print("E1 has %d > 3 tilts above 1/64 and only %d near-axis squares (K needs 14): E1 is not in C14 and"
      " contains no element of K; SI20FD does not exclude it." % (b, sm))
print("XA E1 PASS")
