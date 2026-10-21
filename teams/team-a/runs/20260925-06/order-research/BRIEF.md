# Brief: order-research (queue A-20260925-022 revision 1: simultaneous order of convex slices; independent research)

The exact task text is section "A-20260925-022 revision 1" of research/master/chord-admission-20260925/TEAM_A_NEXT.md at main 7250a76 (read it via git show 7250a76:<path>). Read that section and follow it exactly.

**HARD CAP (first checkpoint):** 45 minutes of wall time and 3 CPU minutes, at most 1 process. No permutation census
and no contact-graph enumeration.

**The assertion to prove or refute.** In a packing of convex squares, orient every pair whose OPEN x-projections
overlap by its vertical order on a common interior slice. Is this orientation consistent and acyclic, so that it
gives one global permutation whose restriction orders every vertical slice?
- Address boundary-only intersections and projections that do not overlap.
- A proof must justify both that each pair's order is constant and that there are no directed cycles. A picture, or
  the intuition that objects cannot cross, is not enough.
- The coordinate-transposed assertion is a separate statement.
- An exact counterexample is an equally useful result if the formulation is too strong.

**If the assertion is true:**
- Derive ONE explicit finite compatibility constraint on three or four named squares with pinned projection/endpoint
  intervals, keeping common square identities across two or more lines.
- Look for a rigorous inconsistent-order control that per-line LENGTH SUMS alone miss.
- Distinguish an abstract interval control from one realisable by square poses.
- Explain how the rule can act before all centres and orders are fixed. Checking overlaps of an already fully
  specified non-packing is not the target.

**Comparison.** Compare with ATC-CROSS/SHARED-ANGLE and the existing fixed-angle separating-branch formulation.
- If it is only a rewriting, say so.
- If its only remaining input is an unproved global order or centre cover, mark the route blocked. Do not propose an
  exhaustive scan.

Do NOT read the profile-research directory or A-021's mechanism before deriving your own statement.
Bounds: 461300/99853 < s_17 <= U.
