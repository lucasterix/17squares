# Adversary report — adversary-sc1u (non-author adversary of TEAM-A-R02-SC1U)

- Claim ID / approach family: TEAM-A-R02-SC1U / same-cell-geometry (SC1)
- Producer and immutable base commit: worker `sc1-audit`, commit `f505750`
- Status: IN PROGRESS (early progress log; updated after each result)
- Auditor: adversary-sc1u (authored none of SC1, SC1U or the sc1-audit code)

## Progress log

- [start] Read WORKER_RULES, AGENTS, PROBLEM, STATUS, PROTOCOL, claims, templates,
  PLAN, BRIEF, WAVE2, WAVE3, and the SC1U claim.json + RESULT.md at f505750.
- [read] SAME_CELL.tex (source of SC1) read in full; certificate files inspected
  (16120 leaves = 13336 OK + 2784 F<=D; 4384 distinct (cell, square, u-interval)
  triples; leaf u-widths from 1/16 down to 1/512 plus clipped boundary leaves).
- [plan] Own verifier `adv_verify.py` (written from SAME_CELL.tex only; no producer
  or sc1-audit code imported or read before it was written):
  outer region with kernel K = c (Q_{theta_a} ∩ Q_{theta_b}), c = (1+cos Delta)/2;
  normals by an exact (cos phi, sin phi)-box decomposition (no Lipschitz error term);
  exact W_min over the difference interval; exact vertex enumeration of the
  outer region by segment intersections + exact membership.
- [result 1] `adv_verify.py`, all 16 cells, 16120/16120 leaves, 68 s CPU total:
  13336 leaves with certified margin >= 47/10000, 2784 certified F<=D, 0 empty,
  0 below threshold, 0 status mismatches with the files. Own minima (exact,
  floored to 12 digits): boundary cells 587724713/62500000000 = 0.0094035954...,
  corner cells 0.0110543367..., interior cells 0.1643980747... All larger than
  sc1-audit's 0.0047427 (tighter enclosures) -> soundness of MY verifier must be
  validated before anything is concluded (next step).
- [result 2] `validate.py` (true regions at exact orientations by a different
  algorithm: convex-piece clipping with support-function facets): cells (0,1),
  (0,0), (1,1); 207 leaves (the 40 lowest-bound leaves per cell + stride sample),
  1863 exact orientation pairs, 68688 true vertices: V1 (true region inside my
  outer hull) 0 failures, V2 (true slack below my leaf bound) 0 failures, V3
  (kernel inside Q_theta) 0 failures. Smallest true-minus-bound gap 3.6e-5 (cell
  (0,0)), so the bounds are tight, not vacuous. Smallest TRUE slack seen in the
  regime: 0.0105822538... at u1=-39461/100000, u2=0, cell (0,1).
- [result 3] `mutations.py` (negative controls on my verifier): rectangles off ->
  (0,1) 590/1264 regime leaves below 47/10000 (133 negative), (0,0) 134/714 (20
  negative), (1,1) 10/92; Lemma-2 quadrants off -> (1,1) 16/92 negative; both off
  -> 68/92. My verifier is not vacuous; rectangles and Lemma 2 are load-bearing.
- [result 4] `witness.py`: explicit exact relaxation pair in cell (0,1) at
  u1 = -789/2000, u2 = 0 (F - D = 0.0165 > 0), z2 = (1/2, 5937/4000), z1 exact
  rational, both re-verified admissible directly from the definitions (container,
  eq:box, 24 exact square-vs-rectangle SAT tests). Exact penetration depth
  0.0105822569... < 0.0115. So the sharp SC1U constant lies in
  [0.0094035954, 0.0105822570]; the retracted 0.0115 is not merely unproved, it
  is FALSE as a uniform bound.
- [result 5] `coverage_adv.py` (recursive query-box refinement, a fourth method):
  16/16 cells covered, all leaves proper boxes in [-U,U]^2, U >= tan(pi/8) exact,
  all 2784 F<=D labels re-certified, exact area equality and 0 interior overlaps
  (information only). COVERAGE PASS.
- [result 6] all 16 cells validated (1284 leaves, 11556 exact pairs, 495471 true
  vertices, 0 failures); scope controls PASS (E1 and Team B at V: 10 near + 7
  tilted, outside the class; witnesses all F <= D); aggregate PASS.
- [final] Verdicts: Task 1 SOUND (wording W1, W2), Task 2 SOUND /
  COMPUTED_RIGOROUS (16120/16120, min 0.009403595408), Task 3 SOUND, Task 4 SOUND
  (bookkeeping B1, B2; scope sentence S1). New candidate TEAM-A-R02-SC1UB
  (claim.json). FULL FINAL REPORT: REPORT.txt (the harness refused the REPORT.md
  overwrite); proofs: PROOFS.md.
