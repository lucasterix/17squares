# Independent audit: unrestricted lower-bound candidate 147/32

Use the exact producer source and certificate in PROVENANCE.json. Read REPORT.md
for the reproduced positive run and exact CLI objection WP-1. Do not infer
validity from the producer's VERIFIED message or from master's rerun.

For a non-author auditor:

1. Prove the closed-square weight argument from the original admissibility
   definition, including dilation/shrinking, the infimum and boundary contacts.
2. Independently derive the symmetry reduction for a single square. No assumed
   packing symmetry; retain signs and the correct half-angle interval.
3. Prove box containment clipping, including the TM overshoot, dyadic floor
   direction, boxes straddling sqrt(2)-1 and discarded boxes.
4. Derive all four centre-corner choices and exact quadratic maximum tests.
   Check integer scales, disc shortcuts and equality at support lines.
5. Prove traversal coverage and no duplicated sure weight. Check failure,
   give-up, empty-task, early-termination and malformed-option cases. Resolve
   WP-1 explicitly; a positive default run alone does not repair the program.
6. Write an independent exact checker, importing no producer membership or
   interval routines. Replay the frozen 147/32 certificate over all placements.
   Negative controls must cause failure for mathematical and coverage reasons.
7. Pin all inputs/patches and hashes. Supply the complete English proof and
   exact replay commands. Do not require a claimed method ceiling as a lemma.

Report separate verdicts for mathematical implication, continuum algorithm,
implementation, and the actual 147/32 certificate. A found issue must identify
whether it affects the recorded default run or only a broader verifier claim.
Master accepts only after unresolved load-bearing objections are closed.
Do not divert this bounded audit into an optimization contest for a larger L.
