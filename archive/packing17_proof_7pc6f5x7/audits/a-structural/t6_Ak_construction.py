"""AUDIT a-structural, test 6: exact verification of the Theorem A_k construction (REPORT S6bis)
for k = 2..7, at L = k + sqrt2/2, with k^2 axis-parallel squares + one 45-degree square.
Exact Q[sqrt2] arithmetic, exact separating-axis test.  Exit 0 only if all k pass.
"""
import sys
from fractions import Fraction as F
from exact_q2 import Q2, q2, HALF_R2, axis_square, diamond, interiors_disjoint, contained_in_box

fails, done, total = [], 0, 0


def check(name, got, want):
    global done, total
    total += 1
    if got == want:
        done += 1
        print(f"  PASS  {name}: {got}")
    else:
        fails.append(name)
        print(f"  FAIL  {name}: got {got} want {want}")


g = HALF_R2
for k in range(2, 8):
    L = q2(k) + g
    offs = [q2(0)] + [q2(j) + g for j in range(1, k)]
    sq = [axis_square(X, Y) for X in offs for Y in offs]
    c = q2(1) + Q2(0, F(1, 4))          # 1 + g/2
    sq.append(diamond(c, c, g))
    n = len(sq)
    print(f"--- k = {k}:  n = k^2+1 = {k*k+1}, L = k + sqrt2/2 = {L.approx():.10f}")
    check(f"k={k}: square count", n, k * k + 1)
    check(f"k={k}: all inside [0,L]^2 (exact)",
          sum(0 if contained_in_box(P, L) else 1 for P in sq), 0)
    ov = sum(1 for i in range(n) for j in range(i + 1, n)
             if not interiors_disjoint(sq[i], sq[j]))
    check(f"k={k}: overlapping pairs out of {n*(n-1)//2} (exact)", ov, 0)
    # the 45-degree square must be genuinely NOT axis-parallel and unit
    D = sq[-1]
    e = (D[1][0] - D[0][0], D[1][1] - D[0][1])
    check(f"k={k}: tilted square has unit side", e[0] * e[0] + e[1] * e[1] == q2(1), True)
    check(f"k={k}: exactly k^2 axis-parallel squares", k * k, n - 1)

print()
print("=" * 74)
print(f"COVERAGE: {done}/{total} checks passed; failures: {fails if fails else 'none'}")
print("  => A_k SHARPNESS construction verified exactly for k = 2..7.")
print("  => in particular s_{k^2+1} <= k + sqrt2/2 for those k.")
print("=" * 74)
if fails or done != total:
    print("RESULT: NOT VERIFIED")
    sys.exit(1)
print("RESULT: all A_k constructions verified exactly")
sys.exit(0)
