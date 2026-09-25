# RR-20260924-033: a precisely scoped below-U model ceiling candidate

New author proof and exact rational witness at L=2337/500=4.674. See the
standalone CORELINE_CEILING.tex and WITNESS_SIMPLE.json. No improved packing:
ten full-square pairs overlap. The exact checker independently of the LP
verifies individual full containment, all 320 owned bar-versus-full-square
separations, all 21 exceptional full-square pairs, 45 S1 and 70 S2 inequalities,
and CM9/H16-R3/H16W105/FC1-RANK width screens. All required gaps are strict;
the proof extends to independent centre-coordinate perturbations of 1e-8.

This upgrades a method limitation to a BELOW-U comparison for this specific
model. It does not strengthen the accepted upper or lower bound. In particular,
CORELINE_CEILING.tex explicitly EXCLUDES the stronger all-chord model: the
scope checker gives an exact interior overlap of squares 0 and 10 on a line
through square 12's core. Three exact contained pairwise orientation tests
also reject the witness. Do not call every ATC/chord/angle model capped.

Discovery was one fixed-frame branch LP (0.02 seconds), followed by rational
repair and a simpler exact 1e-9 coordinate witness. The optimization is not
part of the proof. The direct checker uses vertices and all original
separation alternatives. Positive margins in the standalone table are
downward rounded exact comparisons, not solver residuals.

The separately predeclared STRONGER_GATE adds full-square disjointness for
every pair except the two SAC17 conflicts (3,15),(7,15). Its single LP returns
approximately U, and no below-4.6755 witness. This is a numerical no-gain
result, NOT a dual bound or impossibility theorem. That gate is STOPPED. No
second candidate or LP retry is authorized by it. The older SAC17 witness at
V passes stronger all-core-line information but is not below U. Neither
comparison implies the missing stronger below-U witness exists.

Validity: author proof, non-author audit pending. Relevance: candidate method
obstruction, with exact limits that identify where stronger geometry matters.
Do not extend a failed family just by adding more owned core lines. Full
corner, contained-pair or other-square chord information is a materially new
mechanism and is not ruled out. Coordinate changes alone are not an optimality
proof, and seven fixed tilts are not the whole mixed-angle domain.
