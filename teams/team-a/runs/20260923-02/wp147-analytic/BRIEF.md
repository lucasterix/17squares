# Brief — wp147-analytic (queue A-20260923-005; cross-team ANALYTIC audit of WP147)

Object (immutable): master review package at `04b96a7`,
`research/master/wp-review-20260923/` (`AUDIT_PROMPT.md` is binding: items 1-5
and 7 are yours; item 6 goes to the replay pipeline `wp147-kernel` /
`wp147-shards` / `wp147-merge`). It contains `REPORT.md`, `PROVENANCE.json`,
`inputs/wp_verify.py`, `inputs/WP_THEOREM.tex`, `inputs/WP_L1176_256.txt`,
`check_cli_objection.py`, `cli_objection.json` and `default_replay.json`.
Team B's producer is WIP commit `58f2fd1` (worker `wpoint`). Candidate:
s_17 >= 147/32 via 1,848 weighted points.
1. Mathematical implication: the closed-square weight argument from the
   original admissibility definition (dilation, concentric shrinking, the
   infimum, boundary contacts; the conclusion is s_17 >= L').
2. D4 reduction for a single square (no symmetry of the packing assumed;
   signs; the half-angle interval [0, sqrt2 - 1]).
3. Box containment clipping: the TM overshoot beyond sqrt2 - 1, the dyadic
   floor direction, boxes straddling sqrt2 - 1, discarded boxes (master's
   presentation repair on the tracked interval).
4. The four centre-corner choices and the exact quadratic maximum tests:
   integer scales, disc shortcuts, equality at support lines (closed squares).
5. Traversal: coverage, no duplicated sure weight, failure, give-up, empty
   tasks, early termination. Resolve WP-1 EXPLICITLY on the FROZEN code: which
   code paths the recorded default run (grid, tgrid, maxfail and procs at their
   defaults, 2,048 top boxes, 749,512 nodes, 0 failures) actually executed, and
   whether any of WP-1's four false acceptances can affect that run. Write the
   exact guard list a repaired program must have. The final WP-1 resolution
   against a PINNED REPAIRED producer commit waits for Team B's handoff
   (B-20260923-003): say so, and do not fabricate it.
6. Article: what `WP_THEOREM.tex` still lacks (three missing result files;
   certificate identity; dependencies). Do not require a method-ceiling claim.
Separate verdicts for: mathematical implication; continuum algorithm;
implementation (frozen); the actual 147/32 certificate (the latter pending
the replay pipeline). Deliverables: report, derivations, small checkers.
