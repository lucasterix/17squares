# Brief — ext461-indep (A-20260924-010: bounded independently derived check and degeneracy tests)

The Python/Numba and JavaScript engines are two implementations of ONE sweep
method. Add evidence that is actually independent:
1. Write your OWN exact checker (standard-library Python, Fraction/integers)
   of the certificate's central claim on a bounded set: pick intervals
   (including the minimum-margin interval, the boundary intervals and random
   ones), and for each, certify the per-cell charge minimum by your own
   geometric method (a different algorithm from the producer's polygon edge
   projections and clamped extrema). Compare with the producer's per-interval
   results in the published evidence.
2. Adversarial degeneracy tests: centres on domain boundaries, orientations at
   0, pi/4 and wraparound, points exactly on square edges and corners, event
   ties, and squares touching the container.
3. Assess the feasibility of a full alternate cover (a complete independent
   sweep): the cost estimate and a concrete plan. Attempt it only if it is
   clearly feasible within a few hours at 2 processes. Otherwise report the
   plan.
Use the acquired repo at `/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461/repo` read-only. Write in THIS directory and in
`/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461/runs/ext461-indep/`.
