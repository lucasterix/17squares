"""c2_counterexample.py -- exact evaluation of an F > D near-miss of R (found by the HEURISTIC local
search explore/fd_search2.py, started from an unresolved box of the no-pruning patch run of const11).

Configuration (exact rationals): r = 1, kappa == 1 (breaks (d, s, s)); Q1 axis-parallel (frame (1, 0))
with centre (s + 1/2, s + 1/2); Q2 with m2 = 414211459/10^9 (tilt just below 45 degrees), sigma = -1,
centre (2337800113/10^9, 2337799887/10^9).  Both fat intervals meet the missing band C_1 in both axes
(Q1's lies in [s, 2s+d]; Q2's overshoots 2s + d by about 6.9e-6, an eps-type overshoot), and
F = f1 + f2 > s + d.

What is checked (exact, fractions.Fraction):
  * both fat intervals meet the missing band C_1 in both axes (overshoots printed);
  * F - (s + d) > 0 (the configuration is in the regime F > D excluded by SC1, not by this tiling);
  * the total excess of all atoms of R (myR.py) is < 2 eta_lo, where eta = s + sqrt2/2 - 1 - gamma and
    eta_lo uses sqrt2 > 141421356/10^8.
Consequence (COMPUTED_RIGOROUS): family C's CONJECTURED C2 ("every configuration whose fat intervals
meet missing bands has total excess >= 2 eta = 0.0315") is FALSE as literally stated; the exact total
here is about 7.3e-5.  (A variant of C2 requiring the fat intervals to lie INSIDE the missing
component is not refuted by this example, since Q2 overshoots by about 6.9e-6.)  This does NOT affect Theorem J (F <= D), nor SC1; it shows that the F > D part of R is
eps-close to feasible, so SC1 (which uses the actual cores) is genuinely needed there by this route.
Replay: /opt/homebrew/bin/python3 c2_counterexample.py   (expected last line: C2 COUNTEREXAMPLE OK)
"""
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jlp as J     # noqa: E402
import myR          # noqa: E402

S, D, G = J.S, J.D, J.G
m2 = F(414211459, 10 ** 9)
q1 = ((S + F(1, 2), S + F(1, 2)), (F(1), F(0)))
q2 = ((F(2337800113, 10 ** 9), F(2337799887, 10 ** 9)), (J.c_of(m2), -J.a_of(m2)))
f1 = F(1)
f2 = J.f_of_w(J.w_of(m2))
lo, hi = S, 2 * S + D
band = (S + D, 2 * S)          # the missing band C_1 (column and row)
for j, ((x, y), f) in enumerate(((q1[0], f1), (q2[0], f2)), 1):
    for c in (x, y):
        assert c - f / 2 < band[1] and c + f / 2 > band[0]          # the fat interval meets C_1
        over = max(F(0), lo - (c - f / 2), (c + f / 2) - hi)
        print(f"Q{j}: fat interval ({float(c - f / 2):.9f}, {float(c + f / 2):.9f}); "
              f"overshoot beyond the component [s, 2s+d]: {float(over):.3e}")
excessF = f1 + f2 - (S + D)
assert excessF > 0
atoms = myR.evaluate(q1, q2, 1, (D, S, S))
bad = myR.violated(atoms)
tot = myR.total_excess(atoms)
eta_lo = S + F(141421356, 10 ** 8) / 2 - 1 - G
print("atoms:", len(atoms), "violated:", len(bad))
for b in bad:
    print("   ", b["name"][:70], float(b["excess"]))
print("total excess (exact):", tot, "=", float(tot))
print("2 eta_lo =", float(2 * eta_lo), "  F - D =", float(excessF))
assert 0 < tot < 2 * eta_lo
print("C2 COUNTEREXAMPLE OK")
