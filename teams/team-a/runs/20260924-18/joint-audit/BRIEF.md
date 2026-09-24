# Brief: joint-audit (A-20260924-015 revision 5: the existing adversary role, versioned addendum after corebar-audit)

You are NOT an author. The run-17 corebar-audit verdict (SOUND, D1-D4 repairs) stays separate and unchanged.
Object: the immutable package `research/master/joint-model-20260924/` at main 7acccd2. Contents: JOINT_CEILING.tex,
ADAPTIVE_CORE.tex, REPORT.md, GATE.md, TEAM_A_NEXT.md, WITNESS.json, WITNESS_SIMPLE.json, EXACT_CHECK.json,
SELECTED_ROWS.json, STRONGER_MODEL_COUNTERCHECK.json, OLD_WITNESS_REJECTIONS.json, ADAPTIVE_CORE_EXCLUSION.json,
check.py, check_adaptive.py, check_stronger.py, discover.py. Read the author's code but do not import it. Use your own
exact Fraction code. No optimisation rerun.

## Part A: JOINT_CEILING (a DIFFERENT witness from COREBAR-CEILING)
1. Recompute exactly:
   - the 17 centres and frames;
   - the same 320 bar/full, 21 T-pair, 45 S1 and 70 S2 tests;
   - PLUS the 136 exact orientation-distance inequalities, and the new strict margins;
   - containment and the width screens;
   - the unchanged below-U comparison (L < U, made exactly).
2. Check the uniform perturbation margins, and the model definition, including which rows are new.
3. Confirm exactly that the stronger all-chord model FAILS at the emitted exact interior point
   (STRONGER_MODEL_COUNTERCHECK). Confirm that no ceiling is claimed for it.
4. State exactly what the witness implies (the joint model cannot exclude that L) and what it does not.

## Part B: ADAPTIVE_CORE
1. The top-wall width bound.
2. Interior inclusion of the axis core.
3. The translated obstacle inner-square proof, with genuine unit frames.
4. The all-angle, closed-box scope.
5. The exact rectangle SAT computation. The excluded cylinder uses only the centres of squares 0 and 10 and the frame
   of square 0 (rho = 1e-6); all fifteen other poses are unrestricted. Check that nothing else is used.
6. Its role: a discriminator of the joint model. It is NOT a proved si12 consumer without token-centre bounds; check
   that no text claims otherwise.

Verdict per item SOUND / REPAIRABLE / FAILED / UNVERIFIED, with concrete defects. At most 2 processes.
Bounds: 461300/99853 < s_17 <= U.
