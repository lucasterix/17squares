# Brief: notch-audit (queue A-20260924-017 revision 1: non-author analytic audit)

You are NOT an author. Object: `research/master/centre-stars-20260924/` at main ea72fa9. Files: NOTCH_AND_CENTRES.tex,
REPORT.md, TEAM_A_NEXT.md, CHECKS.json, check.py, RELAXATION_WITNESS_SIMPLE.json and the other files in the directory.
Use your own exact code (Fraction, exact algebraic numbers where needed). You may read check.py but must not import
it. Another kernel alone is not an analytic audit: re-derive the proofs.

Attack, per the master brief:
1. **NOTCH theorem** (the exact iff criterion):
   - finite rectangles versus an infinite notch;
   - boundary contacts;
   - necessity AND sufficiency of the triangular cap;
   - the nearest-segment (segment dual) equivalence and its endpoint cases.
2. **Uniform three-square application:**
   - the six-coordinate centre-box cylinder with ALL angles free;
   - forced-core containment throughout the whole six-dimensional centre box;
   - the exact positive controls of the separately feasible pairs.
3. **Collective gap budget and its four-rectangle counting consequence.** Check the common-edge and width premises,
   and uniqueness within each gap.
4. **Separate assertions.** The old bottom-wall cylinder, the CENTRE-STARS algorithm and the 4.6743 combined-model
   witness are separate claims.
   - Check the exact new witness (RELAXATION_WITNESS_SIMPLE.json): every old-model predicate, all 272 circle
     constraints, and the uniform notch contradiction.
   - Do NOT rerun the LP.
   - The centre projection has a proved candidate ceiling; it is not a full solver, so check that no text says it is.
   - A software audit of centre_stars.py is LOWER priority: do it only after the analytic verdict, and only briefly.
5. For every item give a verdict SOUND / REPAIRABLE / FAILED / UNVERIFIED with a derivation, and keep relevance
   separate from validity.

At most 2 processes. Bounds: 461300/99853 < s_17 <= U.
