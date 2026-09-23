# Team B coverage ledger — round 20260922-01

Scope convention: `V = 11689/2500 = 4.6756 > U`. A statement "at L <= V" removes
configurations from the target set `P(V)` = {admissible 17-packings with L <= V}.
Tilt = unsigned folded tilt `fold(theta) in [0, pi/4]`. Status is the inherited
status from `control/claims.json` at `c91f22d`; nothing here is newly audited
unless a Team B audit row says so.

## Inherited results (what each removes, what complement remains)

| Claim | Status | Removes from P(V) | Complement left inside its own family |
|---|---|---|---|
| E1 | inherited-exact | — (upper bound U) | — |
| L1 | inherited-certified | all packings with L < 4.5625 | everything in [4.5625, U) |
| FC1 | inherited-audited | all tilts <= 7.45 deg | any packing with a tilt > 7.45 deg; the single-frame box relaxation is feasible for mixed domains at beta >= 7.46 (exact 20-box witness, not a packing) |
| M1 | inherited-audited | packings with <= 1 tilt > 1/64 rad | >= 2 tilts > 1/64 rad, no upper bound on their number |
| FC1 count form | inherited-audited | e.g. 15 tilts <= 1/64 with other two <= 11.7 deg; <= 2 tilts > 3 deg with all <= 10 deg | larger tilts / more tilted squares |
| TKPG, TA1, SC1 | inherited-audited | inside the fifteen-near-axis class only: F > D | fifteen-core class with F <= D (both exceptional tilts > 2.40 deg, one > 18.19 deg) and every configuration outside the class |
| FF1 | inherited-audited | <= 3 tilts > 1/64 rad and all tilts <= 8.03 deg | >= 4 tilts > 1/64 rad, or some tilt > 8.03 deg |
| RP3/RP4 | master-proof-audit-pending (NOT used as accepted) | conditionally: <= 4 tilts > 1/64 rad with all <= 8.28 deg; all <= 8.20 with < 5 tilts > 4 deg; all <= 8.01 with < 5 tilts > 4.5 deg | >= 5 tilted squares; any tilt > 8.28 deg |
| PAIR-WITNESS | inherited-exact (relaxation) | nothing (obstruction to a lemma) | — |
| DTL-DRAFT | candidate (unaudited) | nothing certified | — |

## Complement at baseline (what Team B targets)

Every packing in P(V) outside the union above. In particular all of:

1. configurations with some tilt > 8.28 deg and at least two tilts > 1/64 rad
   outside the fifteen-core class (essentially the whole large-angle regime);
2. configurations with >= 5 tilts > 1/64 rad in any angle range;
3. the fifteen-core class with F <= D (Team A's programme);
4. in particular every neighbourhood of E1-like tilt multisets
   {0 x10, ~36.6, ~39.8 x6} and every multiset with many tilts in [20, 45] deg.

## Team B rows (updated as results arrive)

| Result | Status | Exact domain removed | Remaining complement | Evidence |
|---|---|---|---|---|
| DTL-DRAFT audit (`dtl-audit`) | lemma SOUND-WITH-REPAIR (internal); signed angles required | nothing new by itself; certified no-go: single-direction DTL cannot certify L >= 4.0822 universally (adversary-strengthened), aligned diagonal excludes nothing at V | unchanged | `dtl-audit/AUDIT.md`, `DTL_REPAIRED.tex` |
| TEAM-B-R01-DTLCOMMON | candidate, internal adversary SOUND | for each certified pair (beta2, eps), widest (7.495 deg, 0.1375 deg), narrowest (7.849 deg, 0): all 17 signed angles within eps of theta0 with fold(theta0) <= beta2 (NOT the whole band (7.4516, 7.849] x 0.1375) | everything except near-common tilts in that band | `dtl-audit/claim.json` |
| TEAM-B-R01-LPSUPPORT | candidate (obstruction), internal adversary SOUND-WITH-REPAIR | nothing; proves pair-supported angle-box certificates need >= 45 pairs everywhere, >= 105 near common tilt, all 136 near axis, none on boxes containing E1 | unchanged; B-LP route blocked | `lp-branch/DERIVATION.tex`, `claim.json` |
| TEAM-B-R01-HALFVOID | candidate, internal adversary SOUND | packings with L <= V in which, for some h in (h0, 1/sqrt2], h0 = V(V^2-17)/34 ~ 0.66851, every square meeting the open width-h frame has sin(tilt) >= h (i.e. all near-boundary squares tilted > ~41.96 deg) | every packing with some square of tilt < ~41.96 deg within ~0.6686 of the boundary (includes E1) | `struct-extremal/FRAME_VOID_AND_MINIMIZERS.tex`, `claim.json` |
| TEAM-B-R01-MINRED | candidate, internal adversary SOUND | nothing (reduction: minimizers exist, contain a wall-to-wall contact chain; least-total-tilt minimizers saturated) | unchanged | `struct-extremal/claim_minred.json` |
| TEAM-B-R01-FRAME | candidate, internal adversary SOUND (margin 0.01383) | at L <= V: every packing in which each square meeting the width-49/80 frame (positive area) has fold tilt >= 37.8 deg, interior arbitrary; includes all 17 tilts >= 37.8 deg. Supersedes HALFVOID's domain (same mechanism, sharper corners) | any packing with a square of tilt < 37.8 deg meeting the frame (includes E1) | `large-band/FRAME_THEOREM.tex`, `certify_frame.py`, `claim.json` |
| TEAM-B-R01-DTLC | candidate (obstruction), internal adversary SOUND with scope repair | nothing; exact witnesses show relaxation R_perp (4-direction chord budgets + octagon cores [+ anchoring]) feasible at L = 93/20 (233/50 anchored) for tilts within 0.02 deg of E1's | unchanged; blocks the certificate types implied by R_perp on domains containing E1-class tilts (scope under audit) | `dtl-coupled/COUPLED.tex`, `check_witness*.py`, witnesses |
| TEAM-B-R01-VOIDBUDGET | candidate, internal adversary SOUND | L <= V packings with k all-tilted (>= 41.96 deg) walls at width 0.6686 and m disjoint clean triangles (owners >= 36.87 deg): (k,m) >= (3,12),(2,23),(1,35),(0,46); other walls/interior unrestricted | everything below thresholds (E1: k=0, m=8); certifies 72.7% of E1V's void | `struct-void/VOID_BUDGET.tex`, `check_void_budget.py` |
| TEAM-B-R01-VOID2 | candidate, internal adversary SOUND-WITH-REPAIR (clean-corner definition repaired) | at L <= V: VOIDBUDGET Corollary 5 domains widened by clean inner corners (0.18739 each; 0.21862 same-orientation) and qualifying different-tilt contacts (>= 0.1166 each), e.g. (k=3, c=8) or (k=2, c=10, m1 >= 6) | everything below thresholds, incl. E1 (feature sum 2.78 of 4.86); certifies 85.0% of E1V's void; ~0.19 between same-orientation squares cannot be forced locally | `struct-void2/VOID2.tex`, `check_void2.py` |
| TEAM-B-R01-DTLOFF | candidate (obstruction + structure), internal adversary SOUND with scope repair (container-free rules only) | nothing; exact witnesses: R_off (R_perp + point-uniqueness for all two-line sign-aware rules) feasible at L = 93417/20000 = 4.67085 (with anchoring 46731/10000 = 4.6731) for tilts within 2e-10 rad of E1's | unchanged; blocks two-line/sign-blind probe certificates on E1-class tilt domains above 4.67085 (4.6731); Theorem 10: three concurrent lines certify every interior point, so the probe family reduces to exact point incidence | `dtl-offset/OFFSET.tex`, `check_roff.py`, witnesses |
| TEAM-B-R01-M5 (M5..M12) | candidate, CONDITIONAL on D1-D3 (RP4 framework); analytic adversary SOUND-WITH-REPAIR (coverage example repaired), computational adversary running | all tilts <= beta_k and <= N_k tilts > delta_k (N_1 = 12: all tilts <= 8.28 deg forces >= 13 tilts > 1/64 rad; N_k = 9 for F2-F13); new part = minus FC1/RP4/MP6/MP7 (e.g. max tilt in (8.17, 8.28] deg with >= 5 tilts > 4 deg and <= 12 > 1/64 rad; repaired example) | F1 with >= 13 tilted; F2-F13 with >= 10; any tilt > 8.28 deg (E1 far outside) | `m5-flow/M5_THEOREM.tex`, `certify_*.py` |
| TEAM-B-R01-DTLWALL | candidate, adversary running | nothing; exact: all four DTLOFF R_off witnesses violate container-aware two-line point-uniqueness (R_wall) at (5,16) and (3,6); container-aware certified sets characterised (a square touching a wall is certified on its whole interior) | unchanged; R_wall feasibility below U in E1's class OPEN (float search found none; float runs did not even reach E1's own U) | `dtl-wall/WALL.tex`, `check_wall.py` |
