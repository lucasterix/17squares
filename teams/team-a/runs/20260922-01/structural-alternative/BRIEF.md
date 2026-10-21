# Brief — structural-alternative (family A-STRUCT)

Goal: find ONE new invariant or constraint in the fifteen-core class that uses
information every existing chord-budget relaxation discards, state it
precisely as a lemma with a complete proof, and test it against all known
witnesses. Keep this route independent of the chord-budget attacks.

## Setting

Constants and the audited fifteen-core facts as in
`../core-row-geometry/BRIEF.md` (read its "Setting" and source files). Known
witnesses your constraint must be tested against: the single square of
`thm:negative` (TOKEN_STRUCTURE.tex), PAIR-WITNESS
(`archive/.../reviews/master_parallel_audit_r2_20260922/`), family C's
near-miss N1 and the exact `R` witness at `s' = 12303/12500`
(`archive/.../r3_20260922/family-C/`, corrections in `xaudit-family-C`). None
of these is a packing; a constraint that a witness violates is informative,
one that all witnesses satisfy may still be useful if it is new information.

Refuted or blocked (do not use as targets): the endpoint-phase lemma and any
phase-only barrier; "both exceptional tilts large"; a uniform SC1 margin.

## Tasks

1. State the new constraint IMMEDIATELY in your REPORT.md, with quantifiers,
   domain and boundary conventions, before any computation. Directions you may
   choose from or replace with your own (do not merely re-run chord budgets):
   (i) the fifteen full squares, not their cores: each has width
   `w(t) >= 1 > s`, so in a full row the four squares' widths exceed the four
   cores by at least `4(1 - s)` in total while the gaps between cores sum to
   `d`; quantify the forced positions of the full squares and what they leave
   for `Q_1, Q_2` in both coordinates simultaneously;
   (ii) the three row-`r` squares as full squares: their union with `Q_1, Q_2`
   must fit in the horizontal band the tokens leave them; an area or width
   accounting along the band;
   (iii) a two-dimensional (not line-by-line) accounting: measure of the
   complement of all seventeen interiors inside `[0, V]^2` is `V^2 - 17`;
   locate that free area in the token structure and derive an inequality
   the two remaining squares must satisfy;
   (iv) contacts and rigidity: what the token structure forces about contacts
   between fixed cores' squares and the remaining squares.
2. Prove it. Then test it exactly (Fraction) against every witness listed
   above and against E1 (`archive/legacy_workspace/candidate_data.json`; E1 is
   outside the fifteen-core class, confirm, so it is only a sanity check for
   any statement you make about all packings).
3. Say what the constraint excludes that TA1 + SC1 + `R` do not, or show by an
   exact example that it excludes nothing new (also a result).

## Deliverables (in this directory only)

`STRUCT.md` (statement, proof, tests), exact test scripts + JSON, `REPORT.md`,
`claim.json` for any candidate (`TEAM-A-R01-STRUCT`). Final reply: the
structured object requested by the spawner.
