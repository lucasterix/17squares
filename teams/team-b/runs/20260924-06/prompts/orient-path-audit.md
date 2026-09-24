# Worker prompt: orient-path-audit — non-author audit of ORIENTATION_PATH.tex (B-20260924-010 rev 2)

Queue revision 18 (master `10e8a54`; input `c73df17`; brief
`research/master/research-checkpoint-20260924-07/TEAM_B_NEXT.md` item 2; master
record RR-20260924-035). Launched by the Team B spawner on 2026-09-24, after the
ROTATION_ARCS analytic verdict. To resume, relaunch with this text plus the
RESUME NOTE.

---

You are Team B auditor `orient-path-audit`. You did NOT author the object (the master did).

Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-06\orient-path-audit\ .

Rules:
- Read teams/team-b/runs/20260923-01/WORKER_RULES.md and teams/team-b/runs/20260924-02/WORKER_RULES_ADDENDUM_rev7.md.
- No git mutations. Read master files with `git show origin/main:research/master/orientation-path-20260924/<file>` and copy them into `inputs/` with sha256.
- Stdlib Python, exact arithmetic, explicit raises, never -O, newline='\n', checkpoint.json, at most 2 processes.
- Write AUDIT.md if allowed, else put the full text in your final reply.

Object: ORIENTATION_PATH.tex (complete proofs), check.py, CHECKS.json, REPORT.md and MANIFEST.json.

Conventions: closed unit squares with disjoint interiors, so contact is allowed, in the closed container [0,L]^2.

Attack, in this order:
1. The SAT distance inequality r >= (1 + cos delta + sin delta)/2.
   - Check the exact domain of delta: the orientation distance modulo pi/2, in [0, pi/4].
   - Check tightness and equality/contact cases.
   - Check the direction of the implication. It must give an upper bound on delta from an upper bound on r, via monotonicity of the right side on [0, pi/4].
2. The quarter-turn metric on the orientation circle: triangle inequality and well-definedness modulo pi/2.
3. Wall constraints: how the wall distance bounds the absolute tilt, the wall vertex, and contacts at walls.
4. Shortest-path upper bounds (Thm path).
   - Is every edge bound a valid upper bound on the metric distance?
   - Do path sums bound the distance through the triangle inequality?
   - Is anything accidentally used as a lower bound?
5. Uniform centre boxes (corollary): the direction of the distance enclosures (sup over the box) and closed versus open boundaries.
6. The globally sorted mixed rank theorem.
   - Check the chain argument for N > (k-1)^2, and its application with k = 5 for 17 squares and k = 4 for 11 squares.
   - Check the ranks, ties, and which widths are sorted.
7. The two-obstacle forbidden lens.
   - R(Delta) with cos Delta = 4/5: verify R = (1 + 4/sqrt10)/2 > 9/8 exactly.
   - Check the claim that the whole box is forbidden at every angle.
   - Confirm that the radius-1/2 disk fits.
8. The rational 17-centre continuum control: the 34-dimensional box of radius 1e-4, every orientation free.
   - Independently re-derive the exclusion with your OWN exact code; do not import check.py.
   - Confirm that the legal E1V packing is retained by a conservative implementation.

Preserve contact cases throughout. For each item give one of:
- SOUND;
- SOUND-WITH-REPAIR (exact repair);
- FALSE (exact counterexample, exactly checked);
- INCOMPLETE (the precise missing step).
This is an all-orientations necessary condition, not sampling. No global centre cover or residual gain is claimed; check that the tex claims none.

Then make ONE named-consumer relevance decision and write it as a PROPOSAL only; do not run it.
- Choose one concrete named centre-box input from existing evidence where this mechanism could add information beyond disks. Candidates:
  - a Team B frame-census residual (`teams/team-b/runs/20260924-05/cons-frame/`);
  - an H16W/SI20-style residual box;
  - E1-neighbourhood boxes.
- State actual prior coverage, the new inequality it supplies, positive/negative controls (E1V must survive), a deterministic work limit and a stop gate per templates/EXPERIMENT_GATE.md.
- No automatic large scan.

Report per control/RESULT_REVIEW.md. Final reply: under ~700 words, plus the full audit text.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first.
