# Priority independent audit: the uniform-width / nine-degree theorem

Audit `NINE_DEGREE_THEOREM.tex` from its immutable producer commit. Do not assume
that earlier RP4 or MP6/MP7 proofs were sound: this article is self-contained and
uses neither as a dependency. Do not substitute the 3,200 finite geometry checks
for the analytic continuum argument. Write your own report in a team-owned run.

Attack these load-bearing points:

1. Open-interval five-chain extraction and endpoint contributions. Prove that
   each of the SAME three interior squares has width >=1/(V-2-2/W), without
   assuming that either chain endpoint is axis-parallel.
2. Four-line mass lemma for EVERY square of width<=W, including tilt zero,
   either sign, support lines, unit-chord-window endpoints, and windows missing
   every probe. Check the sum of the two neighbouring sloping chords with a
   possible zero contribution outside one projection. Both wall bounds matter.
3. The probes depend on actual centre coordinates. Prove that their ordering,
   endpoint bounds and maximum gaps hold simultaneously for every allowed chain.
   No fixed external lattice, unproved generic phase or inconsistent choice of
   centres can be used to justify this step.
4. The common pinned lower profile only holds on widths [w0,W]. Verify the
   concavity argument and its factored endpoint inequality. Check the offset
   range [b/2,D], the chord-threshold equality and h in (0,1). The exact axis
   counterexample in replay.json refutes applying the profile to arbitrary
   unpinned squares: do not silently make that extension.
5. Check the cancellation of all six offsets and use the same three square
   identities throughout. Verify there is no double count within a line, and
   that multiple counts across different lines are legitimate actual mass.
6. Recompute every rational constant and the strict positive surplus. Derive
   w(9 degrees)^2=(3+sqrt(5))/4 and check the squaring direction without decimals.
7. Verify the theorem covers the entire seventeen-dimensional angle cube up to
   9 degrees, but does NOT prove an unrestricted side-length lower bound U.

Return explicit SOUND / REPAIRABLE / FAILED verdicts by lemma and final theorem,
with a complete repair or exact counterexample when applicable. Resolve any
objection by mathematics, never reviewer majority. Record imports, independent
replay commands, producer SHA and precise scope. Compile the single English
LaTeX file only if a compiler is available; compilation and proof validity are
separate checks. Do not fetch external mathematical sources.
