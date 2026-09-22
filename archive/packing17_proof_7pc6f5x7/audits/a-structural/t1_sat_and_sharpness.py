"""AUDIT a-structural, test 1.
(A) adversarial validation of the exact SAT routine,
(B) independent exact rebuild of REPORT S6 sharpness construction at L = 4 + sqrt2/2,
(C) exact counterexample to REPORT Lemma 1 (S2) INSIDE that very construction.
Exit code 0 only if every assertion holds AND coverage is complete.
"""
import sys
from fractions import Fraction as F
from exact_q2 import (Q2, q2, R2, HALF_R2, axis_square, diamond,
                      interiors_disjoint, contained_in_box, hchord_closed)

fails = []
done = 0
total = 0


def check(name, got, want):
    global done, total
    total += 1
    if got == want:
        done += 1
        print(f"  PASS  {name}: {got}")
    else:
        fails.append(name)
        print(f"  FAIL  {name}: got {got} want {want}")


print("=" * 72)
print("(A) ADVERSARIAL VALIDATION OF THE EXACT SAT ROUTINE (interiors_disjoint)")
print("=" * 72)
U = axis_square(0, 0)
check("identical unit squares -> interiors NOT disjoint",
      interiors_disjoint(U, axis_square(0, 0)), False)
check("exact edge contact (share x=1)          -> disjoint",
      interiors_disjoint(U, axis_square(1, 0)), True)
check("exact vertex contact (corner (1,1))     -> disjoint",
      interiors_disjoint(U, axis_square(1, 1)), True)
check("overlap 1/1000                          -> NOT disjoint",
      interiors_disjoint(U, axis_square(F(999, 1000), 0)), False)
check("gap 1/1000                              -> disjoint",
      interiors_disjoint(U, axis_square(F(1001, 1000), 0)), True)
# 45-degree squares
D0 = diamond(0, 0, HALF_R2)                      # unit square, tilt 45
check("two 45-deg squares exact edge contact   -> disjoint",
      interiors_disjoint(D0, diamond(R2, 0, HALF_R2)), True)
check("two 45-deg squares overlap 1/1000       -> NOT disjoint",
      interiors_disjoint(D0, diamond(R2 - q2(F(1, 1000)), 0, HALF_R2)), False)
check("45-deg vs axis: vertex-touch at x=sqrt2/2 -> disjoint",
      interiors_disjoint(D0, axis_square(HALF_R2, F(-1, 2))), True)
# the test whose EXPECTATION the report says it had wrong:
check("45-deg vs [7/10,17/10]x[-1/2,1/2] -> NOT disjoint (report's corrected expectation)",
      interiors_disjoint(D0, axis_square(F(7, 10), F(-1, 2))), False)
# one where only ONE axis separates
check("only-one-separating-axis case           -> disjoint",
      interiors_disjoint(D0, axis_square(HALF_R2, F(-1, 4))), True)
# sanity: a square strictly inside another convex set must NOT be disjoint
check("nested (should overlap)                 -> NOT disjoint",
      interiors_disjoint(U, axis_square(F(1, 4), F(1, 4), F(1, 2))), False)

print()
print("=" * 72)
print("(B) EXACT REBUILD OF REPORT S6:  L = 4 + sqrt2/2, 16 axis-parallel + 1 tilted")
print("=" * 72)
g = HALF_R2                       # sqrt2/2
L = q2(4) + g
offs = [q2(0), q2(1) + g, q2(2) + g, q2(3) + g]
squares = []
labels = []
for X in offs:
    for Y in offs:
        squares.append(axis_square(X, Y))
        labels.append(f"axis({X.approx():.6f},{Y.approx():.6f})")
c = q2(1) + Q2(0, F(1, 4))        # 1 + g/2
Qstar = diamond(c, c, g)
squares.append(Qstar)
labels.append("tilt45")
total += 1
if len(squares) == 17:
    done += 1
    print(f"  PASS  count = 17 squares, 16 axis-parallel + 1 at 45 deg")
else:
    fails.append("count")
    print("  FAIL  count")

# side lengths exactly 1
bad = 0
for P in squares:
    n = len(P)
    for i in range(n):
        dx = P[(i + 1) % n][0] - P[i][0]
        dy = P[(i + 1) % n][1] - P[i][1]
        if not (dx * dx + dy * dy == q2(1)):
            bad += 1
check("all 68 edges have length exactly 1 (unit squares)", bad, 0)

nc = sum(0 if contained_in_box(P, L) else 1 for P in squares)
check("all 17 contained in [0,L]^2 exactly", nc, 0)

npairs = 0
overl = []
for i in range(17):
    for j in range(i + 1, 17):
        npairs += 1
        if not interiors_disjoint(squares[i], squares[j]):
            overl.append((labels[i], labels[j]))
check("pair count", npairs, 136)
check("overlapping pairs among all 136 (exact)", len(overl), 0)
print(f"        L = 4+sqrt2/2 = {L.approx()}")
print("        => s_17 <= 4 + sqrt2/2 CONFIRMED, and the packing HAS 16 axis-parallel")
print("        => REPORT Theorem A SHARPNESS at the upper endpoint: CONFIRMED")

print()
print("=" * 72)
print("(C) COUNTEREXAMPLE TO REPORT LEMMA 1 (S2), INSIDE THE S6 PACKING ITSELF")
print("=" * 72)
print("  Lemma 1 as stated: 'for every horizontal line y=h, sum_i |Q_i cap {y=h}| <= L'")
for h, tag in [(q2(2) + g, "y = 2 + sqrt2/2 (shared edge-line of two rows)"),
               (q2(3) + g, "y = 3 + sqrt2/2 (shared edge-line of two rows)"),
               (q2(1) + g, "y = 1 + sqrt2/2 (edge-line, also cuts Q*)"),
               (q2(F(1, 2)), "y = 1/2 (generic interior height)")]:
    s = q2(0)
    cnt = 0
    for P in squares:
        cl = hchord_closed(P, h)
        if cl.sign() > 0:
            cnt += 1
        s = s + cl
    viol = s > L
    print(f"  h = {h.approx():.8f}  [{tag}]")
    print(f"      #squares with positive closed chord = {cnt}")
    print(f"      sum of closed chords = {s.approx():.8f}   L = {L.approx():.8f}"
          f"   -> {'VIOLATES Lemma 1' if viol else 'ok'}")

h = q2(2) + g
s = sum((hchord_closed(P, h) for P in squares), q2(0))
check("Lemma 1 VIOLATED at h = 2+sqrt2/2 (sum of closed chords = 8 > L)", s == q2(8), True)
check("  and 8 > L exactly", s > L, True)

print()
print("=" * 72)
print(f"COVERAGE: {done}/{total} assertions passed; failures: {fails if fails else 'none'}")
print("=" * 72)
if fails or done != total:
    print("RESULT: NOT VERIFIED")
    sys.exit(1)
print("RESULT: all assertions verified")
sys.exit(0)
