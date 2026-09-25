# Brief: shadow-disjoint (A-20260925-025 revision 1, lens 2 of 2: disjointness, D4, the finite formulation, and the controls)

You are a NON-AUTHOR. The object is `git show 0f87e23:research/master/collective-charge-20260925/WALL_SHADOWS.tex`, together with REPORT.md RR-092, check_shadows.py, SHADOW_CHECKS.json and TEAM_A_NEXT.md in the same directory.
Read the theorem statements first. You may treat Lemma `lem:chord` as a black box; a separate worker audits it.
**Cap:** finish within 9 elapsed minutes. At most 30 CPU-s, one process, exact Fraction/integer checks only.

For each item give PROVED / REPAIRABLE / FAILED, with your own derivation:
1. Shadow-versus-parent disjointness, and shadow-versus-other-cores disjointness. Here "other cores" means strict inner cores of other packed squares.
2. Shadow-versus-shadow disjointness, including shadows of two different squares at the same wall. Check the unique-nearest-wall convention: all ties are omitted. What about corner regions where two walls are equidistant, and sites on the tie diagonals?
3. D4 equivariance of the whole augmented scheme, and that the admitted site/two-of-three counting argument applies unchanged. In particular: disjoint closed sets, each site charged at most once, a triple charged by at most one set.
4. The finite union-of-rectangles / closed-domain formulation: "a site's capture region in centre space is a union of at most two rectangles". Check whether this is correct for rectangular cores, and whether the closed and open conventions are consistent.
5. The positive control: augmented charge 1 while every parent-contained core has charge 0. Recompute it fresh and exactly.
6. The WALL-SHADOW-462-CEILING obstruction.
   - Claim: for every h <= A/2, every eta > 0 and every strict convex core, every shadow lies inside the bottom/right wall-extended rectangle E.
   - Prove or refute this ALL-parameter containment analytically. A parameter search is not an argument.
   - For the charge of E, REUSE the earlier Team A scope resolver's evidence: `teams/team-a/runs/20260925-08/resolve/scope-audit-item2/` (the extended-P charge 589901223). Check independently only the new geometric implication, i.e. whether shadow is contained in E, and whether E is exactly the rectangle whose charge was recorded.
   - The source-only field of candidate_462_base.json is invalid. No new 4.62 bound is claimed.

Any objection must come with a proof, an exact repair or an exact counterexample. End with a relevance section: validity stage, exact gain against ACCEPTED scopes, remaining gap, and proposed decision.
