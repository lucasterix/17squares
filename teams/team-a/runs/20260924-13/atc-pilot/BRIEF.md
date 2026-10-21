# Brief: atc-pilot (A-20260924-014 P2 / A-20260923-007: the single gated residual pilot)

Ingredient: **Lemma ATC** (anchored token chord), from `teams/team-a/runs/20260924-08/interaction/`
(LEMMA_ATC.md, claim.json, claim_tp.json, tslib.py, tp_point.py, tp_general.py). It is PROVED, and the non-author audit
`xaudit-interaction` found it SOUND. At the single tilt point m = 497689/1280000 (both squares, all signs), the T-only
ATC model {C14X typing box (accepted C14-FOUND), single-square ATC(a) on rational lines, exact T-T separation} is
exactly EMPTY. The old coupled R14^X14 relaxation has a witness there.

## Experiment gate (templates/EXPERIMENT_GATE.md)
- **Target:** the si12 same-cell pair type (0102, 0102), sign class (-,-), in the T-only ATC model, over tilt BOXES.
  The pilot region is the strip |m_i - 497689/1280000| <= 1/32 for both squares (width 1/16 in m), intersected with
  the C14 domain m in [r3, M] (accepted cut, H16W105). Both tilts are unsigned m; the sign class is fixed as (-,-).
- **Purpose:** si12 cannot close in R14^X14 because of this exact coupled witness. The pilot tests whether ATC's added
  geometry turns the point exclusion into a positive-measure exclusion around it. Applicability: k = 3 (C14 si12) only.
- **Added information:** the ATC(a) chord anchoring of the near-axis tokens. The old relaxation drops it.
- **Cheap rejection:** already done. ATC cuts all 23 committed witnesses. The controls (E1, and the 9 cross-pair
  packings) satisfy ATC.
- **Method:** the T-only ATC point method extended to boxes. Chord enclosures over tilt intervals use K2 inner squares
  for the chord bottom/top extremes, since lower chord boundaries are convex and upper ones concave, so the extremes
  sit at offset ends. T-T separation uses interval normals. Centre variables are handled exactly, as in tp_general.
  Every box refutation must be exact (Fraction), and a box verdict must hold for EVERY tilt in the closed box. Reuse
  the interaction code only after pinning its sha256. New code lives in your directory.
- **Pilot limit (predeclared):** tilt boxes of side >= 1/256 in m; at most 2 CPU-hours in total; at most 2 processes.
- **Stop condition:** if any box of side 1/256 cannot be refuted, stop. Report the exact uncovered boxes, plus an
  exact T-only-ATC-feasible point if you can find one; that point would be an obstruction. No escalation of depth or
  budget.
- **Success:** the whole strip is covered by exact box refutations. That is a named positive-measure exclusion of the
  T-only ATC model, conditional on ATC and C14-FOUND typing. Coverage of si12 packings would additionally need the
  model's relation to the job F-domain, so state exactly what the strip exclusion implies for the job and what it
  does not.
- **Scale decision:** only after success, propose (do not run) the six si12 same-cell pair types plus the si138 E-E
  pairs, with a cost estimate.
- **Reopening condition after failure:** new information beyond ATC(a), for example ATC(b) probes or TS2 between T
  chords.

## Deliver
- An exact box certificate file with a replay command.
- The list of uncovered boxes.
- A control check: a box containing the T tilts of the nine cross-pair packings (where applicable) must NOT be
  refuted. If one is refuted, the method is unsound; stop.
- A claim file (candidate), and the report with the relevance section.

Bounds: 461300/99853 < s_17 <= U.
