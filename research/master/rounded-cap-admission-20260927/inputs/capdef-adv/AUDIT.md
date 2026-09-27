# AUDIT capdef-adv -- non-author check of capdef (B-20260925-015), object at 73468a4a

The checks use my own code, `adv_capdef.py`: direct polynomial products (no interpolation), my own Sturm
routine, and F evaluated through the boundary test dist(P,Q)=1/2, with no piece selection taken from the
author.

1. **Stripcut audit: CONFIRMED.** Every item is SOUND. I derived the width step myself: from
n1.(p-u) >= cos g n2.(p-u) - sin g|p-u| >= -D sin g the width is h0 + D sin g. The constants are exact:
2(V-1)^2 = 84437721/3125000 < (26/5)^2, the slack is 23/15400, and 256(1-w^2) - (26/5)^2 = 216/625.

2. **Reduction D_cap <= F: CONFIRMED.**
   - (a) If p were in int R, a small ball would lie in int Q and in the open inscribed disk of S_p.
     Contacts are allowed.
   - (b) The foot lies in (p,q). This needs only that the long side is strictly longest, so the base
     angles are acute. Obtuseness is not used.
   - (c) h < 1 and B(0,1) is contained in R.
   - (d)-(e) |pq| >= w_R. The direction is correct.
   - The 12-gon has radius-1/2 vertices, so Q+P is inside R. That gives an upper bound, in the right
     direction, although the route was not executed.

3. **v2: CONFIRMED.**
   - t_+(h) = (1-hs)/c is exact iff s - c/2 <= h <= s + c/2, because R is contained in {y <= 1}.
   - The disk chord gives t_+(-h) >= u1 + b, a lower bound on w in the right direction.
   - F_M and 8cF_M = G check out by hand and exactly.
   - The quadratic majorant is valid for S <= c.
   - E = s(1+s)[4|a2|(c/8-a0) - a1^2], so E > 0 gives the bound strictly.
   - My D^6 E equals the author's 13 coefficients and matches direct evaluation at 5 points.
   - Sturm: E is squarefree, has 0 roots on [0,5/12], and E(0)=1/2.
   - At 8 exact main-case points both ends lie exactly on the boundary of R, and F <= F_M < 1/64.
   - The t=2/7 obstruction is reproduced exactly: F < 1/64 < Phi_A. It is a relaxation-route
     obstruction, not a square counterexample.
   - rho=y is the best single shift there: the derivative is at least 48571/23940 > 0 below y, and the
     bound decreases above y.
   - NEEDS-REPAIR (wording): "any proof must use the two ends separately" overstates. What is
     shown is that no single-shift sub-body bound works.

4. **Consumer: CONFIRMED.** The report states the missing injective charge and assumes no supply of
large-spread triangles. The 1/52 bound is labelled as unaudited.

5. **No overclaim: CONFIRMED.** There is no scalar bound, no k=7 claim and no Z-exclusion, and EXT461 is
unchanged. P1-P3 are left open, and they cover the rest of region II and region III.
   - NEEDS-REPAIR (P1 plan only): P1 contains y > 1/2, for example t=2/5, y=1971/2900. There b is
     undefined, so another piece is needed.

Resources: 2 runs of about 0.1 s wall each, CPU < 0.05 s, 1 process. Elapsed 05:46:50Z-05:52Z.
