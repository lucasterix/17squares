# Brief: corebar-audit (A-20260924-015 revision 4: non-author audit of COREBAR-CEILING; the existing adversary role)

You are NOT an author. Object: the immutable package `research/master/coreline-ceiling-20260924/` at main 10e8a54.
It contains CORELINE_CEILING.tex, REPORT.md, GATE.md, STRONGER_GATE.md, WITNESS.json, WITNESS_SIMPLE.json,
EXACT_CHECK.json, SELECTED_ROWS.json, ALL_CHORD_STRIP_CHECK.json, PAIR_WALL_ROTATION_CHECKS.json,
STRONGER_MODEL_COUNTERCHECK.json, check.py, check_scope.py, discover.py, simplify.py and stronger/.
Also read `research/master/research-checkpoint-20260924-07/TEAM_A_NEXT.md` item 3.

Claim (RR-033, candidate): an exact MODEL witness at L = 4.674 < U. It passes every owned core bar, S1/S2 and rank
screen, while its full squares overlap.

Audit, using your own exact Fraction code (read the author's code but do not import it):
1. Reconstruct the 17 rational centres (and frames). Recompute all of the following:
   - the 320 bar-versus-full tests;
   - the 21 T-pair tests;
   - the 45 S1 tests and the 70 S2 tests;
   - the width screens (FC1-RANK, CM9, H16-R3, H16W105 as applicable);
   - the overlap of the full squares;
   - the uniform perturbation bounds;
   - the comparison L < U, made exactly.
2. Check the model definition: exactly which constraints the "core-bar" model contains, and that the witness satisfies
   every one of them over the stated domain, including closed versus open boundaries.
3. Check the stated LIMITATIONS just as aggressively.
   - The stronger all-chord model FAILS on this witness, and the exact contained-pair and wall tests FAIL. Confirm
     these failures exactly.
   - Confirm that NO ceiling is inferred for those stronger models.
   - The one-shot stronger LP is a stopped null, not a proof. Check that no text says otherwise.
4. State exactly what the witness implies: any exclusion method that uses only this model's constraints cannot exclude
   L = 4.674 < U. State exactly what it does not imply: nothing about packings, the all-chord model, pair models, or
   G and OPT.
Verdict per item SOUND / REPAIRABLE / FAILED / UNVERIFIED, with concrete defects. At most 2 processes; no optimisation
campaign. Keep the W1/W3 repairs and the BS/VS package scope explicit wherever they are used.
Bounds: 461300/99853 < s_17 <= U.
