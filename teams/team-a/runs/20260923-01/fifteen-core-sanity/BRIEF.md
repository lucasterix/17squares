# Brief — fifteen-core-sanity (numerical falsification test of the closure)

The claim under test (commit `c6f8e6f`, three proof routes): no admissible
packing at L <= V = 11689/2500 has fifteen squares of unsigned tilt <= 1/64 rad.
An exact admissible packing in that class at L <= V would refute all three
routes at once. This is an independent, deliberately different check: search
ACTUAL packings (17 squares: centres and angles; no relaxation, no tokens).

1. Write a float optimizer, standard library only (for example a penalty
   method with exact square-overlap penetration by the separating-axis theorem,
   plus containment; gradient-free or finite-difference descent with random
   restarts; checkpoint to JSON). Constrain fifteen squares to unsigned tilt
   <= 1/64 rad and leave two free. Minimize L.
2. Structured starts: the 4x4 near-grid with one missing cell (all 16 cells,
   both exceptional squares near it, several tilt pairs including one near 45
   deg and one of 2 to 20 deg); PAIR-WITNESS-like and NCORE_r1-like starts
   (see `teams/team-a/runs/20260922-01/core-row-geometry/cands/` and
   `teams/team-a/runs/20260923-01/core-plus-x/`); random starts.
3. Controls: the same optimizer, without the tilt constraint and started near
   E1 (`archive/legacy_workspace/candidate_data.json`), must reach L close to
   U ~ 4.67553. That validates the optimizer. Report the best L found in the
   class, and the configuration (JSON).
4. If any class configuration reaches L <= V with penalty below 1e-9, STOP
   and try to make it exact: rationalize, then check with an exact Fraction
   SAT and containment test. An exact one is a counterexample to the closure
   (report it at once as the main result). Otherwise report the best class L
   and the violation profile (which atoms are nearly tight), labelled
   HEURISTIC. It is not a proof of anything.
