# Brief — chain-audit-tkpg-ta1 (fresh adversarial audit of TKPG and TA1)

Why: every fifteen-core result (SC1, R, STRUCT, A-CORE, A-JOINT, A-JX) rests
on TKPG (token structure, one constant missing-cell index, pinned full-row
cores, the repaired contained-interval gap lemma) and TA1 (two-angle
footprints: `F <= D` or `F + 2 p_12 <= 2D`). `control/claims.json` marks both
"inherited; not newly audited during migration". If A-JX closes the class,
this chain becomes load-bearing for an actual exclusion. Audit it afresh,
independently of the old auditors.

Objects (read-only):
- `archive/packing17_proof_7pc6f5x7/responses/master-parallel-20260922/TOKEN_STRUCTURE.tex` (TKPG and TA1 proofs) and
  its checkers in that directory (`check_*.py`, `*.json`);
- old audits: `archive/packing17_proof_7pc6f5x7/responses/r2_20260922/audit-tokens-pin-aniso/REPORT.md`,
  `archive/packing17_proof_7pc6f5x7/responses/r2_20260922/audit-twoangle-A/REPORT.md`, `archive/packing17_proof_7pc6f5x7/responses/r2_20260922/audit-twoangle-B/`,
  `archive/packing17_proof_7pc6f5x7/reviews/master_parallel_audit_r2_20260922/REPORT.md`,
  `.../reviews/master_update_check_20260922_r3/REPORT.md`;
- `control/STATUS.md` Corrections 4, 5, 8 and 9 (TA1 forces only ONE large
  tilt; guaranteed bounds are rounded down; interior chords vanish on
  supporting edge lines; generic phases).

Tasks, with a verdict per lemma or theorem (SOUND / REPAIRABLE with an explicit
corrected proof / FAILED with an exact counterexample):
1. Token structure: from fifteen tilts `<= 1/64` at `L <= V`, derive the
   4x4 token grid, the cores of side `s = 3937/4000`, and one constant
   missing-cell index. Check every constant (`s`, `d`, `gamma`, `D`, the
   `1/64` threshold) in Fraction with the safe rounding direction.
2. Pinned full-row core positions and the contained-interval gap lemma
   (`lem:gaps`, as repaired): open and closed conventions, projection
   endpoints, generic phases, walls.
3. TA1: the footprint `f_i = w_i - gamma (w_i^2 - 1)` (exactness of the
   trapezoidal chord profile, `sin 2t = w^2 - 1`), the disjunction `F <= D` or
   `F + 2 p_12 <= 2D`, and `p_12`. Also: do the two exceptional squares'
   signs and relative angle enter consistently (Correction 4)?
4. Negative controls: E1 is outside the class (only 10 near-axis squares; see
   `teams/team-a/runs/20260922-01/structural-alternative/e1_control.json`).
   Construct the extremal configurations where each inequality is tight, and
   check them exactly.
5. List every downstream use of each TKPG/TA1 statement made by SC1, family C's
   `R` and STRUCT, and confirm that the statement proved matches the one used.
Write your own derivations and Fraction checkers; do not import the producers'
code (you may read it and run a copy for information, with disclosure).
