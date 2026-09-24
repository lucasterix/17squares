# RR-20260924-036: joint-model ceiling and a concrete cheap repair

This is a versioned follow-up to c73df17a, not a modification of its frozen
proofs or a claim that their ongoing audits have finished.

1. The new orientation-distance inequality exactly rejects pairs (0,10) and
   (7,15) of the ORIGINAL core-bar witness. See OLD_WITNESS_REJECTIONS.json.
   Thus it adds real information on a named seven-tilt below-U model.
2. One separately gated LP added all 136 distance inequalities through rational
   directed support witnesses. It produced a DIFFERENT exact rational witness
   still at L=2337/500. The direct checker verifies all original geometry,
   S1/S2 and rank screens PLUS all 136 squared-distance inequalities, with
   strict margins and a common frame for each body. The standalone proof is
   JOINT_CEILING.tex. This also satisfies every orientation-path consequence.
   Hence that particular combination remains too weak to prove L>=U.
3. The new witness still fails the stronger all-chord-on-every-core-line model:
   an exact interior point of squares 0 and 10 lies in square 12's vertical
   core strip. The ceiling remains precisely scoped, not all ATC or all cores.
4. A concrete NEW discriminator is already proved: the top wall gives square
   10 an adaptive guaranteed axis core of side 125000000/125000587, much larger
   than the old uniform core. It overlaps a fixed inner square of body 0.
   ADAPTIVE_CORE.tex proves the general wall lemma and excludes a whole
   rho=1e-6 centre/frame neighbourhood at all angles of square 10; the other
   fifteen poses are unrestricted. check_adaptive.py supplies the exact
   negative separation margin. This is a rational geometric test, not a grid.

Validity: all new statements are author candidates; A's existing adversary is
to audit the versioned extension after its current original task, without
restart. The path theorem remains with B. No scalar bound changes. The joint
ceiling is a stronger method obstruction, and the adaptive inner square is
a proof ingredient with a concrete new comparison, not a global breakthrough.

Strategic consequence: do not spend a large campaign on the combined fixed-core
and distance model. Preserve path propagation as cheap pruning; use the actual
wall/angle-domain bounds to enlarge inner cores before invoking full SAT and
the complete quartic extension solver. All such consumers still need actual
centre domains. This result does not fill si12's missing token-centre premise.

The separate orientation-path-ceiling experiment tried four bounded high-tilt
common-frame disk placements and found none. Its 0.12-second numerical null
is inconclusive and stopped. No mathematical infeasibility is inferred; the
joint witness above settles the broader model question by exact positive data.
No further seed, LP, line-depth or degree escalation is proposed here.
