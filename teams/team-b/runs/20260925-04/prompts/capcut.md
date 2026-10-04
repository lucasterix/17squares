# Worker prompt: capcut — containment-sensitive residual cap cuts (B-20260925-014 rev 1)

Queue revision 34 (`2a892cb`). Frozen brief:
`research/master/boundary-transfer-admission-20260925/TEAM_B_NEXT.md` (input `2ff7fb35`).
Launched by the Team B spawner on 2026-09-25.

---

You are Team B research worker `capcut`.

Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260925-04\capcut\ .

Rules:
- WORKER_RULES.md; no git mutations and no `git fetch`.
- Read master files with `git show 2ff7fb35:research/master/boundary-transfer-admission-20260925/<file>`.
- Stdlib Python, exact Fractions / exact algebraic arithmetic, explicit raises, never -O, newline='\n', checkpoint.json.
- Write REPORT.md if allowed, else put the full text in your final reply.

HARD LIMITS. These are the whole assignment's shared caps: author, adversary and spawner together.
- Your elapsed deadline is **2026-09-25T05:14:00Z**. Check `date -u` at the start and before every step.
- At most 90 CPU-seconds.
- At most 2 processes.
- Record your CPU and elapsed time in checkpoint.json.
- If time runs out, checkpoint and mark unfinished steps PENDING.

Forbidden:
- a mesh or census, a global bound ladder, a construction solver call, a widened legacy campaign, or an automatic restart;
- duplicating Team A's A028 audit of ALIGNMENT-RIGIDITY. Use ALIGNMENT-RIGIDITY only CONDITIONALLY and label every dependency on it.
- retrying the already-false unrestricted connectivity claim. The side-eight six-square counterexample is in ALIGNMENT_SECTION.tex and ALIGNMENT_CHECKS.json.
- charging the full E twice. S2 consumes E_T for every selected cap; only E_rem over the other triangles may pay for anything further.

Unconditional inputs (admitted):
- the identity area(K) = n − b/2 − 1 + E + I + B, with E, I ≥ 0, every boundary centre counted (including collinear ones), and signed B;
- the wall-frame theorem;
- the boundary penalty (ℓ < 2);
- S2-i / S2-ii (BOUNDARY-APEX);
- TRIANGLE-AREA.

Definitions from the brief:
- S_minus = the boundary edges whose incident triangle has that edge > √2, both other edges ≤ √2, and area < 1/2.
- G_rem = the edges and vertices of the remaining triangles, after deleting those triangles.
- At n = 17, L ≤ V: b ≤ 14, so there are at least 3 interior centres.

Use a diverse formulation portfolio: convex-hull cuts, dual paths, angular sectors, actual packing controls. Do not use several labels for the same unproved connectivity assertion. Begin with the cap geometry, not with an assumed E1 contact graph.

**1. Calibration gate** (diagnostic, not a uniform exclusion).
- Use ONE existing exactly certified 17-square packing in [0,V]², V = 11689/2500. Use E1V (`teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json`, sha256 80517f41…; also `research/master/spatial-structure-20260924/inputs/e1v.json`). Pin its coordinates and frames as given. Do not replace them by decimals, do not straighten the hull, and claim no new construction.
- Construct and exactly verify a Delaunay triangulation of the 17 centres, including every collinear boundary centre:
  - exact in-circle predicates;
  - handle cocircular cases by the lifting rule;
  - state the tie rule.
- Compute exactly: b, S_minus, the deleted triangles, and G_rem (its components and vertices).
- State whether mixed orientations occur inside a surviving component.
- No solver call and no packing search.

**2. New mathematical target.**
- Prove a containment-sensitive restriction on a cut made by deficient boundary caps, strong enough to constrain G_rem for n = 17, L ≤ V.
  - Prefer a quantified width, area or capacity consequence of a concrete cut.
  - Alternatively, prove connectivity under exact hypotheses.
- Every premise must be available for arbitrary packings.
- If your proposed statement is false, return an exact actual-packing counterexample IN ITS CLAIMED DOMAIN. The side-eight control does not refute a narrow-container claim.

**3. Consumer test.**
- State the exact resulting implication for a component containing different orientations, and for E_rem. Do not use the full E again.
- Any missing angular-spread or quantitative-margin theorem stays OPEN.
- A bare Euler identity, or new notation for the remaining global problem, is not a result.

Deliverables:
- `CALIBRATION.json` plus `calibrate_v1.py`: the exact graph, S_minus, G_rem and the orientation classes;
- `CUT.md`, or a section in REPORT.md: a complete argument or a certified obstruction;
- any control script;
- REPORT.md per control/RESULT_REVIEW.md: validity separate from relevance, remaining gap, continue/stop.

If calibration or topology is inconclusive, return the specific obstruction and stop; no broader scan.

Final reply: under ~600 words plus the full REPORT text, ending with 'FILES:' and sha256.
