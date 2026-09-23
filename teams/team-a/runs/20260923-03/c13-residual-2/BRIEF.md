# Brief — c13-residual-2 (family A-13: couple both coordinate directions for moving three-hole patterns)

Input (commit `061367e`): `teams/team-a/runs/20260923-01/c13-residual/`
(C13_RESIDUAL.md, REPORT.txt, claims; adversary-SOUND in `xaudit-c13-residual/`)
and `thirteen-core/` (C13-TOK, the area tables). Its stated gap: at t1 <= 12,
R-C still contains XY patterns (both multisets vary) and X/Y patterns with a
hard profile. Above 12, only pattern-specific results apply. The HOME class
with t1 > 28 is eps-tight at the 2D level. "Closing these needs a relaxation
that couples both coordinate directions for moving patterns."
1. Define a 2-D relaxation for moving three-hole patterns that couples the
   row and column chord sums through the SAME four T squares: their actual
   centres, tilts and signs; the phase-wise sums PW/MRS in both directions;
   the barrier lemma; and the BGA per-box area. Prove the direction
   (packing ⇒ relaxation) for every row.
2. Decide it on the residual boxes (t1 <= 12 first) with exact Farkas
   certificates (your own verifier), or produce exact witnesses and name the
   next lost datum.
3. HOME class with t1 > 28: find new information that separates it at more
   than eps (for example actual full squares or wall chains), or give an
   exact eps-witness.
Deliverables: `C13_RESIDUAL2.md` (or `.txt`), checkers, and `claim.json` per
candidate (`TEAM-A-R04-C13R2-...`). CONDITIONAL on C13-TOK where it is used.
