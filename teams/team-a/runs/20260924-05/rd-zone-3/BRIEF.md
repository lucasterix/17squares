# Brief: rd-zone-3 (queue A-20260923-007 rev 4: larger-angle / all-k area-zone continuation; new coverage)

Base (read-only, committed at 1822393): `teams/team-a/runs/20260923-03/rd-zone-2/` (Theorem ZB, weights WA/WB,
60 excluded tilt orthants at L <= V; all-k cube tau_1 <= 9.5 deg) and its non-author audit
`teams/team-a/runs/20260923-04/xaudit-rd-zone-2/` (all SOUND). Read RD_ZONE2.md (s.12 and the gap section),
RESULT_RUN04.md and the audit's RESULT.md. Dependencies to keep explicit: RD_AREA Lemmas CH/Z/C/WB-A and Theorem WB
(adversary SOUND, NOT master-accepted), rdz_cert.py.

Goal: new excluded domain beyond the current state, named exactly. Primary target: the all-k milestone
**tau_1 <= 10 deg** (then 11.05 / 11.18) at L <= V. The base report says this needs either
(a) an exact infeasibility certificate for the pointwise covering problem (PW), or
(b) pairwise disjointness of the zone squares (an extra geometric constraint that the relaxation currently drops).
1. Formulate PW exactly (quantifiers, closedness, which constraints are necessary conditions of a packing), prove
   packing => PW (relaxation direction), then attempt an exact infeasibility certificate (Fraction; branch-and-bound or
   Farkas/LP duals rounded to exact rationals and re-verified). Or prove and use (b).
2. You may also combine with master-accepted results to get count-refined domains: CM9 (some tilt > 9 deg),
   H16-R3 (tau_2 > t(5479/5000) ~ 5.79 deg), F15 (at least three tilts > 1/64). Team A candidates T12-RC
   (k = 4, all <= 12 deg excluded) and Team B H16W/M3 (tau_3 > t(21/20)) are candidates: label any use CONDITIONAL.
3. Every new exclusion must lie outside the already excluded union (CM9 cube, the 60 orthants); state the new part.
4. Resources: at most 2 concurrent compute processes; checkpoint long runs; no `timeout` binary.
5. E1 (tilts 39.805 x6, 36.624, rest near 0) must stay outside every excluded domain; check it exactly.
If neither (a) nor (b) closes 10 deg, deliver the exact obstruction (an exact PW-feasible point or a certified
lower bound on the covering deficit) so the route can be judged. Accepted interval: 461300/99853 < s_17 <= U.
