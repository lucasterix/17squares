# Brief — cm9-audit-replay (queue A-20260923-004; non-author EXACT REPLAY and geometry)

Object: as in `../cm9-audit-analytic/BRIEF.md` (master commit `04b96a7`,
`research/master/chain-chord-mass-20260922/`). You are the second, independent
kernel. Do not import or run `certify.py` or `replay.py` as evidence; read
them, and read `certificate.json` and `replay.json` as data only.
1. Your own exact kernel (Fraction; pi and trigonometric enclosures with a
   proved direction, or exact rational rotations where the proof allows).
   Recompute every rational constant of the theorem and the strict positive
   surplus B > 4V - 14. Derive w(9 deg)^2 = (3 + sqrt5)/4 exactly and check
   the direction of every squaring.
2. Exact geometry: at rational rotations biased to the extremes (tilt 0,
   tilt at the 9 deg bound, both signs, squares touching both walls, centres at
   the pin endpoints), compare the four-line mass lemma's lower bound with
   exact polygon chords, and do the same for the pinned lower profile on
   [w0, W]. This is COMPUTED sampling, labelled so, and never replaces the
   analytic argument.
3. Replay the exact axis counterexample in `replay.json` (the profile fails
   for unpinned squares) with your own code, and confirm that the theorem
   applies the profile only to pinned squares.
4. Check the six-offset cancellation symbolically (exact rational identity in
   the unknown gaps) and numerically on exact chains.
5. Negative controls: E1 (tilts ~36.6 and ~39.8 deg, above 9 deg) and Team B's
   exact E1 at V (`git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json`)
   must be consistent with the theorem. Mutate one constant slightly and show
   that your checks fail.
Deliverables: report, kernel, checkers and small JSON summaries.
